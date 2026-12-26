import math
import random
from collections import Counter
from django.test import SimpleTestCase, TestCase

from apps.visualization.lessons import CATALOG, check, example, random_input, simulate, spec_for


class LessonTests(SimpleTestCase):
    def test_all_steps_have_valid_targets(self):
        self.assertEqual(len(CATALOG), 126)
        self.assertEqual(len(set(item["group"] for item in CATALOG.values())), 18)
        for i in range(1, 127):
            with self.subTest(i=i):
                spec = spec_for(i)
                py, cpp, marks, _ = example(i)
                self.assertNotEqual(spec["sample"], spec["edge"])
                for lang, src in (("py", py), ("cpp", cpp)):
                    for m in marks.values():
                        self.assertTrue(src.splitlines()[m[lang]-1].strip())
                        self.assertTrue(m["label"])
                for a in [spec["sample"], spec["edge"], random_input(spec, spec["sample"])]:
                    self.assertTrue(check(spec, a))
                    frames = simulate(i, a)["events"]
                    self.assertTrue(frames[-1]["done"])
                    self.assertTrue(all(marks[x["py"]]["cpp"] == x["cpp"] for x in frames))

    def test_oracles(self):
        rng = random.Random(2026)
        for _ in range(15):
            a = [rng.randrange(20) for _ in range(7)]
            for i in range(1, 11):
                if check(spec_for(i), a):
                    self.assertEqual(list(map(int, simulate(i,a)["result"].split())),sorted(a))
            for i in [52,54,55]:
                expected = (min if i==52 else sum)(a[2:6])
                self.assertEqual(int(simulate(i,[2,5]+a)["result"]),expected)
            self.assertEqual(int(simulate(63,[4]+a)["result"]),sorted(a)[3])
        for n in [2,3,4,11,27,89,341,561,997,999]:
            prime = int(all(n % d != 0 for d in range(2, math.isqrt(n)+1)))
            for i in [60,69]:
                self.assertEqual(int(simulate(i,[n])["result"]), prime)
            self.assertEqual(int(simulate(72,[n])["result"]),sum(math.gcd(j,n)==1 for j in range(n)))

    def test_bubble_before_and_after(self):
        steps=simulate(1,[3,2,1])["events"]
        counts=Counter(e["tag"] for e in steps if not e.get("done"))
        self.assertEqual(counts["swap"],3)
        self.assertEqual(steps[0]["vars"]["a"],[3,2,1])
        self.assertEqual(steps[-1]["vars"]["a"],[1,2,3])


class LessonAPITests(TestCase):
    def test_public_inputs(self):
        url="/api/visualization/algorithms/"
        self.assertEqual(len(self.client.get(url).json()["items"]),126)
        self.assertEqual(self.client.post(url+"unknown/",{},content_type="application/json").status_code,404)
        for body in [{"input":[]},{"input":[True]},{"input":[1000]},{"input":[1]*25},{"input":"1"},{"code":"ignored"}]:
            self.assertEqual(self.client.post(url+"bubble-sort/",body,content_type="application/json").status_code,400)
        res=self.client.post(url+"bubble-sort/",{"input":[4,2]},content_type="application/json")
        self.assertEqual(res.json()["result"],"2 4")
