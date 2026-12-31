import unittest
from levelfact_engine.scoring import EvidenceInput, assess_claim


class ScoringTests(unittest.TestCase):
    def test_primary_source_score(self):
        result = assess_claim([EvidenceInput("Primary", 1, "supports", 90,
            is_primary=True, independence_group="primary")])
        self.assertGreaterEqual(result.score, 85)
        self.assertEqual(result.level, "strong")
        self.assertTrue(result.factors)

    def test_reposts_count_once(self):
        result = assess_claim([
            EvidenceInput("A", 2, "supports", 90, independence_group="wire"),
            EvidenceInput("B", 2, "supports", 90, independence_group="wire")])
        self.assertEqual(result.supporting_independent_sources, 1)

    def test_missing_evidence_is_not_disproof(self):
        result = assess_claim([])
        self.assertEqual(result.score, 0)
        self.assertEqual(result.level, "unassessed")
        self.assertIn("not disproof", result.factors[0]["description"])

    def test_contradiction_requires_human_review(self):
        result = assess_claim([
            EvidenceInput("A", 1, "supports", 90, independence_group="a"),
            EvidenceInput("B", 1, "contradicts", 85, independence_group="b")])
        self.assertEqual(result.level, "contested")
        self.assertEqual(result.decision, "human_review")

    def test_invalid_values_rejected(self):
        with self.assertRaises(ValueError):
            assess_claim([EvidenceInput("bad", 9, "supports")])
        with self.assertRaises(ValueError):
            assess_claim([EvidenceInput("bad", 2, "maybe")])


if __name__ == "__main__":
    unittest.main()