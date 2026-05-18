"""Hindsight-style memory adapter.

Phase 1 uses local JSON storage so the core engine works offline. The class is
intentionally shaped around retain/recall so it can be swapped for Hindsight
Cloud or the open-source Hindsight API later.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List
from uuid import uuid4

from .schemas import DecisionRecord, MemoryRecall, clamp, utc_now_iso


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MEMORY_PATH = PROJECT_ROOT / "memory" / "banks" / "decision_ledger.json"


class LocalHindsightMemory:
    def __init__(self, path: Path | str = DEFAULT_MEMORY_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read(self) -> List[Dict[str, Any]]:
        if not self.path.exists() or self.path.stat().st_size == 0:
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return data.get("memories", [])
        return []

    def _write(self, memories: List[Dict[str, Any]]) -> None:
        self.path.write_text(json.dumps({"memories": memories}, indent=2), encoding="utf-8")

    def retain(self, record: DecisionRecord, summary: str, risk_score: float, tags: Iterable[str]) -> str:
        memories = self._read()
        memory_id = f"mem_{uuid4().hex[:12]}"
        memories.append(
            {
                "memory_id": memory_id,
                "created_at": utc_now_iso(),
                "domain": record.domain,
                "decision_id": record.decision_id,
                "subject": record.subject,
                "decision": record.decision,
                "summary": summary,
                "risk_score": round(risk_score, 4),
                "feature_keys": sorted(record.features.keys()),
                "protected_values": record.protected_attributes,
                "tags": sorted(set(tags)),
            }
        )
        self._write(memories)
        return memory_id

    def recall(self, record: DecisionRecord, limit: int = 5) -> List[MemoryRecall]:
        recalls: List[MemoryRecall] = []
        current_keys = set(record.features.keys())
        current_protected = set(f"{key}:{value}" for key, value in record.protected_attributes.items())

        for memory in self._read():
            feature_keys = set(memory.get("feature_keys", []))
            remembered_protected = set(
                f"{key}:{value}" for key, value in dict(memory.get("protected_values", {})).items()
            )
            domain_score = 0.35 if memory.get("domain") == record.domain else 0.08
            feature_score = 0.0
            if current_keys or feature_keys:
                feature_score = 0.45 * (len(current_keys & feature_keys) / max(len(current_keys | feature_keys), 1))
            protected_score = 0.0
            if current_protected or remembered_protected:
                protected_score = 0.2 * (
                    len(current_protected & remembered_protected) / max(len(current_protected | remembered_protected), 1)
                )

            similarity = clamp(domain_score + feature_score + protected_score)
            if similarity >= 0.18:
                recalls.append(
                    MemoryRecall(
                        memory_id=str(memory.get("memory_id")),
                        similarity=round(similarity, 4),
                        summary=str(memory.get("summary", "")),
                        domain=str(memory.get("domain", "")),
                        tags=list(memory.get("tags", [])),
                    )
                )

        recalls.sort(key=lambda item: item.similarity, reverse=True)
        return recalls[:limit]
