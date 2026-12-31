from __future__ import annotations

import argparse
import json

from .ledger import EvidenceLedger


def _demo(path: str) -> int:
    with EvidenceLedger(path) as ledger:
        claim_id = ledger.add_claim(
            text="The sample platform supports signed software updates.",
            topic="software security")
        s1 = ledger.add_source(name="Example Security Lab",
            url="https://example.org/lab-report", tier=1, is_primary=True,
            independence_group="example-lab")
        s2 = ledger.add_source(name="Example Technology Journal",
            url="https://example.net/coverage", tier=2,
            independence_group="example-journal")
        ledger.add_evidence(claim_id=claim_id, source_id=s1,
            stance="supports", confidence=95,
            excerpt="Synthetic demo: signed update packages are described.")
        ledger.add_evidence(claim_id=claim_id, source_id=s2,
            stance="supports", confidence=80,
            excerpt="Synthetic demo: the journal independently reports the feature.")
        print(json.dumps(ledger.report(claim_id), ensure_ascii=False, indent=2))
    return 0


def _add_db_option(command: argparse.ArgumentParser) -> None:
    command.add_argument("--db", default=argparse.SUPPRESS,
                         help="SQLite database path")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="levelfact-engine")
    parser.add_argument("--db", default="level_fact.sqlite3",
                        help="SQLite database path (default: level_fact.sqlite3)")
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="insert synthetic data and print a report")
    _add_db_option(demo)

    source = sub.add_parser("add-source", help="register a source")
    _add_db_option(source)
    source.add_argument("--name", required=True)
    source.add_argument("--url", required=True)
    source.add_argument("--tier", type=int, choices=range(1, 6), default=3)
    source.add_argument("--primary", action="store_true")
    source.add_argument("--anonymous", action="store_true")
    source.add_argument("--group", dest="independence_group")

    claim = sub.add_parser("add-claim", help="register a claim")
    _add_db_option(claim)
    claim.add_argument("--text", required=True)
    claim.add_argument("--topic")

    evidence = sub.add_parser("add-evidence", help="link a source to a claim")
    _add_db_option(evidence)
    evidence.add_argument("--claim", type=int, required=True)
    evidence.add_argument("--source", type=int, required=True)
    evidence.add_argument("--stance", choices=("supports", "contradicts", "mentions"), required=True)
    evidence.add_argument("--confidence", type=int, choices=range(0, 101), default=70)
    evidence.add_argument("--excerpt")
    evidence.add_argument("--note")

    listing = sub.add_parser("list-claims", help="list recorded claims")
    _add_db_option(listing)

    report = sub.add_parser("report", help="print a claim report as JSON")
    _add_db_option(report)
    report.add_argument("--claim", type=int, required=True)

    export = sub.add_parser("export", help="export a claim report to JSON")
    _add_db_option(export)
    export.add_argument("--claim", type=int, required=True)
    export.add_argument("--output", required=True)

    args = parser.parse_args(argv)
    if args.command == "demo":
        return _demo(args.db)

    with EvidenceLedger(args.db) as ledger:
        if args.command == "add-source":
            item_id = ledger.add_source(name=args.name, url=args.url,
                tier=args.tier, is_primary=args.primary,
                is_anonymous=args.anonymous,
                independence_group=args.independence_group)
            print(json.dumps({"source_id": item_id}))
        elif args.command == "add-claim":
            item_id = ledger.add_claim(text=args.text, topic=args.topic)
            print(json.dumps({"claim_id": item_id}))
        elif args.command == "add-evidence":
            item_id = ledger.add_evidence(claim_id=args.claim,
                source_id=args.source, stance=args.stance,
                confidence=args.confidence, excerpt=args.excerpt,
                reviewer_note=args.note)
            print(json.dumps({"evidence_id": item_id}))
        elif args.command == "list-claims":
            print(json.dumps(ledger.list_claims(), ensure_ascii=False, indent=2))
        elif args.command == "report":
            print(json.dumps(ledger.report(args.claim), ensure_ascii=False, indent=2))
        elif args.command == "export":
            ledger.export_json(args.claim, args.output)
            print(json.dumps({"exported": args.output}))
    return 0