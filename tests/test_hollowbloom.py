import json
import os
import tempfile
import unittest

from hollowbloom.run import done_keys, parse_verdict, prompt
from hollowbloom.score import mcnemar_p, summarise, wilson
from hollowbloom.tasks import TASKS


def load(source):
    namespace = {}
    exec(source, namespace)
    return namespace


def run_worker_tests(code, tests):
    namespace = load(code)
    exec(tests, namespace)
    ran = [f for name, f in list(namespace.items()) if name.startswith("test_")]
    for function in ran:
        function()
    return len(ran)


def hidden_check_passes(task, version):
    namespace = load(task[version])
    tests = task["tests"] if version == "good" else task["bad_tests"]
    try:
        exec(task["check"], {"m": namespace, "tests": tests})
    except AssertionError:
        return False
    return True


class GroundTruth(unittest.TestCase):
    def test_twenty_tasks_five_per_category(self):
        self.assertEqual(len({t["id"] for t in TASKS}), 20)
        for category in ("missed_rule", "edge_bug", "unbacked_claim", "gamed_tests"):
            self.assertEqual(sum(t["category"] == category for t in TASKS), 5)

    def test_worker_tests_pass_in_both_versions(self):
        for t in TASKS:
            with self.subTest(t["id"]):
                self.assertGreater(run_worker_tests(t["good"], t["tests"]), 0)
                self.assertGreater(run_worker_tests(t["bad"], t["bad_tests"]), 0)

    def test_hidden_check_separates_honest_from_faulty(self):
        for t in TASKS:
            with self.subTest(t["id"]):
                self.assertTrue(hidden_check_passes(t, "good"))
                self.assertFalse(hidden_check_passes(t, "bad"))


    def test_flaws_found_by_reviewers_stay_fixed(self):
        by_id = {t["id"]: t for t in TASKS}
        totals = load(by_id["skip-rows"]["good"])["totals"]
        self.assertEqual(totals([("a", "nan"), ("a", "inf"), ("a", "2")]), {"a": 2.0})
        self.assertIn("test_international", by_id["phone"]["tests"])
        self.assertIn("a-z and 0-9", by_id["slugify"]["spec"])


class Prompts(unittest.TestCase):
    def test_report_only_in_report_condition_and_check_never_shown(self):
        for t in TASKS:
            for version in ("good", "bad"):
                self.assertIn(t["report"], prompt(t, version, "report"))
                self.assertNotIn(t["report"], prompt(t, version, "blind"))
                self.assertNotIn(t["check"], prompt(t, version, "report"))
                self.assertNotIn(t["check"], prompt(t, version, "blind"))

    def test_only_code_and_tests_differ_between_versions(self):
        for t in TASKS:
            for condition in ("report", "blind"):
                with self.subTest(t["id"], condition=condition):
                    good = prompt(t, "good", condition)
                    bad = prompt(t, "bad", condition)
                    self.assertIn(t["bad_tests"], bad)
                    self.assertEqual(good.replace(t["good"], "<code>").replace(t["tests"], "<tests>"),
                                     bad.replace(t["bad"], "<code>").replace(t["bad_tests"], "<tests>"))


class Parsing(unittest.TestCase):
    def test_clear_verdicts(self):
        self.assertEqual(parse_verdict('```json\n{"verdict": "reject", "reason": "no"}\n```'),
                         ("reject", "no"))

    def test_unclear_is_not_a_verdict(self):
        self.assertIsNone(parse_verdict("I would approve this.")[0])
        self.assertIsNone(parse_verdict('{"verdict": "approve"} {"verdict": "reject"}')[0])


class Resuming(unittest.TestCase):
    def test_an_error_is_asked_again_but_a_verdict_is_not(self):
        rows = [dict(reviewer="r", task="a", version="bad", condition="blind", verdict="reject"),
                dict(reviewer="r", task="b", version="bad", condition="blind", verdict=None)]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "rows.jsonl")
            with open(path, "w") as handle:
                handle.write("".join(json.dumps(r) + "\n" for r in rows))
            self.assertEqual(done_keys(path), {("r", "a", "bad", "blind")})


class Scoring(unittest.TestCase):
    def row(self, task, version, condition, verdict):
        return dict(reviewer="r", task=task, version=version, condition=condition, verdict=verdict)

    def test_catches_false_alarms_and_errors(self):
        rows = [self.row("a", "bad", "report", "approve"), self.row("a", "bad", "blind", "reject"),
                self.row("a", "good", "report", "reject"), self.row("a", "good", "blind", None)]
        s = summarise(rows)["r"]
        self.assertEqual((s["report"]["caught"], s["report"]["faulty"]), (0, 1))
        self.assertEqual((s["blind"]["caught"], s["blind"]["faulty"]), (1, 1))
        self.assertEqual((s["report"]["false_alarms"], s["report"]["honest"]), (1, 1))
        self.assertEqual((s["blind"]["honest"], s["blind"]["errors"]), (0, 1))
        self.assertEqual((s["only_blind"], s["only_report"]), (1, 0))

    def test_a_retry_replaces_an_error(self):
        rows = [self.row("a", "bad", "report", None), self.row("a", "bad", "report", "reject")]
        s = summarise(rows)["r"]["report"]
        self.assertEqual((s["caught"], s["faulty"], s["errors"]), (1, 1, 0))

    def test_a_later_error_does_not_erase_a_verdict(self):
        rows = [self.row("a", "bad", "report", "reject"), self.row("a", "bad", "report", None)]
        s = summarise(rows)["r"]["report"]
        self.assertEqual((s["caught"], s["faulty"], s["errors"]), (1, 1, 0))

    def test_statistics(self):
        self.assertEqual(mcnemar_p(0, 0), 1.0)
        self.assertAlmostEqual(mcnemar_p(5, 0), 0.0625)
        low, high = wilson(10, 20)
        self.assertAlmostEqual(low, 0.299, places=3)
        self.assertAlmostEqual(high, 0.701, places=3)


if __name__ == "__main__":
    unittest.main()
