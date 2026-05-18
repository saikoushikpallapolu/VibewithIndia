"""Historical Failure Intelligence powered by Hindsight-style memory."""

from __future__ import annotations

from typing import Iterable, List

from .hindsight_memory import LocalHindsightMemory
from .schemas import DecisionRecord, MemoryRecall, RiskSignal


class HistoricalFailureIntelligence:
    def __init__(self, memory: LocalHindsightMemory | None = None):
        self.memory = memory or LocalHindsightMemory()

    def recall_patterns(self, record: DecisionRecord, limit: int = 5) -> List[MemoryRecall]:
        return self.memory.recall(record, limit=limit)

    def retain_audit(
        self,
        record: DecisionRecord,
        summary: str,
        risk_score: float,
        signals: Iterable[RiskSignal],
    ) -> str:
        tags = [record.domain, f"decision:{record.decision}"]
        tags.extend(signal.kind for signal in signals)
        return self.memory.retain(record, summary, risk_score, tags)
