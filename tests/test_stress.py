import unittest
from blacktrace.stress import stress_fixture


class StressTests(unittest.TestCase):
    def test_constructed_brittleness_example(self):
        result = stress_fixture()
        good, bad = result["related"], result["distractor"]
        self.assertAlmostEqual(good["robust"], 0.75)
        self.assertAlmostEqual(bad["nominal"], 0.6)
        self.assertAlmostEqual(bad["robust"], 0.5)
        self.assertEqual(good["decision"], "candidate_related")
        self.assertEqual(bad["decision"], "not_supported")
