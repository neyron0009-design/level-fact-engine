"""SQLite persistence for sources, claims, evidence, and assessments."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .scoring import EvidenceInput, assess_claim


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class EvidenceLedger:
    def __init__(self, database: str | Path = "level_fact.sqlite3"):
        self.path = str(database)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def __enter__(self) -> "EvidenceLedger":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            self.connection.commit()
        self.connection.close()

    def close(self) -> None:
        self.connection.close()

    def _initialize(self) -> None:
        self.connection.executescript("""
        CREATE TABLE IF NOT EXISTS sources (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            tier INTEGER NOT NULL CHECK(tier BETWEEN 1 AND 5),
            is_primary INTEGER NOT NULL DEFAULT 0,
            is_anonymous INTEGER NOT NULL DEFAULT 0,
            independence_group TEXT,
            published_at TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            topic TEXT,
            status TEXT NOT NULL DEFAULT 'unreviewed',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY,
            claim_id INTEGER NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
            source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
            stance TEXT NOT NULL CHECK(stance IN ('supports','contradicts','mentions')),
            confidence INTEGER NOT NULL CHECK(confidence BETWEEN 0 AND 100),
            excerpt TEXT,
            reviewer_note TEXT,
            created_at TEXT NOT NULL,
            UNIQUE(claim_id, source_id, stance)
        );
        CREATE INDEX IF NOT EXISTS idx_evidence_claim ON evidence(claim_id);
        CREATE INDEX IF NOT EXISTS idx_sources_group ON sources(independence_group);
        """)
        self.connection.commit()

    def add_source(self, *, name: str, url: str, tier: int = 3,
                   is_primary: bool = False, is_anonymous: bool = False,
                   independence_group: str | None = None,
                   published_at: str | None = None) -> int:
        if not name.strip() or not url.strip():
            raise ValueError("source name and URL are required")
        if tier not in range(1, 6):
            raise ValueError("tier must be from 1 to 5")
        cur = self.connection.execute(
            """INSERT INTO sources(name,url,tier,is_primary,is_anonymous,
               independence_group,published_at,created_at) VALUES(?,?,?,?,?,?,?,?)""",
            (name.strip(), url.strip(), tier, int(is_primary), int(is_anonymous),
             independence_group, published_at, _now()))
        self.connection.commit()
        return int(cur.lastrowid)

    def add_claim(self, *, text: str, topic: str | None = None) -> int:
        if not text.strip():
            raise ValueError("claim text is required")
        cur = self.connection.execute(
            "INSERT INTO claims(text,topic,created_at) VALUES(?,?,?)",
            (text.strip(), topic, _now()))
        self.connection.commit()
        return int(cur.lastrowid)

    def add_evidence(self, *, claim_id: int, source_id: int, stance: str,
                     confidence: int = 70, excerpt: str | None = None,
                     reviewer_note: str | None = None) -> int:
        if stance not in {"supports", "contradicts", "mentions"}:
            raise ValueError("invalid stance")
        if not 0 <= confidence <= 100:
            raise ValueError("confidence must be between 0 and 100")
        cur = self.connection.execute(
            """INSERT INTO evidence(claim_id,source_id,stance,confidence,
               excerpt,reviewer_note,created_at) VALUES(?,?,?,?,?,?,?)""",
            (claim_id, source_id, stance, confidence, excerpt, reviewer_note, _now()))
        self.connection.commit()
        return int(cur.lastrowid)

    def list_claims(self) -> list[dict[str, Any]]:
        rows = self.connection.execute(
            "SELECT id, text, topic, status, created_at FROM claims ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]

    def report(self, claim_id: int) -> dict[str, Any]:
        claim = self.connection.execute(
            "SELECT * FROM claims WHERE id=?", (claim_id,)).fetchone()
        if claim is None:
            raise KeyError(f"claim {claim_id} not found")
        rows = self.connection.execute("""
            SELECT e.*, s.name AS source_name, s.url AS source_url,
                   s.tier, s.is_primary, s.is_anonymous,
                   s.independence_group, s.published_at
            FROM evidence e JOIN sources s ON s.id=e.source_id
            WHERE e.claim_id=? ORDER BY e.id
        """, (claim_id,)).fetchall()
        inputs = [EvidenceInput(
            source_name=r["source_name"], tier=r["tier"], stance=r["stance"],
            confidence=r["confidence"], is_primary=bool(r["is_primary"]),
            is_anonymous=bool(r["is_anonymous"]),
            independence_group=r["independence_group"]) for r in rows]
        return {
            "claim": dict(claim),
            "assessment": assess_claim(inputs).to_dict(),
            "evidence": [dict(r) for r in rows],
            "generated_at": _now(),
            "disclaimer": "This measures recorded evidence strength, not the probability that a claim is true.",
        }

    def export_json(self, claim_id: int, destination: str | Path) -> None:
        Path(destination).write_text(
            json.dumps(self.report(claim_id), ensure_ascii=False, indent=2),
            encoding="utf-8")