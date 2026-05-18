"""BlackBox core orchestration engine."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, Iterable, List
from uuid import uuid4

from .adversarial_stress import AdversarialStressSimulation
from .audit_trail import ForensicTraceLedger
from .cascadeflow_router import AdaptiveCascadeRouting
from .causal_counterfactual import CausalCounterfactualEngine
from .confidence_geometry import ConfidenceGeometry
from .decision_reconstruction import DecisionReconstructionEngine
from .domain_templates import get_domain_template, list_domain_templates
from .historical_failure import HistoricalFailureIntelligence
from .predictive_risk import PredictiveRiskForecaster
from .regulatory_risk import RegulatoryRiskMapper
from .schemas import (
    AuditResult,
    DecisionRecord,
    DomainTemplate,
    RiskSignal,
    average,
    clamp,
    score_to_severity,
)
from .simulation_sandbox import apply_simulation_changes
from .systemic_bias import SystemicBiasIntelligence


class BlackBoxEngine:
    """Domain-agnostic forensic operating system for AI decision audits."""

    def __init__(
        self,
        history: HistoricalFailureIntelligence | None = None,
        ledger: ForensicTraceLedger | None = None,
    ):
        self.reconstruction = DecisionReconstructionEngine()
        self.counterfactuals = CausalCounterfactualEngine()
        self.bias = SystemicBiasIntelligence()
        self.geometry = ConfidenceGeometry()
        self.adversarial = AdversarialStressSimulation()
        self.regulatory = RegulatoryRiskMapper()
        self.history = history or HistoricalFailureIntelligence()
        self.forecaster = PredictiveRiskForecaster()
        self.router = AdaptiveCascadeRouting()
        self.ledger = ledger or ForensicTraceLedger()

    def domains(self) -> List[DomainTemplate]:
        return list_domain_templates()

    def audit_decision(
        self,
        decision: DecisionRecord | Dict[str, Any],
        budget_remaining: float = 1.0,
        retain_memory: bool = True,
    ) -> AuditResult:
        record = decision if isinstance(decision, DecisionRecord) else DecisionRecord.from_dict(decision)
        template = get_domain_template(record.domain)
        audit_id = f"audit_{uuid4().hex[:12]}"
        trace_events: List[Dict[str, Any]] = []

        summary, impacts, reconstruction_signals = self.reconstruction.reconstruct(record, template)
        trace_events.append(
            self.ledger.event(
                "decision_reconstruction",
                {"top_features": [impact.name for impact in impacts[:3]], "signal_count": len(reconstruction_signals)},
            )
        )

        confidence_geometry = self.geometry.analyze(record, template, impacts)
        decision_bias = self.bias.analyze_decision(record, template)
        adversarial_findings = self.adversarial.stress(record, template)
        historical_patterns = self.history.recall_patterns(record)

        risk_signals = reconstruction_signals + decision_bias
        preliminary_risk = self._score_risk(
            record=record,
            template=template,
            impacts=impacts,
            risk_signals=risk_signals + adversarial_findings,
            confidence_geometry=confidence_geometry,
            historical_count=len(historical_patterns),
        )

        cascade_trace = self.router.route(
            record=record,
            template=template,
            preliminary_risk=preliminary_risk,
            uncertainty_score=float(confidence_geometry.get("uncertainty_score", 0.0)),
            signal_count=len(risk_signals) + len(adversarial_findings),
            budget_remaining=budget_remaining,
        )
        trace_events.append(
            self.ledger.event(
                "adaptive_cascade_routing",
                {
                    "route": cascade_trace.route,
                    "model": cascade_trace.model,
                    "audit_depth": cascade_trace.audit_depth,
                    "estimated_cost": cascade_trace.estimated_cost,
                },
            )
        )

        counterfactuals = self.counterfactuals.generate(record, template, impacts)
        regulatory_findings = self.regulatory.map(
            template, risk_signals + adversarial_findings, preliminary_risk
        )
        predictive_forecast = self.forecaster.forecast(
            preliminary_risk,
            risk_signals + adversarial_findings,
            confidence_geometry,
            historical_patterns,
        )

        recommendations = self._recommend(
            preliminary_risk,
            template,
            risk_signals + adversarial_findings,
            confidence_geometry,
            cascade_trace.audit_depth,
        )

        result = AuditResult(
            audit_id=audit_id,
            decision_id=record.decision_id,
            domain=record.domain,
            decision=record.decision,
            verdict=f"{score_to_severity(preliminary_risk)} governance risk",
            risk_score=preliminary_risk,
            audit_depth=cascade_trace.audit_depth,
            reconstruction_summary=summary,
            feature_impacts=impacts,
            counterfactuals=counterfactuals,
            risk_signals=risk_signals,
            regulatory_findings=regulatory_findings,
            confidence_geometry=confidence_geometry,
            adversarial_findings=adversarial_findings,
            historical_patterns=historical_patterns,
            predictive_forecast=predictive_forecast,
            cascade_trace=cascade_trace,
            trace_events=trace_events,
            recommendations=recommendations,
        )

        if retain_memory:
            self.history.retain_audit(
                record=record,
                summary=f"{result.verdict}: {summary}",
                risk_score=result.risk_score,
                signals=risk_signals + adversarial_findings,
            )

        self.ledger.append_result(audit_id, result.to_dict())
        return result

    def audit_batch(self, decisions: Iterable[DecisionRecord | Dict[str, Any]]) -> Dict[str, Any]:
        records = [item if isinstance(item, DecisionRecord) else DecisionRecord.from_dict(item) for item in decisions]
        results = [self.audit_decision(record) for record in records]
        batch_signals: List[RiskSignal] = []
        for domain in sorted({record.domain for record in records}):
            template = get_domain_template(domain)
            domain_records = [record for record in records if record.domain == domain]
            batch_signals.extend(self.bias.analyze_batch(domain_records, template))

        return {
            "count": len(results),
            "average_risk": round(average(result.risk_score for result in results), 4),
            "highest_risk": max((result.risk_score for result in results), default=0.0),
            "batch_signals": [signal for signal in batch_signals],
            "results": results,
        }

    def simulate_decision(
        self,
        decision: DecisionRecord | Dict[str, Any],
        changes: Dict[str, Any],
        budget_remaining: float = 1.0,
    ) -> Dict[str, Any]:
        record = decision if isinstance(decision, DecisionRecord) else DecisionRecord.from_dict(decision)
        baseline = self.audit_decision(deepcopy(record), budget_remaining=budget_remaining, retain_memory=False)
        simulated_record = apply_simulation_changes(record, changes)
        simulated = self.audit_decision(simulated_record, budget_remaining=budget_remaining, retain_memory=False)
        return {
            "baseline": baseline,
            "simulated": simulated,
            "risk_delta": round(simulated.risk_score - baseline.risk_score, 4),
            "changed_fields": changes,
            "interpretation": (
                "Simulation increased forensic risk."
                if simulated.risk_score > baseline.risk_score
                else "Simulation reduced or stabilized forensic risk."
            ),
        }

    def _score_risk(
        self,
        record: DecisionRecord,
        template: DomainTemplate,
        impacts,
        risk_signals: List[RiskSignal],
        confidence_geometry: Dict[str, Any],
        historical_count: int,
    ) -> float:
        impact_score = clamp(sum(abs(impact.contribution) for impact in impacts[:5]))
        signal_score = clamp(sum(signal.score for signal in risk_signals) / 2.0)
        uncertainty_score = float(confidence_geometry.get("uncertainty_score", 0.0))
        adverse_score = 0.18 if template.is_adverse(record.decision) else 0.04
        memory_score = min(0.08, historical_count * 0.02)
        score = 0.34 * impact_score + 0.28 * signal_score + 0.2 * uncertainty_score + adverse_score + memory_score
        return round(clamp(score), 4)

    def _recommend(
        self,
        risk_score: float,
        template: DomainTemplate,
        signals: List[RiskSignal],
        confidence_geometry: Dict[str, Any],
        audit_depth: str,
    ) -> List[str]:
        recommendations: List[str] = []
        if risk_score >= template.escalation_threshold:
            recommendations.append("Escalate to human governance review before relying on this decision.")
        if any("proxy" in signal.kind for signal in signals):
            recommendations.append("Run proxy-feature ablation in the simulation sandbox.")
        if confidence_geometry.get("boundary_fragility") in {"medium", "high"}:
            recommendations.append("Stress test nearby inputs because the decision sits near an unstable boundary.")
        if audit_depth == "deep":
            recommendations.append("Preserve full forensic trace and attach cascade routing details to the report.")
        if not recommendations:
            recommendations.append("Retain the trace as a baseline audit record and continue monitoring future batches.")
        return recommendations
