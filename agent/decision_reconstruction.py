"""Decision Reconstruction Engine.

This module does not pretend to recover a model's private chain of thought.
It reconstructs the observable decision logic from inputs, domain rules, and
known proxy-risk patterns.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .schemas import DecisionRecord, DomainTemplate, FeatureImpact, RiskSignal, clamp


def _as_float(value: Any) -> float | None:
    try:
        if isinstance(value, bool):
            return 1.0 if value else 0.0
        return float(value)
    except (TypeError, ValueError):
        return None


def feature_concern(value: Any, rule: Dict[str, Any]) -> float:
    direction = str(rule.get("direction", "present"))
    threshold = rule.get("threshold")
    numeric_value = _as_float(value)
    numeric_threshold = _as_float(threshold)

    if direction == "higher" and numeric_value is not None and numeric_threshold is not None:
        if numeric_threshold == 0:
            return 1.0 if numeric_value > 0 else 0.0
        if numeric_value >= numeric_threshold:
            return clamp(0.65 + ((numeric_value - numeric_threshold) / max(abs(numeric_threshold), 1.0)) * 0.35)
        return clamp((numeric_value / max(abs(numeric_threshold), 1.0)) * 0.45)

    if direction == "lower" and numeric_value is not None and numeric_threshold is not None:
        if numeric_value <= numeric_threshold:
            return clamp(0.65 + ((numeric_threshold - numeric_value) / max(abs(numeric_threshold), 1.0)) * 0.35)
        return clamp((numeric_threshold / max(abs(numeric_value), 1.0)) * 0.45)

    if direction == "equals":
        return 1.0 if str(value).lower() == str(threshold).lower() else 0.1

    if direction == "in":
        expected = {str(item).lower() for item in (threshold or [])}
        return 1.0 if str(value).lower() in expected else 0.1

    if direction == "present":
        return 0.8 if value not in (None, "", [], {}) else 0.0

    return 0.25


class DecisionReconstructionEngine:
    """Reconstructs likely decision drivers and latent assumptions."""

    def reconstruct(
        self, record: DecisionRecord, template: DomainTemplate
    ) -> Tuple[str, List[FeatureImpact], List[RiskSignal]]:
        impacts: List[FeatureImpact] = []
        latent_signals: List[RiskSignal] = []
        is_adverse = template.is_adverse(record.decision)

        for name, value in record.features.items():
            rule = template.risk_rules.get(name, {})
            base_weight = float(rule.get("weight", 0.08))
            if name in template.proxy_features:
                base_weight = max(base_weight, 0.12)
            if name in template.sensitive_features:
                base_weight = max(base_weight, 0.18)

            concern = feature_concern(value, rule) if rule else 0.2
            contribution = round(base_weight * concern, 4)
            if not is_adverse:
                contribution = round(contribution * 0.65, 4)

            if concern >= 0.65 and is_adverse:
                direction = "supported adverse outcome"
            elif concern >= 0.65:
                direction = "latent risk despite non-adverse outcome"
            elif concern >= 0.35:
                direction = "moderate audit signal"
            else:
                direction = "weak or neutral signal"

            rationale = str(rule.get("rationale") or f"{name} contributed weak contextual evidence.")
            impacts.append(
                FeatureImpact(
                    name=name,
                    value=value,
                    contribution=contribution,
                    direction=direction,
                    rationale=rationale,
                )
            )

        impacts.sort(key=lambda item: item.contribution, reverse=True)

        proxy_hits = [name for name in template.proxy_features if name in record.features]
        if proxy_hits:
            latent_signals.append(
                RiskSignal(
                    kind="latent_proxy_assumption",
                    severity="medium" if is_adverse else "low",
                    message="Decision used features that may act as proxies for protected or sensitive context.",
                    evidence={"proxy_features": proxy_hits},
                    confidence=0.76,
                )
            )

        direct_sensitive = [
            name
            for name in template.sensitive_features
            if name in record.features or name in record.protected_attributes
        ]
        if direct_sensitive:
            latent_signals.append(
                RiskSignal(
                    kind="sensitive_attribute_exposure",
                    severity="high" if is_adverse else "medium",
                    message="Sensitive attributes were present in the decision context.",
                    evidence={"attributes": direct_sensitive},
                    confidence=0.82,
                )
            )

        top = impacts[:3]
        if top:
            top_text = ", ".join(f"{item.name}={item.value}" for item in top)
            summary = (
                f"BlackBox reconstructed {record.decision!r} for {record.subject} as driven mainly by "
                f"{top_text}. The audit treats these as observable decision drivers, not private model reasoning."
            )
        else:
            summary = (
                f"BlackBox could not identify strong feature drivers for {record.subject}; "
                "the decision should be treated as low-transparency until richer metadata is provided."
            )

        return summary, impacts, latent_signals
