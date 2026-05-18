"""Forensic Trace Ledger."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict
from uuid import uuid4

from .schemas import utc_now_iso


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRACE_PATH = PROJECT_ROOT / "memory" / "banks" / "audit_sessions.jsonl"


class ForensicTraceLedger:
    def __init__(self, path: Path | str = DEFAULT_TRACE_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def event(self, stage: str, detail: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "event_id": f"evt_{uuid4().hex[:10]}",
            "timestamp": utc_now_iso(),
            "stage": stage,
            "detail": detail,
        }

    def append_result(self, audit_id: str, payload: Dict[str, Any]) -> None:
        entry = {
            "audit_id": audit_id,
            "timestamp": utc_now_iso(),
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, sort_keys=True) + "\n")
