"""Synthetic data only. No live judge, imported executables or shared test volume."""
import os
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from apps.administration.polygon import read_package
from apps.problems.casefiles import prepare_tests, read_case
from apps.problems.models import Problem, ProblemRevision, Topic
from apps.submissions.grading import digest, snapshot
from apps.submissions.management.commands import bridge
from apps.submissions.models import Run, Station, Submission
from common.api import RequestError
from judge_bridge.cases import MAX_FIELD, SMALL_FIELD, blob_path, grading_seconds
from judge_bridge.protocol import send_packet


def hidden(**fields):
    return dict(input="12\n", output="144\n", weight=5, origin="generated", sample=False) | fields


def sample(**fields):
    return hidden(input="3\n", output="9\n", origin="sample", sample=True) | fields


class StorageMixin:
    def setUp(self):
        super().setUp()
        root = self.enterContext(TemporaryDirectory())
        self.root = Path(root)
        self.enterContext(patch.dict(os.environ, KTDOJ_TEST_ROOT=root))


class StorageTests(StorageMixin, SimpleTestCase):
    def test_roundtrip_and_mixed_staging(self):
        case = hidden(input="Đề\n\r\n", output="", batch="A")
        staged = prepare_tests([case])[0]
        self.assertNotIn("input", staged)
        self.assertNotIn("output", staged)
        self.assertEqual(staged["files"]["input"]["size"], len(case["input"].encode()))
        mixed = prepare_tests([sample(), staged, case])
        self.assertEqual(prepare_tests(mixed), mixed)
        self.assertEqual(len(list(self.root.iterdir())), 2)
        self.assertEqual(mixed, [sample(), staged, staged])
        self.assertEqual([read_case(t) for t in mixed], [sample(), case, case])
        self.assertIsNot(mixed[1]["files"], staged["files"])

    def test_oversized_sample_and_visibility(self):
        example = sample(input="a" * (SMALL_FIELD + 1))
        staged = prepare_tests([example, hidden()])
        self.assertEqual(read_case(staged[0]), example)
        with self.assertRaises(ValidationError):
            read_case(staged[1] | {"sample": True, "origin": "sample"})

    def test_exact_budgets_and_utf8(self):
        full = "à" * (MAX_FIELD // 2)
        staged = prepare_tests([hidden(input=full, output=full)])
        self.assertEqual(prepare_tests(staged * 8), staged * 8)
        self.assertEqual(read_case(staged[0])["input"], full)
        for tests in (staged * 8 + [hidden()], [hidden(output=full + "!")], [hidden()] * 101,
                      [], [hidden(weight=True)], [hidden(input="\x00")], [hidden(origin="other")],
                      [hidden(batch="G"), hidden(batch="G", weight=1)]):
            with self.assertRaises(ValidationError):
                prepare_tests(tests)

    def test_missing_corrupt_and_forged_references(self):
        original = hidden()
        stored = prepare_tests([original])[0]
        ref = stored["files"]["input"]
        path = blob_path(ref, False)
        prepare_tests([stored])  # Exercise the verification cache before corruption.
        path.write_bytes(b"99\n")
        for op in (lambda: read_case(stored), lambda: prepare_tests([stored]), lambda: prepare_tests([original])):
            with self.assertRaises(ValidationError):
                op()
        self.assertEqual(path.read_bytes(), b"99\n")
        for invalid in ({"sha256": "../test"}, {"sha256": "0" * 64}, {"size": True},
                        {"size": MAX_FIELD + 1}, {"path": "/tmp/file"}):
            with self.assertRaises(ValidationError):
                read_case(stored | {"files": stored["files"] | {"input": ref | invalid}})
        with self.assertRaises(ValidationError):
            read_case(stored | {"input": "conflict"})

    def test_symlink_refused_even_if_content_matches(self):
        case = prepare_tests([hidden()])[0]
        target = blob_path(case["files"]["input"], False)
        link = blob_path(case["files"]["input"], True)
        try:
            link.symlink_to(target)
        except OSError:
            self.skipTest("System does not permit symlinks")
        with self.assertRaises(ValidationError):
            read_case(case | {"sample": True})

    def test_100_cases_fit_wire_even_with_maximally_escaped_text(self):
        tests = prepare_tests([sample(input="\x01" * SMALL_FIELD, output="\x02" * SMALL_FIELD,
                                      batch="\x03" * 32)] * 99 + [hidden(input="secret")])
        problem = Problem(code="task", tests=tests, seconds=3)
        data = snapshot(problem, False, "")
        self.assertGreater(grading_seconds(data), 900)
        conn = Mock()
        send_packet(conn, {"name": "judge", "manifest": data, "id": 1, "preview": False,
                           "language": "PY3", "source": "\x01" * 65536})
        conn.sendall.assert_called_once()
        self.assertNotIn("secret", str(data))
        self.assertEqual(snapshot(problem, True, "user")["tests"], [{"input": "user", "output": "", "weight": 1}])

    def test_review_uses_no_database_or_hidden_output(self):
        data = snapshot(Problem(code="task", tests=[hidden()]), False, "")
        self.assertNotIn("output", data["tests"][0])
        sub = SimpleNamespace(source="synthetic", preview=False, language="PY3", manifest=data)
        run = SimpleNamespace(pk=7, submission=sub)
        events = [{"name": "submission-acknowledged"}, {"name": "grading-begin", "pretested": False},
                  {"name": "test-case-status", "cases": [
                      {"position": 1, "status": 0, "time": 0.2, "memory": 128, "points": 5,
                       "total-points": 5, "output": "secret", "feedback": "secret"}]},
                  {"name": "grading-end"}]
        with patch.object(bridge, "receive_packet", side_effect=[e | {"submission-id": 7} for e in events]):
            result = bridge.execute(Mock(), run, track=False)
        self.assertEqual(result["verdict"], "AC")
        self.assertNotIn("secret", str(result))
        data["tests"][0]["weight"] = 1
        with self.assertRaises(ValueError):
            bridge.execute(Mock(), run, track=False)


class RevisionTests(StorageMixin, TestCase):
    def test_live_progress_publishes_validated_counts_only(self):
        task = Problem.objects.create(
            code="progress", title="Progress", difficulty="Dễ", topic=Topic.objects.create(name="Math"),
            source="Synthetic", statement="Square", input_format="n", output_format="n*n",
            status="public", tests=[sample(), hidden()],
        )
        sub = Submission.objects.create(
            user=User.objects.create_user(username="student"), problem=task, token=uuid4(),
            created=timezone.now(), source="private code", language="PY3", manifest=snapshot(task, False, ""),
        )
        Run.objects.create(submission=sub)
        run = bridge.claim()

        def events():
            yield {"name": "submission-acknowledged", "submission-id": run.pk}
            yield {"name": "grading-begin", "pretested": False, "submission-id": run.pk}
            for position in (1, 2):
                yield {"name": "test-case-status", "submission-id": run.pk, "cases": [{
                    "position": position, "status": 0, "time": 0.1, "memory": 128,
                    "points": 5, "total-points": 5, "output": "secret",
                }]}
                row = self.client.get("/api/submissions/?verdict=G").json()["items"][0]
                self.assertEqual(row["progress"], {"state": "G", "completed": position, "total": 2})
                detail = self.client.get(f"/api/submissions/{sub.pk}/").json()
                self.assertEqual(detail["progress"], row["progress"])
                self.assertEqual(detail["cases"], [])
                self.assertNotIn("secret", str(detail))
            yield {"name": "grading-end", "submission-id": run.pk}

        with patch.object(bridge, "receive_packet", side_effect=events()):
            outcome = bridge.execute(Mock(), run)
        bridge.finish(run.pk, run.worker, outcome)
        self.assertEqual(self.client.get("/api/submissions/?verdict=G").json()["items"], [])
        done = self.client.get("/api/submissions/").json()["items"][0]
        self.assertIsNone(done["progress"])
        self.assertEqual(done["verdict"], "AC")

    def test_long_attempt_lease_heartbeat_and_grading_state(self):
        task = Problem.objects.create(
            code="long", title="Long", difficulty="Dễ", topic=Topic.objects.create(name="Math"),
            source="Synthetic", statement="Square", input_format="n", output_format="n*n",
            seconds=3, tests=[sample()] + [hidden()] * 99,
        )
        user = User.objects.create_user(username="synthetic")
        data = snapshot(task, False, "")
        sub = Submission.objects.create(user=user, problem=task, token=uuid4(), created=timezone.now(), source="synthetic",
                                        language="PY3", manifest=data)
        Run.objects.create(submission=sub)
        run = bridge.claim()
        self.assertGreater((run.expires - run.started).total_seconds(), grading_seconds(data) + 60)
        station = Station.objects.get(name=bridge.STATION)
        events = [{"name": "submission-acknowledged"}, {"name": "grading-begin", "pretested": False},
                  {"name": "internal-error"}]
        with (patch.object(bridge, "receive_packet", side_effect=[e | {"submission-id": run.pk} for e in events]),
              patch.object(bridge, "time", monotonic=Mock(side_effect=[0, 0, 1, 2, 65, 65]))):
            result = bridge.execute(Mock(), run)
        self.assertEqual(result["state"], "IE")
        self.assertEqual(Run.objects.get(pk=run.pk).state, "G")
        self.assertGreater(Station.objects.get(pk=station.pk).last_seen, station.last_seen)

    def test_staged_revision_snapshot_and_legacy_edit(self):
        task = Problem.objects.create(
            code="squares", title="Squares", difficulty="Dễ", topic=Topic.objects.create(name="Math"),
            source="Synthetic", statement="Square", input_format="n", output_format="n*n",
            status="public", tests=[sample(), hidden()],
        )
        self.assertEqual(task.tests[0], sample())
        self.assertNotIn("output", task.tests[1])
        data = snapshot(task, False, "")
        task.tests[1]["files"]["output"]["size"] = 0
        self.assertEqual(digest(data), data["checksum"])
        task.tests[1] = hidden(output="new")
        task.save()
        original = ProblemRevision.objects.get(problem=task, version=1).content["tests"]
        self.assertEqual(original, data["tests"])
        self.assertEqual(read_case(original[1]), hidden())
        self.assertEqual(read_case(task.tests[1]), hidden(output="new"))
        task.tests = [dict(input="1", output="1", sample=True, weight=5), dict(input="3", output="9", weight=5)]
        task.save()
        self.assertEqual(task.tests[1]["output"], "9")


def package(count, extra=None):
    stream = BytesIO()
    with ZipFile(stream, "w", ZIP_DEFLATED) as archive:
        archive.writestr("problem.xml", '<problem short-name="Example"/>')
        for i in range(1, count + 1):
            archive.writestr(f"tests/{i:02}", "5" * (SMALL_FIELD + 1) if i == 1 else str(i))
            archive.writestr(f"tests/{i:02}.a", "25")
        if extra is not None:
            archive.writestr(extra, "ignored")
    return SimpleUploadedFile("example.zip", stream.getvalue())


class PolygonTests(StorageMixin, SimpleTestCase):
    def test_preview_and_import(self):
        title, summary = read_package(package(100), preview=True)
        self.assertEqual(title, "Example")
        self.assertEqual(len(summary), 100)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertNotIn("input", summary[0])
        _, tests = read_package(package(100))
        self.assertEqual(read_case(tests[-1])["input"], "100")
        self.assertEqual(tests[0]["origin"], "official")
        self.assertEqual(tests[0]["files"]["input"]["size"], SMALL_FIELD + 1)

    def test_archive_rejections(self):
        link = ZipInfo("link")
        link.external_attr = 0o120777 << 16
        for upload in (package(101), package(1, "../data"), package(1, link), package(1, "tests/02.a"),
                       package(1, "tests/001")):
            with self.assertRaises(RequestError):
                read_package(upload)
