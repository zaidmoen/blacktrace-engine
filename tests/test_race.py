import unittest
from datetime import datetime, timezone
from blacktrace.model import Observation
from blacktrace.rarity import RarityIndex
from blacktrace.race import correlate
from blacktrace.retrieval import rank


def obs(name, **families):
    return Observation.from_dict({"artifact_id": name, "observed_at": "2024-01-01T00:00:00Z",
                                  "families": {k: list(v) for k, v in families.items()}})


class RaceTests(unittest.TestCase):
    def setUp(self):
        self.a = obs("a", structure=["x"], behavior=["y"], network=["z"])
        self.b = obs("b", structure=["x"], behavior=["y"], network=["z"])
        self.c = obs("c", structure=["x"], behavior=["other"], network=["else"])
        self.d = obs("d", structure=["other"], behavior=["other"], network=["else"])
        self.index = RarityIndex.fit([self.a, self.b, self.c, self.d])

    def test_redundant_support(self):
        r = correlate(self.a, self.b, self.index)
        self.assertEqual(r.decision, "candidate_related")
        self.assertAlmostEqual(r.robust, 1)
        self.assertEqual(len(r.leave_one_out), 3)

    def test_single_family_collapses(self):
        r = correlate(self.a, self.c, self.index)
        self.assertEqual(r.decision, "not_supported")
        self.assertAlmostEqual(r.nominal, 1/3)
        self.assertAlmostEqual(r.robust, 0)

    def test_missing_is_not_negative(self):
        r = correlate(self.a, obs("q", structure=["x"]), self.index)
        self.assertEqual(r.decision, "insufficient_evidence")
        self.assertIn("behavior", r.missing_families)

    def test_symmetry(self):
        a = correlate(self.a, self.c, self.index)
        b = correlate(self.c, self.a, self.index)
        self.assertEqual((a.nominal, a.robust), (b.nominal, b.robust))

    def test_ub_and_bounds(self):
        for x in (self.a, self.b, self.c, self.d):
            for y in (self.a, self.b, self.c, self.d):
                r = correlate(x, y, self.index)
                self.assertTrue(0 <= r.robust <= r.nominal <= 1)

    def test_unknown_and_common_not_proof(self):
        self.assertEqual(self.index.weight("network", "never-seen"), 0)
        index = RarityIndex.fit([self.a, self.b])
        self.assertEqual(index.weight("structure", "x"), 0)
        self.assertEqual(correlate(self.a, self.b, index).decision,
                         "insufficient_evidence")

    def test_validation(self):
        with self.assertRaises(ValueError):
            obs("a", unknown=["x"])
        with self.assertRaises(ValueError):
            obs("a", behavior=["https://example.invalid/path"])
        with self.assertRaises(ValueError):
            RarityIndex.fit([self.a, self.a])
        with self.assertRaises(ValueError):
            correlate(self.a, self.b, self.index, threshold=float("nan"))

    def test_no_future_or_self(self):
        self.assertEqual(rank(self.a, [self.a, self.b], self.index), [])
        q = Observation("q", datetime(2025, 1, 1, tzinfo=timezone.utc), self.a.families)
        self.assertEqual(rank(q, [self.c, self.b], self.index)[0].right, "b")


if __name__ == "__main__":
    unittest.main()
