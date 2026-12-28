"""Operator settings, selection snapshots and the application-wide AI budget."""
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone as tz
from os import environ
from unittest.mock import patch

import httpx
from django.contrib.auth.models import Permission, User
from django.test import Client, TestCase
from django.utils import timezone

from apps.administration import auto_ai, crawl, import_ai, model_catalog, proposals, sources
from apps.administration.models import Audit, AutoSource, ImportAIConfig, ImportItem
from .test_crawl import BASE, JOBS, SOURCE

SETTINGS = BASE + "ai-settings/"
MODELS = BASE + "ai-models/"


class ImportAISettingsTests(TestCase):
    def setUp(self):
        self.enterContext(patch.dict(environ, IMPORT_AI_URL="https://provider.invalid/v1/chat/completions",
                                     IMPORT_AI_KEY="never-show-this", IMPORT_AI_MODEL="baseline",
                                     IMPORT_AI_CONFIGURED="1", IMPORT_AI_ALLOWED_MODELS=""))
        self.admin = User.objects.create_user("admin", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin)
        self.stream = self.enterContext(patch.object(proposals.httpx, "stream"))

    def post(self, path, **data):
        return self.client.post(path, data, content_type="application/json")

    def change(self, name="alternate-v2", limit=12, revision=0, **extra):
        return self.post(SETTINGS, model=name, daily_limit=limit, revision=revision, **extra)

    def test_admin_only_no_keys_no_provider_calls(self):
        result = self.client.get(BASE)
        self.assertEqual(result.json()["ai_settings"]["default"], "baseline")
        self.assertNotIn(b"never-show-this", result.content)
        self.assertNotIn(b"provider.invalid", result.content)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.admin)
        self.assertEqual(csrf.post(SETTINGS, {}, content_type="application/json").status_code, 403)
        self.assertEqual(self.change().status_code, 200)
        self.assertEqual(self.change("other").status_code, 409)
        self.assertEqual(Audit.objects.filter(actor=self.admin, action__contains="cấu hình AI").count(), 1)
        self.assertEqual(self.change("", None, 1).json()["recent"], ["alternate-v2"])
        self.assertEqual(import_ai.choose(), "baseline")
        staff = User.objects.create_user("author", is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="add_problem"))
        self.client.force_login(staff)
        self.assertIsNone(self.client.get(BASE).json()["ai_settings"])
        self.assertEqual(self.post(MODELS, action="refresh").status_code, 403)
        self.assertEqual(self.change().status_code, 403)
        self.client.logout()
        self.assertIn(self.change().status_code, (401, 403))
        self.stream.assert_not_called()

    def test_model_discovery_is_bounded_filtered_and_separate_from_budget(self):
        environ["IMPORT_AI_URL"] = model_catalog.BASE + "/openai/chat/completions"
        def entry(name):
            return dict(name="models/"+name, supportedGenerationMethods=["generateContent"], outputTokenLimit=8192)
        self.stream.side_effect = [
            nullcontext(httpx.Response(200, json={"models": [entry("gemini-4-hydrogen"), entry("gemini-3.8-flash-tts"),
                entry("gemini-3-pro-image"), entry("gemini-omni-flash-preview"), entry("lyria-4"),
                dict(entry("gemini-2.5-pro"), supportedGenerationMethods=["embedContent"])], "nextPageToken":"t"})),
            nullcontext(httpx.Response(200, json={"models":[entry("gemma-4-31b-it")]})),
            nullcontext(httpx.Response(403, text="never-show-this")),
        ]
        self.assertTrue(self.post(MODELS, action="refresh").json()["pending"])
        self.stream.assert_not_called()
        model_catalog.sync_pending()
        model_catalog.sync_pending()
        self.assertEqual(self.stream.call_count, 2)
        self.assertEqual(self.stream.call_args.args, ("GET", model_catalog.BASE + "/models"))
        self.assertFalse(self.stream.call_args.kwargs["follow_redirects"])
        self.assertEqual(self.post(MODELS, action="refresh").status_code, 429)
        ImportAIConfig.objects.update(sync_due=timezone.now())
        model_catalog.sync_pending()
        result = self.client.get(BASE)
        self.assertNotIn(b"never-show-this", result.content)
        settings = result.json()["ai_settings"]
        self.assertEqual(settings["used"], 0)
        catalog = settings["catalog"]
        self.assertIn("403", catalog["error"])
        self.assertFalse(catalog["pending"])
        self.assertCountEqual([r["id"] for r in catalog["rows"] if r["listed"]], ["gemini-4-hydrogen", "gemma-4-31b-it"])
        environ["IMPORT_AI_ALLOWED_MODELS"] = "gemini-4-hydrogen"
        self.assertEqual(len(self.client.get(BASE).json()["ai_settings"]["catalog"]["rows"]), 1)

    def test_custom_provider_never_sends_key_to_google(self):
        self.post(MODELS, action="refresh")
        model_catalog.sync_pending()
        self.stream.assert_not_called()
        self.assertIn("Gemini", import_ai.current().catalog["error"])

    def test_daily_estimate_and_last_result(self):
        def catalog():
            return self.client.get(BASE).json()["ai_settings"]["catalog"]
        self.assertIsNone(catalog()["rows"][0]["estimate"])
        data = dict(model="baseline", day=catalog()["day"], rpd=10, external=2, revision=0)
        self.assertEqual(self.post(MODELS, **dict(data, external=True)).status_code, 400)
        self.assertEqual(self.post(MODELS, **data).status_code, 200)
        self.assertEqual(self.post(MODELS, **data).status_code, 409)
        self.stream.side_effect = [
            nullcontext(httpx.Response(200, json={"choices":[{"message":{"content":"{}"}}]})),
            nullcontext(httpx.Response(429, headers={"Retry-After":"120"})),
        ]
        proposals.chat("unused", "key", {"model":"baseline"}, None)
        self.assertEqual(catalog()["rows"][0]["result"], "ok")
        with self.assertRaisesMessage(ValueError, "429"):
            proposals.chat("unused", "key", {"model":"baseline"}, None)
        with self.assertRaisesMessage(ValueError, "giới hạn"):
            import_ai.reserve("baseline")
        row = catalog()["rows"][0]
        self.assertEqual((row["estimate"], row["attempts"], row["result"]), (6, 2, "429"))
        with patch.object(import_ai, "provider_day", return_value=import_ai.provider_day()+timedelta(days=1)):
            self.assertEqual(catalog()["rows"][0]["estimate"], 10)
        self.assertEqual(import_ai.current().used, 2)

    def test_pacific_midnight_in_summer_and_winter(self):
        for month, hour in [(7, 7), (12, 8)]:
            with patch.object(timezone, "now", return_value=datetime(2026, month, 4, hour-1, 59, tzinfo=tz.utc)):
                self.assertEqual(import_ai.provider_day().day, 3)
            with patch.object(timezone, "now", return_value=datetime(2026, month, 4, hour, tzinfo=tz.utc)):
                self.assertEqual(import_ai.provider_day().day, 4)

    def test_invalid_or_disallowed_ids_and_invalid_limits(self):
        for name in ("https://remote.example", "a b", "abc\nx", "sk-secret", "AQ.secret", "../test", "x"*121, True):
            self.assertEqual(self.change(name).status_code, 400)
        for limit in (False, -1, 2.5, "4", 1000001):
            self.assertEqual(self.change(limit=limit).status_code, 400)
        self.assertEqual(self.change(url="https://remote.example").status_code, 400)
        with patch.dict(environ, IMPORT_AI_ALLOWED_MODELS="baseline, provider/model:2"):
            self.assertEqual(self.change("blocked").status_code, 400)
            self.assertEqual(self.change("provider/model:2").status_code, 200)
            self.assertEqual(import_ai.choose(), "provider/model:2")
            with self.assertRaisesMessage(ValueError, "danh sách"):
                proposals.chat("unused", "key", {"model":"blocked"}, None)
        self.stream.assert_not_called()

    def test_model_pinned_on_queue_and_scan_for_manual_and_automatic(self):
        self.assertEqual(self.post(BASE, urls=[SOURCE+"a"], ai=True).status_code, 200)
        self.assertEqual(self.post(JOBS, start=1, pages=1, limit=1, ai=True).status_code, 200)
        self.assertEqual(self.change().status_code, 200)
        with patch.object(sources, "vnoj_page", return_value=dict(links=[SOURCE+"b"], more=False)):
            crawl.scan(crawl.claim_page())
        self.assertEqual(list(ImportItem.objects.values_list("ai_model", flat=True)), ["baseline"]*2)
        AutoSource.objects.create(provider="vnoj", enabled=True, codes="c")
        self.assertEqual(self.post(JOBS, urls=[SOURCE+"c"], automatic=True).status_code, 200)
        self.assertEqual(self.change("third-model", revision=1).status_code, 200)
        manual = ImportItem.objects.get(external_id="a")
        manual.tests = [{"sample":False}]
        auto = ImportItem.objects.get(external_id="c")
        auto.original = dict(seconds=1, memory=256)
        with patch.object(proposals, "chat", return_value={}) as chat:
            proposals.request_proposal(manual)
            self.assertEqual(chat.call_args.args[2]["model"], "baseline")
            auto_ai.ask(auto, "alternate")
            self.assertEqual(chat.call_args.args[2]["model"], "alternate-v2")
        self.assertEqual(import_ai.choose(), "third-model")
        auto.state, auto.payload = "review", {"code":"example"}
        auto.save()
        self.assertEqual(self.post(JOBS, automatic=True, ids=[auto.pk]).status_code, 200)
        auto.refresh_from_db()
        self.assertEqual(auto.ai_model, "third-model")

    def test_quota_counts_retries_survives_switch_and_resets_next_day(self):
        self.assertEqual(self.change(limit=1).status_code, 200)
        self.stream.side_effect = httpx.ReadTimeout("timeout")
        with patch.object(proposals.time, "sleep"), self.assertRaisesMessage(ValueError, "hết lượt"):
            proposals.chat("unused", "key", {"model":"alternate-v2"}, None)
        self.stream.assert_called_once()
        self.assertEqual(self.change("another", 1, 1).json()["used"], 1)
        self.assertEqual(self.post(BASE, urls=[SOURCE+"limit"], ai=True).status_code, 400)
        self.assertFalse(self.client.get(BASE).json()["ai_ready"])
        ImportAIConfig.objects.update(day=timezone.localdate()-timedelta(days=1))
        self.assertTrue(self.client.get(BASE).json()["ai_ready"])
        import_ai.reserve("another")
        self.assertEqual(ImportAIConfig.objects.get().used, 1)
        self.assertEqual(self.change("another", 0, 2).status_code, 200)
        with self.assertRaisesMessage(ValueError, "tạm dừng"):
            import_ai.reserve("baseline")
        self.assertEqual(self.post(BASE, urls=[SOURCE+"manual"]).status_code, 200)

    def test_missing_env_model_can_be_replaced_but_key_and_url_still_required(self):
        with patch.dict(environ, IMPORT_AI_MODEL=""):
            self.assertFalse(self.client.get(BASE).json()["ai_ready"])
            self.assertEqual(self.change("new-id").status_code, 200)
            self.assertTrue(self.client.get(BASE).json()["ai_ready"])
            with patch.dict(environ, IMPORT_AI_KEY="", IMPORT_AI_CONFIGURED=""):
                self.assertFalse(self.client.get(BASE).json()["ai_ready"])

    def test_gemini_display_name_in_environment_and_form(self):
        with patch.dict(environ, IMPORT_AI_MODEL="Gemini 4 Hydrogen"):
            result = self.client.get(BASE).json()
            self.assertTrue(result["ai_ready"])
            self.assertEqual(result["ai_settings"]["default"], "gemini-4-hydrogen")
            self.assertEqual(self.post(BASE, urls=[SOURCE+"alias"], ai=True).status_code, 200)
            item = ImportItem.objects.get()
            self.assertEqual(proposals.credentials(item)[2], "gemini-4-hydrogen")
            self.assertEqual(self.change("Gemini 4 Hydrogen").json()["model"], "gemini-4-hydrogen")
            self.assertEqual(self.change("Provider/Model-2", revision=1).json()["model"], "Provider/Model-2")
            self.stream.assert_not_called()
