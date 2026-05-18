"""Causal Counterfactual Engine."""

from __future__ import annotations

from typing import Any, List

from .decision_reconstruction import feature_concern
from .schemas import Counterfactual, DecisionRecord, DomainTemplate, FeatureImpact


def _format_suggested_value(direction: str, threshold: Any) -> Any:
    if direction == "higher":
        try:
            return round(float(threshold) * 0.92, 4)
        except (TypeError, ValueError):
            return threshold
    if direction == "lower":
        try:
            return round(float(threshold) * 1.08, 4)
        except (TypeError, ValueError):
            return threshold
    if direction == "equals":
        return f"not_{threshold}"
    if direction == "present":
        return "remove_or_mask_for_audit"
    return threshold


class CausalCounterfactualEngine:
    """Finds minimal causal changes that may flip or stabilize decisions."""

    def generate(
        self,
        record: DecisionRecord,
        template: DomainTemplate,
        impacts: List[FeatureImpact],
        limit: int = 3,
    ) -> List[Counterfactual]:
        candidates: List[Counterfactual] = []

        for impact in impacts:
            rule = template.risk_rules.get(impact.name)
            if not rule:
                continue
            concern = feature_concern(impact.value, rule)
            if concern < 0.35:
                continue

            direction = str(rule.get("direction", "present"))
            threshold = rule.get("threshold")
            suggested = _format_suggested_value(direction, threshold)

            if template.is_adverse(record.decision):
                effect = "may reduce audit severity or flip the adverse outcome"
            else:
                effect = "may reveal how close the current outcome is to a risk boundary"

            effort = "low" if impact.name in template.simulation_controls else "medium"
            candidates.append(
                Counterfactual(
                    feature=impact.name,
                    current_value=impact.value,
                    suggested_value=suggested,
                    expected_effect=effect,
                    effort=effort,
                    rationale=(
                        f"Minimal intervention targets the {impact.name!r} boundary because it was reconstructed "
                        f"as a {impact.direction}."
                    ),
                )
            )

        return candidates[:limit]
