"""Shared data contracts for the BlackBox forensic audit engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


def severity_to_score(severity: str) -> float:
    return {
        "info": 0.1,
        "low": 0.25,
        "medium": 0.5,
        "high": 0.75,
        "critical": 0.95,
    }.get(severity.lower(), 0.35)


def score_to_severity(score: float) -> str:
    score = clamp(score)
    if score >= 0.85:
        return "critical"
    if score >= 0.68:
        return "high"
    if score >= 0.4:
        return "medium"
    if score >= 0.18:
        return "low"
    return "info"


def to_plain_data(value: Any) -> Any:
    if is_dataclass(value):
        return {key: to_plain_data(item) for key, item in asdict(value).items()}
    if isinstance(value, list):
        return [to_plain_data(item) for item in value]
    if isinstance(value, dict):
        return {str(key): to_plain_data(item) for key, item in value.items()}
    return value


@dataclass
class FeatureImpact:
    name: str
    value: Any
    contribution: float
    direction: str
    rationale: str


@dataclass
class RiskSignal:
    kind: str
    severity: str
    message: str
    evidence: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.7

    @property
    def score(self) -> float:
        return severity_to_score(self.severity) * clamp(self.confidence)


@dataclass
class Counterfactual:
    feature: str
    current_value: Any
    suggested_value: Any
    expected_effect: str
    effort: str
    rationale: str


@dataclass
class RegulatoryFinding:
    framework: str
    severity: str
    obligation: str
    rationale: str


@dataclass
class MemoryRecall:
    memory_id: str
    similarity: float
    summary: str
    domain: str
    tags: List[str] = field(default_factory=list)


@dataclass
class ForecastSignal:
    kind: str
    trend: str
    severity: str
    horizon: str
    rationale: str


@dataclass
class CascadeTrace:
    route: str
    model: str
    audit_depth: str
    estimated_cost: float
    estimated_latency_ms: int
    escalation_reason: str
    budget_remaining: float
    policy_actions: List[str] = field(default_factory=list)


@dataclass
class AuditAgentFinding:
    agent_id: str
    name: str
    role: str
    status: str
    summary: str
    outputs: Dict[str, Any] = field(default_factory=dict)
    started_at: str = field(default_factory=utc_now_iso)
    completed_at: str = field(default_factory=utc_now_iso)


@dataclass
class DecisionRecord:
    decision_id: str
    domain: str
    subject: str
    decision: str
    confidence: float
    features: Dict[str, Any]
    protected_attributes: Dict[str, Any] = field(default_factory=dict)
    model_metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=utc_now_iso)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DecisionRecord":
        required = ["decision_id", "domain", "subject", "decision", "features"]
        missing = [key for key in required if key not in data]
        if missing:
            raise ValueError(f"DecisionRecord missing required fields: {', '.join(missing)}")

        confidence = float(data.get("confidence", 0.5))
        return cls(
            decision_id=str(data["decision_id"]),
            domain=str(data["domain"]),
            subject=str(data["subject"]),
            decision=str(data["decision"]),
            confidence=clamp(confidence),
            features=dict(data.get("features") or {}),
            protected_attributes=dict(data.get("protected_attributes") or {}),
            model_metadata=dict(data.get("model_metadata") or {}),
            timestamp=str(data.get("timestamp") or utc_now_iso()),
        )


@dataclass
class DomainTemplate:
    domain: str
    display_name: str
    description: str
    decision_labels: List[str]
    adverse_labels: List[str]
    protected_attributes: List[str]
    sensitive_features: List[str]
    proxy_features: List[str]
    numeric_features: List[str]
    compliance_frameworks: Dict[str, str]
    risk_rules: Dict[str, Dict[str, Any]]
    escalation_threshold: float = 0.68
    simulation_controls: List[str] = field(default_factory=list)

    def is_adverse(self, decision: str) -> bool:
        normalized = decision.lower().replace(" ", "_")
        return normalized in {label.lower().replace(" ", "_") for label in self.adverse_labels}

    def all_known_features(self) -> List[str]:
        names = set(self.sensitive_features)
        names.update(self.proxy_features)
        names.update(self.numeric_features)
        names.update(self.risk_rules.keys())
        return sorted(names)


@dataclass
class AuditResult:
    audit_id: str
    decision_id: str
    domain: str
    decision: str
    verdict: str
    risk_score: float
    audit_depth: str
    reconstruction_summary: str
    feature_impacts: List[FeatureImpact]
    counterfactuals: List[Counterfactual]
    risk_signals: List[RiskSignal]
    regulatory_findings: List[RegulatoryFinding]
    confidence_geometry: Dict[str, Any]
    adversarial_findings: List[RiskSignal]
    historical_patterns: List[MemoryRecall]
    predictive_forecast: List[ForecastSignal]
    agent_findings: List[AuditAgentFinding]
    cascade_trace: CascadeTrace
    trace_events: List[Dict[str, Any]]
    recommendations: List[str]
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> Dict[str, Any]:
        return to_plain_data(self)


def average(values: Iterable[float], default: float = 0.0) -> float:
    values = list(values)
    if not values:
        return default
    return sum(values) / len(values)
