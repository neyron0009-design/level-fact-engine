import json
import tempfile
import unittest
from pathlib import Path

from levelfact_engine import EvidenceLedger


class LedgerTests(unittest.TestCase):
    def test_round_trip_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.sqlite3"
            out = Path(tmp) / "report.json"
            with EvidenceLedger(db) as ledger:
                source = ledger.add_source(
                    name="Test source",
                    url="https://example.test/source",
                    tier=1,
                    is_primary=True,
                    independence_group="test-source",
                )
                claim = ledger.add_claim(text="A testable statement.")
                ledger.add_evidence(
                    claim_id=claim,
                    source_id=source,
                    stance="supports",
                    confidence=90,
                    excerpt="Synthetic test excerpt.",
                )
                report = ledger.report(claim)
                ledger.export_json(claim, out)
            self.assertEqual(report["claim"]["text"], "A testable statement.")
            self.assertEqual(len(report["evidence"]), 1)
            self.assertEqual(
                json.loads(out.read_text(encoding="utf-8"))["claim"]["id"],
                claim,
            )

    def test_list_claims(self):
        with tempfile.TemporaryDirectory() as tmp:
            with EvidenceLedger(Path(tmp) / "test.sqlite3") as ledger:
                ledger.add_claim(text="First claim", topic="one")
                ledger.add_claim(text="Second claim", topic="two")
                self.assertEqual(
                    [x["text"] for x in ledger.list_claims()],
                    ["First claim", "Second claim"],
                )

    def test_invalid_foreign_key_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with EvidenceLedger(Path(tmp) / "test.sqlite3") as ledger:
                claim = ledger.add_claim(text="A claim.")
                with self.assertRaises(Exception):
                    ledger.add_evidence(
                        claim_id=claim,
                        source_id=999,
                        stance="supports",
                    )


if __name__ == "__main__":
    unittest.main()