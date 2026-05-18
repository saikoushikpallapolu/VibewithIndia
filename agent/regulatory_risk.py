"""Regulatory Risk Mapper."""

from __future__ import annotations

from typing import Iterable, List

from .schemas import DomainTemplate, RegulatoryFinding, RiskSignal, score_to_severity, severity_to_score


class RegulatoryRiskMapper:
    """Maps forensic signals to domain-specific governance duties."""

    def map(self, template: DomainTemplate, signals: Iterable[RiskSignal], risk_score: float) -> List[RegulatoryFinding]:
        signals = list(signals)
        findings: List[RegulatoryFinding] = []
        max_signal_score = max([severity_to_score(signal.severity) for signal in signals] or [risk_score])
        severity = score_to_severity(max(max_signal_score, risk_score))

        for framework, obligation in template.compliance_frameworks.items():
            rationale = "No material forensic signal mapped yet; retain trace for baseline governance."
            if signals:
                top = max(signals, key=lambda signal: signal.score)
                rationale = f"Mapped because of {top.kind}: {top.message}"

            findings.append(
                RegulatoryFinding(
                    framework=framework,
                    severity=severity,
                    obligation=obligation,
                    rationale=rationale,
                )
            )

        return findings
