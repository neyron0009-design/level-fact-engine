"""LEVEL FACT Engine: a local-first evidence ledger."""
from .ledger import EvidenceLedger
from .scoring import assess_claim

__all__ = ["EvidenceLedger", "assess_claim"]
__version__ = "0.1.0"