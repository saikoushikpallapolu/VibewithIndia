"""Specialized audit agents used by the BlackBox orchestration council."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Tuple

from .adversarial_stress import AdversarialStressSimulation
from .cascadeflow_router import AdaptiveCascadeRouting
from .causal_counterfactual import CausalCounterfactualEngine
from .confidence_geometry import ConfidenceGeometry
from .decision_reconstruction import DecisionReconstructionEngine
from .historical_failure import HistoricalFailureIntelligence
from .predictive_risk import PredictiveRiskForecaster
from .regulatory_risk import RegulatoryRiskMapper
from .schemas import AuditAgentFinding, DecisionRecord, DomainTemplate, RiskSignal, to_plain_data, utc_now_iso
from .systemic_bias import SystemicBiasIntelligence


AuditContext = Dict[str, Any]
RiskScorer = Callable[[DecisionRecord, DomainTemplate, list, List[RiskSignal], Dict[str, Any], int], float]


class AuditAgent:
    """A deterministic specialist agent with a role, output, and trace."""

    agent_id = "audit_agent"
    name = "Audit Agent"
    role = "Runs one specialized part of a forensic audit."

    def execute(self, context: AuditContext) -> AuditAgentFinding:
        started_at = utc_now_iso()
        outputs, summary = self.run(context)
        return AuditAgentFinding(
            agent_id=self.agent_id,
            name=self.name,
            role=self.role,
            status="completed",
            summary=summary,
            outputs=to_plain_data(outputs),
            started_at=started_at,
            completed_at=utc_now_iso(),
        )

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        raise NotImplementedError


class DecisionReconstructionAgent(AuditAgent):
    agent_id = "decision_reconstruction_agent"
    name = "Decision Reconstruction Agent"
    role = "Reconstructs observable decision drivers and latent assumptions."

    def __init__(self, engine: DecisionReconstructionEngine):
        self.engine = engine

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        summary, impacts, signals = self.engine.reconstruct(context["record"], context["template"])
        context["reconstruction_summary"] = summary
        context["impacts"] = impacts
        context["reconstruction_signals"] = signals
        return (
            {"top_features": [impact.name for impact in impacts[:3]], "signal_count": len(signals)},
            "Reconstructed the decision drivers and exposed latent assumption signals.",
        )


class ConfidenceGeometryAgent(AuditAgent):
    agent_id = "confidence_geometry_agent"
    name = "Confidence Geometry Agent"
    role = "Maps confidence into boundary fragility and uncertainty zones."

    def __init__(self, geometry: ConfidenceGeometry):
        self.geometry = geometry

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        geometry = self.geometry.analyze(context["record"], context["template"], context["impacts"])
        context["confidence_geometry"] = geometry
        return (
            {
                "classification_region": geometry["classification_region"],
                "uncertainty_score": geometry["uncertainty_score"],
                "boundary_fragility": geometry["boundary_fragility"],
            },
            "Mapped the decision into an uncertainty and boundary-fragility region.",
        )


class SystemicBiasAgent(AuditAgent):
    agent_id = "systemic_bias_agent"
    name = "Systemic Bias Agent"
    role = "Detects protected-context exposure and proxy discrimination risk."

    def __init__(self, bias: SystemicBiasIntelligence):
        self.bias = bias

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        signals = self.bias.analyze_decision(context["record"], context["template"])
        context["decision_bias"] = signals
        return (
            {"signal_count": len(signals), "signal_kinds": [signal.kind for signal in signals]},
            "Checked protected attributes and proxy features for systemic fairness risk.",
        )


class AdversarialStressAgent(AuditAgent):
    agent_id = "adversarial_stress_agent"
    name = "Adversarial Stress Agent"
    role = "Perturbs the audit surface to find fragile or gameable decisions."

    def __init__(self, adversarial: AdversarialStressSimulation):
        self.adversarial = adversarial

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        findings = self.adversarial.stress(context["record"], context["template"])
        context["adversarial_findings"] = findings
        return (
            {"finding_count": len(findings), "finding_kinds": [finding.kind for finding in findings]},
            "Stress-tested nearby inputs and proxy surfaces for fragility.",
        )


class HistoricalFailureAgent(AuditAgent):
    agent_id = "historical_failure_agent"
    name = "Historical Failure Agent"
    role = "Uses Hindsight-style memory to recall similar prior audit failures."

    def __init__(self, history: HistoricalFailureIntelligence):
        self.history = history

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        memories = self.history.recall_patterns(context["record"])
        context["historical_patterns"] = memories
        return (
            {"recall_count": len(memories), "top_similarity": memories[0].similarity if memories else 0.0},
            "Recalled similar historical patterns from the audit memory bank.",
        )


class ForensicRiskSynthesisAgent(AuditAgent):
    agent_id = "forensic_risk_synthesis_agent"
    name = "Forensic Risk Synthesis Agent"
    role = "Combines specialist evidence into a single preliminary governance risk."

    def __init__(self, risk_scorer: RiskScorer):
        self.risk_scorer = risk_scorer

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        risk_signals = context["reconstruction_signals"] + context["decision_bias"]
        all_signals = risk_signals + context["adversarial_findings"]
        risk_score = self.risk_scorer(
            context["record"],
            context["template"],
            context["impacts"],
            all_signals,
            context["confidence_geometry"],
            len(context["historical_patterns"]),
        )
        context["risk_signals"] = risk_signals
        context["all_signals"] = all_signals
        context["preliminary_risk"] = risk_score
        return (
            {"preliminary_risk": risk_score, "signal_count": len(all_signals)},
            "Synthesized reconstruction, bias, stress, uncertainty, and memory evidence into risk.",
        )


class AdaptiveCascadeRoutingAgent(AuditAgent):
    agent_id = "adaptive_cascade_routing_agent"
    name = "Adaptive Cascade Routing Agent"
    role = "Chooses audit depth and model route using risk, uncertainty, budget, and policy."

    def __init__(self, router: AdaptiveCascadeRouting):
        self.router = router

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        trace = self.router.route(
            record=context["record"],
            template=context["template"],
            preliminary_risk=context["preliminary_risk"],
            uncertainty_score=float(context["confidence_geometry"].get("uncertainty_score", 0.0)),
            signal_count=len(context["all_signals"]),
            budget_remaining=context["budget_remaining"],
        )
        context["cascade_trace"] = trace
        return (
            {
                "route": trace.route,
                "model": trace.model,
                "audit_depth": trace.audit_depth,
                "estimated_cost": trace.estimated_cost,
            },
            "Selected the cascade route and audit depth for this decision.",
        )


class CausalCounterfactualAgent(AuditAgent):
    agent_id = "causal_counterfactual_agent"
    name = "Causal Counterfactual Agent"
    role = "Finds minimal meaningful changes that could flip or stabilize a decision."

    def __init__(self, counterfactuals: CausalCounterfactualEngine):
        self.counterfactuals = counterfactuals

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        counterfactuals = self.counterfactuals.generate(
            context["record"], context["template"], context["impacts"]
        )
        context["counterfactuals"] = counterfactuals
        return (
            {"counterfactual_count": len(counterfactuals), "features": [item.feature for item in counterfactuals]},
            "Generated causal counterfactuals for audit interrogation.",
        )


class RegulatoryRiskAgent(AuditAgent):
    agent_id = "regulatory_risk_agent"
    name = "Regulatory Risk Agent"
    role = "Maps forensic evidence to domain-specific governance obligations."

    def __init__(self, regulatory: RegulatoryRiskMapper):
        self.regulatory = regulatory

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        findings = self.regulatory.map(
            context["template"], context["all_signals"], context["preliminary_risk"]
        )
        context["regulatory_findings"] = findings
        return (
            {"finding_count": len(findings), "frameworks": [finding.framework for finding in findings]},
            "Mapped current evidence to regulatory and governance obligations.",
        )


class PredictiveRiskAgent(AuditAgent):
    agent_id = "predictive_risk_agent"
    name = "Predictive Risk Agent"
    role = "Forecasts future governance failures from current and remembered evidence."

    def __init__(self, forecaster: PredictiveRiskForecaster):
        self.forecaster = forecaster

    def run(self, context: AuditContext) -> Tuple[Dict[str, Any], str]:
        forecast = self.forecaster.forecast(
            context["preliminary_risk"],
            context["all_signals"],
            context["confidence_geometry"],
            context["historical_patterns"],
        )
        context["predictive_forecast"] = forecast
        return (
            {"forecast_count": len(forecast), "forecast_kinds": [item.kind for item in forecast]},
            "Forecasted likely future audit failures and instability patterns.",
        )


class AuditAgentCouncil:
    """Runs BlackBox as a coordinated multi-agent forensic council."""

    def __init__(
        self,
        reconstruction: DecisionReconstructionEngine,
        geometry: ConfidenceGeometry,
        bias: SystemicBiasIntelligence,
        adversarial: AdversarialStressSimulation,
        history: HistoricalFailureIntelligence,
        risk_scorer: RiskScorer,
        router: AdaptiveCascadeRouting,
        counterfactuals: CausalCounterfactualEngine,
        regulatory: RegulatoryRiskMapper,
        forecaster: PredictiveRiskForecaster,
    ):
        self.agents: List[AuditAgent] = [
            DecisionReconstructionAgent(reconstruction),
            ConfidenceGeometryAgent(geometry),
            SystemicBiasAgent(bias),
            AdversarialStressAgent(adversarial),
            HistoricalFailureAgent(history),
            ForensicRiskSynthesisAgent(risk_scorer),
            AdaptiveCascadeRoutingAgent(router),
            CausalCounterfactualAgent(counterfactuals),
            RegulatoryRiskAgent(regulatory),
            PredictiveRiskAgent(forecaster),
        ]

    def run(self, record: DecisionRecord, template: DomainTemplate, budget_remaining: float) -> AuditContext:
        context: AuditContext = {
            "record": record,
            "template": template,
            "budget_remaining": budget_remaining,
            "agent_findings": [],
        }
        for agent in self.agents:
            finding = agent.execute(context)
            context["agent_findings"].append(finding)
        return context
