"""Opt-in integration against the isolated review socket. No real AI or crawl requests."""
from os import environ
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from apps.administration import automatic, auto_ai, sources
from apps.administration.management.commands import import_worker as worker
from apps.administration.models import AutoSource
from apps.problems.models import Topic
from apps.submissions.models import Submission
from . import test_automatic as fixtures


class ReviewSocketTests(TestCase):
    def test_capture_and_publish(self):
        self.client.force_login(User.objects.create_user("operator", is_staff=True, is_superuser=True))
        Topic.objects.create(name="Số học")
        AutoSource.objects.create(provider="vnoj", enabled=True, codes="auto_square")
        with patch.dict(environ, IMPORT_AI_CONFIGURED="1", IMPORT_AI_MODEL="test", IMPORT_AI_ALLOWED_MODELS=""):
            res = self.client.post(fixtures.JOBS, {"automatic":True, "urls":[fixtures.URL]},
                                   content_type="application/json")
        self.assertEqual(res.status_code, 200, res.content)
        src = fixtures.fixture()
        src["input_format"] = "1 ≤ n ≤ 4"
        with patch.object(sources, "fetch", return_value=src):
            worker.process(worker.claim())
        item = worker.claim()
        item.payload["memory"] = min(512, fixtures.MAX_MEMORY)
        value = automatic.output(item, 'print("a"*400000)', "PY3", "1", "design")
        self.assertEqual(len(value), 400001)
        self.assertEqual(automatic.output(item, 'import sys; print(len(sys.stdin.read()))',
                                         "PY3", value, "design").strip(), "400001")

        def reply(item, stage, reason):
            answer = fixtures.reply(item, stage, reason)
            if stage == "design":
                answer.update(generator="print(int(input().split()[0])%4+1)",
                              validator="n=int(input() or '0');print('OK' if 1<=n<=4 else 'INVALID')")
            return answer
        with patch.object(auto_ai, "ask", side_effect=reply):
            worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(item.problem.seconds, 0.38)
        self.assertEqual(item.problem.memory, fixtures.MAX_MEMORY)
        self.assertEqual(len(item.tests), 4)
        self.assertFalse(Submission.objects.exists())
