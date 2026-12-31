# LEVEL FACT Engine

A self-hostable evidence ledger for research, editorial teams, analysts, and workflows that need traceable claims and supporting sources.

**Status: early developer preview.** The first release focuses on a transparent Python core and a local SQLite ledger. It does not claim to determine truth automatically.

## Features
- Store sources, atomic claims, and evidence links in SQLite.
- Record source tier, provenance, publication time, and independence groups.
- Calculate an explainable evidence-strength score.
- Flag contradictory evidence for human review.
- Export a JSON report with the full evidence trail.
- Python 3.11+; no third-party runtime dependencies.

## Quick start
    python -m pip install .
    python -m levelfact_engine demo --db ./level_fact_demo.sqlite

The demo inserts synthetic examples only and never contacts external services.

## Python API
    from levelfact_engine import EvidenceLedger

    with EvidenceLedger("research.sqlite") as ledger:
        source_id = ledger.add_source(
            name="Example Institute",
            url="https://example.org/report",
            tier=1,
            is_primary=True,
            independence_group="example-institute",
        )
        claim_id = ledger.add_claim(
            text="The sample system supports signed updates.",
            topic="software security",
        )
        ledger.add_evidence(
            claim_id=claim_id,
            source_id=source_id,
            stance="supports",
            confidence=90,
            excerpt="The report describes signed update packages.",
        )
        print(ledger.report(claim_id)["assessment"]["score"])

## Command-line workflow

Use the same database path on each command:

    python -m levelfact_engine add-source --db research.sqlite3 --name "Example Institute" --url https://example.org/report --tier 1 --primary --group example-institute
    python -m levelfact_engine add-claim --db research.sqlite3 --text "A verifiable statement" --topic research
    python -m levelfact_engine add-evidence --db research.sqlite3 --claim 1 --source 1 --stance supports --confidence 90 --excerpt "Relevant source passage"
    python -m levelfact_engine report --db research.sqlite3 --claim 1
    python -m levelfact_engine export --db research.sqlite3 --claim 1 --output report.json

Evidence excerpts and confidence values are entered by a reviewer or supplied by an external integration; the core does not scrape websites or infer verdicts.

## Assessment model
The score is a review-prioritization aid, not a probability that a claim is true. It uses source tier, reviewer-entered confidence, primary/anonymous attribution, independent supporting sources, and contradictions. Reposts should share an independence group. Missing evidence is never treated as disproof. Contradictions force human review.

See docs/ASSESSMENT_MODEL.md and docs/SECURITY.md.

## Development
    python -m unittest discover -s tests -v

## Principles
1. Provenance before conclusions.
2. Human review for disputed or low-confidence material.
3. Explicit uncertainty; no fabricated certainty.
4. Provider-neutral integrations.
5. Local-first storage and synthetic demo data.
6. Small core with replaceable adapters.

## Roadmap
- RSS/Atom ingestion adapter
- Optional FastAPI service
- Pluggable extraction and search providers
- PostgreSQL backend
- Browser-based review queue
- Import/export formats and migrations

Contributions are welcome; see CONTRIBUTING.md.

## License
MIT. See LICENSE.
