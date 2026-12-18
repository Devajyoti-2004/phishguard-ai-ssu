"""SQLite privacy-first telemetry store and allowlist manager for PhishGuard AI."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import urlparse

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "phishguard.db")


def url_sha256(url: str) -> str:
    return hashlib.sha256(url.strip().encode("utf-8")).hexdigest()


def extract_domain(url: str) -> str:
    raw = (url or "").strip()
    if raw and "://" not in raw:
        raw = "http://" + raw
    host = (urlparse(raw).netloc or "").lower().split("@")[-1].split(":")[0]
    return host


class TelemetryDB:
    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scan_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url_hash TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    verdict TEXT NOT NULL,
                    latency_ms REAL NOT NULL,
                    source TEXT NOT NULL,
                    reasons_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS allowlist (
                    domain TEXT PRIMARY KEY,
                    note TEXT NOT NULL,
                    added_at TEXT NOT NULL
                )
                """
            )

    def is_allowlisted(self, url: str) -> bool:
        domain = extract_domain(url)
        if not domain:
            return False
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM allowlist WHERE domain = ?", (domain,)).fetchone()
            return row is not None

    def add_allowlist(self, domain_or_url: str, note: str = "User reported safe") -> str:
        domain = extract_domain(domain_or_url) if "://" in domain_or_url else domain_or_url.strip().lower()
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO allowlist (domain, note, added_at) VALUES (?, ?, ?)",
                (domain, note, now),
            )
        return domain

    def log_scan(
        self,
        url: str,
        risk_score: int,
        verdict: str,
        latency_ms: float,
        source: str,
        reasons: List[str],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO scan_logs (url_hash, domain, risk_score, verdict, latency_ms, source, reasons_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    url_sha256(url),
                    extract_domain(url) or "unknown",
                    int(risk_score),
                    verdict,
                    round(float(latency_ms), 2),
                    source,
                    json.dumps(reasons),
                    now,
                ),
            )

    def recent_scans(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, url_hash, domain, risk_score, verdict, latency_ms, source, reasons_json, created_at "
                "FROM scan_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        results = []
        for r in rows:
            results.append(
                {
                    "id": r["id"],
                    "url_hash": r["url_hash"][:12] + "...",
                    "domain": r["domain"],
                    "risk_score": r["risk_score"],
                    "verdict": r["verdict"],
                    "latency_ms": r["latency_ms"],
                    "source": r["source"],
                    "reasons": json.loads(r["reasons_json"]),
                    "created_at": r["created_at"],
                }
            )
        return results

    def stats(self) -> Dict[str, Any]:
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) AS c FROM scan_logs").fetchone()["c"]
            blocked = conn.execute("SELECT COUNT(*) AS c FROM scan_logs WHERE verdict = 'PHISHING'").fetchone()["c"]
            suspicious = conn.execute("SELECT COUNT(*) AS c FROM scan_logs WHERE verdict = 'SUSPICIOUS'").fetchone()["c"]
            safe = conn.execute("SELECT COUNT(*) AS c FROM scan_logs WHERE verdict = 'SAFE'").fetchone()["c"]
            avg_lat = conn.execute("SELECT COALESCE(AVG(latency_ms), 0) AS m FROM scan_logs").fetchone()["m"]
            allow_cnt = conn.execute("SELECT COUNT(*) AS c FROM allowlist").fetchone()["c"]
        return {
            "total_scans": total,
            "blocked_phishing": blocked,
            "suspicious_warnings": suspicious,
            "safe_scans": safe,
            "avg_latency_ms": round(float(avg_lat), 2),
            "allowlisted_domains": allow_cnt,
        }
