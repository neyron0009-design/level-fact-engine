"""Transparent evidence-strength scoring; not an automated truth detector."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

TIER_BASE_SCORES = {1: 85, 2: 75, 3: 65, 4: 45, 5: 25}


@dataclass(frozen=True)
class EvidenceInput:
    source_name: str
    tier: int
    stance: str
    confidence: int = 70
    is_primary: bool = False
    is_anonymous: bool = False
    independence_group: str | None = None


@dataclass(frozen=True)
class Assessment:
    score: int
    level: str
    decision: str
    supporting_independent_sources: int
    contradicting_independent_sources: int
    factors: tuple[dict, ...]

    def to_dict(self) -> dict:
        return asdict(self)


def _round_half_up(value: float) -> int:
    return int(value + 0.5)


def assess_claim(evidence: Iterable[EvidenceInput]) -> Assessment:
    """Assess evidence, counting one strongest record per independent group and stance.

    Stances are supports, contradicts, and mentions. Reposts should share an
    independence_group. Missing evidence is never interpreted as disproof.
    """
    items = list(evidence)
    for item in items:
        if item.stance not in {"supports", "contradicts", "mentions"}:
            raise ValueError("stance must be supports, contradicts, or mentions")
        if item.tier not in TIER_BASE_SCORES:
            raise ValueError("tier must be an integer from 1 to 5")
        if not 0 <= item.confidence <= 100:
            raise ValueError("confidence must be between 0 and 100")

    selected: dict[tuple[str, str], EvidenceInput] = {}
    for index, item in enumerate(items):
        group = item.independence_group or f"ungrouped:{index}:{item.source_name}"
        key = (group, item.stance)
        current = selected.get(key)
        if current is None or item.confidence > current.confidence:
            selected[key] = item

    supports = [v for v in selected.values() if v.stance == "supports"]
    contradicts = [v for v in selected.values() if v.stance == "contradicts"]
    factors: list[dict] = []

    def strength(item: EvidenceInput) -> int:
        score = _round_half_up(TIER_BASE_SCORES[item.tier] * item.confidence / 100)
        if item.is_primary:
            score += 8
        if item.is_anonymous:
            score -= 20
        return max(0, min(100, score))

    if not supports:
        score = 0
        factors.append({"type": "no_supporting_evidence", "delta": 0,
                        "description": "No supporting evidence recorded; this is not disproof."})
    else:
        base = _round_half_up(sum(strength(x) for x in supports) / len(supports))
        corroboration = min(15, max(0, len(supports) - 1) * 5)
        score = min(100, base + corroboration)
        factors.append({"type": "supporting_sources", "delta": base,
                        "description": f"Mean adjusted strength across {len(supports)} independent supporting group(s)."})
        if corroboration:
            factors.append({"type": "independent_corroboration", "delta": corroboration,
                            "description": "Independent source groups increase evidence strength."})

    if contradicts:
        penalty = min(40, len(contradicts) * 15)
        score = max(0, score - penalty)
        factors.append({"type": "contradictory_evidence", "delta": -penalty,
                        "description": f"{len(contradicts)} independent contradicting group(s); human review required."})

    if contradicts:
        level, decision = "contested", "human_review"
    elif score >= 85:
        level, decision = "strong", "review_or_publish"
    elif score >= 65:
        level, decision = "moderate", "human_review"
    elif score > 0:
        level, decision = "weak", "human_review"
    else:
        level, decision = "unassessed", "human_review"

    return Assessment(score, level, decision, len(supports), len(contradicts), tuple(factors))