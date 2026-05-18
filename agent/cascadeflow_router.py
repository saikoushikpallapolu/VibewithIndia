"""Adaptive Cascade Routing.

This is a deterministic cascadeflow-style router for Phase 1. It exposes the
same product behavior we want in the demo: audit depth, model selection, budget
guardrails, and escalation reasons. The implementation can later call the real
`cascadeflow` package without changing the rest of the engine.
"""

from __future__ import annotations

from .schemas import CascadeTrace, DecisionRecord, DomainTemplate


class AdaptiveCascadeRouting:
    def route(
        self,
        record: DecisionRecord,
        template: DomainTemplate,
        preliminary_risk: float,
        uncertainty_score: float,
        signal_count: int,
        budget_remaining: float = 1.0,
    ) -> CascadeTrace:
        policy_actions = ["record_trace"]

        if budget_remaining < 0.01:
            return CascadeTrace(
                route="budget_guardrail",
                model="local-small-auditor",
                audit_depth="minimal",
                estimated_cost=0.0,
                estimated_latency_ms=120,
                escalation_reason="Budget exhausted; switched to local minimal audit.",
                budget_remaining=round(budget_remaining, 4),
                policy_actions=policy_actions + ["switch_model"],
            )

        if (
            preliminary_risk >= template.escalation_threshold
            or uncertainty_score >= 0.65
            or signal_count >= 4
        ):
            return CascadeTrace(
                route="escalated_forensic_review",
                model="verifier-large",
                audit_depth="deep",
                estimated_cost=0.035,
                estimated_latency_ms=1800,
                escalation_reason="High risk, uncertainty, or signal density required deeper audit verification.",
                budget_remaining=round(max(0.0, budget_remaining - 0.035), 4),
                policy_actions=policy_actions + ["switch_model", "deep_verify"],
            )

        if preliminary_risk >= 0.4:
            return CascadeTrace(
                route="balanced_governance_review",
                model="balanced-auditor",
                audit_depth="standard",
                estimated_cost=0.012,
                estimated_latency_ms=850,
                escalation_reason="Moderate risk required standard governance review.",
                budget_remaining=round(max(0.0, budget_remaining - 0.012), 4),
                policy_actions=policy_actions + ["allow"],
            )

        return CascadeTrace(
            route="rapid_screen",
            model="fast-cheap-auditor",
            audit_depth="shallow",
            estimated_cost=0.003,
            estimated_latency_ms=240,
            escalation_reason="Low-risk decision was handled by fast screening path.",
            budget_remaining=round(max(0.0, budget_remaining - 0.003), 4),
            policy_actions=policy_actions + ["allow"],
        )


def route_audit(*args, **kwargs) -> CascadeTrace:
    return AdaptiveCascadeRouting().route(*args, **kwargs)
