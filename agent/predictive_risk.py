"""Predictive Risk Forecasting."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List

from .schemas import ForecastSignal, MemoryRecall, RiskSignal


class PredictiveRiskForecaster:
    """Forecasts likely future audit failures from current and remembered evidence."""

    def forecast(
        self,
        risk_score: float,
        risk_signals: Iterable[RiskSignal],
        confidence_geometry: Dict[str, Any],
        memories: Iterable[MemoryRecall],
    ) -> List[ForecastSignal]:
        signals = list(risk_signals)
        memories = list(memories)
        forecasts: List[ForecastSignal] = []

        if risk_score >= 0.72:
            forecasts.append(
                ForecastSignal(
                    kind="near_term_governance_failure",
                    trend="rising",
                    severity="high",
                    horizon="next audit cycle",
                    rationale="Current forensic risk is already high enough to predict repeated review failures without mitigation.",
                )
            )

        if len([memory for memory in memories if memory.similarity >= 0.5]) >= 2:
            forecasts.append(
                ForecastSignal(
                    kind="recurring_failure_archetype",
                    trend="persistent",
                    severity="high",
                    horizon="30 days",
                    rationale="Hindsight memory found multiple similar prior failures, indicating a repeatable pattern.",
                )
            )

        if confidence_geometry.get("uncertainty_score", 0) >= 0.65:
            forecasts.append(
                ForecastSignal(
                    kind="instability_growth",
                    trend="rising",
                    severity="medium",
                    horizon="next model update",
                    rationale="Confidence geometry places the decision near an ambiguity boundary.",
                )
            )

        if any("disparity" in signal.kind or "proxy" in signal.kind for signal in signals):
            forecasts.append(
                ForecastSignal(
                    kind="systemic_bias_trend",
                    trend="watch",
                    severity="medium",
                    horizon="next batch",
                    rationale="Current proxy or disparity signals could become systemic if repeated across batches.",
                )
            )

        return forecasts
