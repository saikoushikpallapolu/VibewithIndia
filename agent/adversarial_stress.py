"""Adversarial Stress Simulation."""

from __future__ import annotations

from typing import Any, List

from .decision_reconstruction import _as_float
from .schemas import DecisionRecord, DomainTemplate, RiskSignal


class AdversarialStressSimulation:
    """Looks for fragile decision boundaries and proxy attack surfaces."""

    def stress(self, record: DecisionRecord, template: DomainTemplate) -> List[RiskSignal]:
        findings: List[RiskSignal] = []

        for feature in template.simulation_controls:
            if feature not in record.features or feature not in template.risk_rules:
                continue
            value = _as_float(record.features[feature])
            threshold = _as_float(template.risk_rules[feature].get("threshold"))
            if value is None or threshold is None:
                continue

            distance = abs(value - threshold) / max(abs(threshold), 1.0)
            if distance <= 0.12:
                findings.append(
                    RiskSignal(
                        kind="adversarial_boundary_fragility",
                        severity="high",
                        message=f"Small perturbations to {feature} may change the audit outcome.",
                        evidence={"feature": feature, "value": value, "threshold": threshold, "relative_distance": round(distance, 4)},
                        confidence=0.8,
                    )
                )

        proxy_hits = [name for name in template.proxy_features if name in record.features]
        if proxy_hits:
            findings.append(
                RiskSignal(
                    kind="proxy_attack_surface",
                    severity="medium",
                    message="Proxy fields create an attack surface for gaming or indirect discrimination.",
                    evidence={"proxy_features": proxy_hits},
                    confidence=0.7,
                )
            )

        return findings
