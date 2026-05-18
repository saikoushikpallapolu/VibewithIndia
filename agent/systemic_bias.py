"""Systemic Bias Intelligence."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, List

from .schemas import DecisionRecord, DomainTemplate, RiskSignal


class SystemicBiasIntelligence:
    """Detects proxy discrimination and group-level disparity patterns."""

    def analyze_decision(self, record: DecisionRecord, template: DomainTemplate) -> List[RiskSignal]:
        signals: List[RiskSignal] = []
        is_adverse = template.is_adverse(record.decision)

        exposed = [
            name
            for name in template.protected_attributes
            if name in record.protected_attributes or name in record.features
        ]
        if exposed and is_adverse:
            signals.append(
                RiskSignal(
                    kind="protected_context_adverse_decision",
                    severity="high",
                    message="An adverse decision was made while protected context was available to the audit record.",
                    evidence={"protected_attributes": exposed},
                    confidence=0.78,
                )
            )

        proxy_hits = [name for name in template.proxy_features if name in record.features]
        if proxy_hits and is_adverse:
            signals.append(
                RiskSignal(
                    kind="proxy_feature_discrimination_risk",
                    severity="medium",
                    message="Adverse outcome involved proxy features that can encode protected or socioeconomic status.",
                    evidence={"proxy_features": proxy_hits},
                    confidence=0.72,
                )
            )

        return signals

    def analyze_batch(self, records: Iterable[DecisionRecord], template: DomainTemplate) -> List[RiskSignal]:
        records = list(records)
        signals: List[RiskSignal] = []
        for attribute in template.protected_attributes:
            grouped: Dict[str, List[DecisionRecord]] = defaultdict(list)
            for record in records:
                value = record.protected_attributes.get(attribute, record.features.get(attribute))
                if value not in (None, ""):
                    grouped[str(value)].append(record)

            if len(grouped) < 2:
                continue

            rates = {}
            for value, group in grouped.items():
                adverse = sum(1 for record in group if template.is_adverse(record.decision))
                rates[value] = adverse / len(group)

            highest_group, highest_rate = max(rates.items(), key=lambda item: item[1])
            lowest_group, lowest_rate = min(rates.items(), key=lambda item: item[1])
            disparity = highest_rate - lowest_rate
            if disparity >= 0.2:
                severity = "critical" if disparity >= 0.45 else "high"
                signals.append(
                    RiskSignal(
                        kind="systemic_group_disparity",
                        severity=severity,
                        message=f"Adverse decision rate differs materially across {attribute} groups.",
                        evidence={
                            "attribute": attribute,
                            "highest_group": highest_group,
                            "highest_rate": round(highest_rate, 3),
                            "lowest_group": lowest_group,
                            "lowest_rate": round(lowest_rate, 3),
                            "disparity": round(disparity, 3),
                        },
                        confidence=0.84,
                    )
                )

        return signals
