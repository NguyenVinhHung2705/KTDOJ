"""Opt-in test with the live judge socket and an isolated Django test database.

docker compose run --rm --no-deps -T bridge python manage.py test tests.check_languages
"""
from datetime import timedelta
from socket import AF_UNIX, socket
from time import monotonic
from uuid import uuid4

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from apps.contests.models import Contest, Entry
from apps.contests.services import register_entry
from apps.problems.models import Problem, Topic
from apps.submissions.languages import REGISTRY
from apps.submissions.management.commands import bridge
from judge_bridge.protocol import receive_packet, send_packet


class SubmissionPipeline(TestCase):
    def test_all_compilers(self):
        self.client.force_login(User.objects.create_user("language-test"))
        task = Problem.objects.create(
            code="double", title="Double", difficulty="Dễ", topic=Topic.objects.create(name="Math"),
            statement="Double n", input_format="n", output_format="2n", source="Test", status="public",
            subtasks=True, points=10, tests=[
                dict(input="1", output="2", weight=1, sample=True),
                dict(input="2", output="4", weight=4, batch="A"),
                dict(input="3", output="6", weight=6, batch="B"),
                dict(input="4", output="8", weight=6, batch="B"),
            ],
        )
        with socket(AF_UNIX) as conn:
            conn.connect(bridge.SOCKET)
            send_packet(conn, {"name": "ping"})
            languages = receive_packet(conn, monotonic() + 5)["languages"]
        self.assertEqual(set(REGISTRY), set(languages))
        bridge.claim(languages)

        def submit(code, source, **extra):
            payload = dict(problem=task.code, token=str(uuid4()), source=source, language=code,
                           filename="solution" + REGISTRY[code].extension, **extra)
            response = self.client.post("/api/submit/", payload, content_type="application/json")
            self.assertEqual(response.status_code, 200, response.content)
            pk = response.json()["id"]
            run = bridge.claim(languages)
            self.assertEqual(run.submission_id, pk)
            with socket(AF_UNIX) as conn:
                conn.connect(bridge.SOCKET)
                outcome = bridge.execute(conn, run)
            bridge.finish(run.pk, run.worker, outcome)
            detail = self.client.get(f"/api/submissions/{pk}/").json()
            self.assertEqual(detail["language"], code)
            return detail

        sources = {
            "CPP17": "#include <iostream>\nint main(){int x;std::cin>>x;std::cout<<x*2;}",
            "PY3": "print(2*int(input()))",
            "C11": '#include <stdio.h>\nint main(){int x;if(scanf("%d",&x)==1)printf("%d",2*x);}',
            "JAVA": "public class Main {public static void main(String[] a){System.out.println(new java.util.Scanner(System.in).nextInt()*2);}}",
            "RUST": 'fn main(){let mut s=String::new();std::io::stdin().read_line(&mut s).unwrap();println!("{}",s.trim().parse::<i32>().unwrap()*2);}',
            "PAS": "var x:longint; begin readln(x); writeln(2*x); end.",
        }
        for code, check in {"CPP03": "==199711L", "CPP11": "==201103L", "CPP14": "==201402L",
                            "CPP20": "==202002L", "CPP23": ">202002L", "CPP17": "==201703L"}.items():
            sources[code] = f"#if !(__cplusplus {check})\n#error Wrong standard\n#endif\n" + sources["CPP17"]
        for code, source in sources.items():
            preview = submit(code, source, preview=True, stdin="10\n")
            self.assertEqual((preview["verdict"], preview["output"].strip()), ("RUN", "20"))
        # Use separate accounts to respect the 20 requests/minute limit.
        self.client.force_login(User.objects.create_user("practice-test"))
        for code, source in sources.items():
            practice = submit(code, source)
            self.assertEqual((practice["verdict"], practice["points"]), ("AC", 10))
        partial = submit("C11", '#include <stdio.h>\nint main(){puts("4");}')
        self.assertEqual((partial["verdict"], partial["points"]), ("PAC", 4))

        self.client.force_login(User.objects.create_user("private-test"))
        response = self.client.post("/api/contests/private/", dict(
            title="Language test", format="ICPC", duration=90, freeze_minutes=0, publish=True,
            start=None, participate=True, problem_ids=[task.pk]), content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        def check_entry(entry):
            for code, source in sources.items():
                contest = submit(code, source, entry=entry.pk)
                self.assertEqual((contest["verdict"], contest["entry"]), ("AC", entry.pk))

        check_entry(Entry.objects.get(contest_id=response.json()["id"]))
        for virtual in (False, True):
            end = timezone.now() + timedelta(hours=-1 if virtual else 1)
            room = Contest.objects.create(title="Public", rules="Test", format="IOI",
                                          start=end - timedelta(hours=2), end=end, published=True)
            room.problems.add(task)
            user = User.objects.create_user("virtual-test" if virtual else "official-test")
            self.client.force_login(user)
            check_entry(register_entry(user, room.pk, virtual=virtual))
