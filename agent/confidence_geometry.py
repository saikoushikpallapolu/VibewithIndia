"""Confidence Geometry."""

from __future__ import annotations

from typing import Any, Dict, List

from .schemas import DecisionRecord, DomainTemplate, FeatureImpact, clamp


class ConfidenceGeometry:
    """Maps scalar confidence into boundary fragility and ambiguity zones."""

    def analyze(
        self, record: DecisionRecord, template: DomainTemplate, impacts: List[FeatureImpact]
    ) -> Dict[str, Any]:
        confidence = clamp(float(record.confidence))
        margin = abs(confidence - 0.5)
        uncertainty_score = round(1.0 - min(margin * 2, 1.0), 4)

        high_driver_count = sum(1 for impact in impacts if impact.contribution >= 0.12)
        if uncertainty_score >= 0.68:
            region = "ambiguity_zone"
        elif high_driver_count >= 3 and uncertainty_score >= 0.35:
            region = "crowded_boundary"
        else:
            region = "stable_region"

        fragility = "high" if region == "ambiguity_zone" else "medium" if region == "crowded_boundary" else "low"
        return {
            "confidence": confidence,
            "decision_margin": round(margin, 4),
            "uncertainty_score": uncertainty_score,
            "classification_region": region,
            "boundary_fragility": fragility,
            "driver_count": len(impacts),
            "high_driver_count": high_driver_count,
            "interpretation": (
                "Decision sits near an uncertainty boundary."
                if region == "ambiguity_zone"
                else "Decision has multiple strong drivers and should be watched for instability."
                if region == "crowded_boundary"
                else "Decision appears geometrically stable under current evidence."
            ),
        }
