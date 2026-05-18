"""Domain templates that make BlackBox general without hardcoded demos."""

from __future__ import annotations

from typing import Dict, List

from .schemas import DomainTemplate


def _rule(direction: str, threshold, weight: float, rationale: str) -> Dict[str, object]:
    return {
        "direction": direction,
        "threshold": threshold,
        "weight": weight,
        "rationale": rationale,
    }


DOMAIN_TEMPLATES: Dict[str, DomainTemplate] = {
    "deepfake_detection": DomainTemplate(
        domain="deepfake_detection",
        display_name="Deepfake Detection Audit",
        description="Audits AI media-authenticity decisions for provenance, manipulation, and escalation reliability.",
        decision_labels=["authentic", "synthetic", "needs_review"],
        adverse_labels=["synthetic", "needs_review"],
        protected_attributes=["public_figure_status", "region", "language"],
        sensitive_features=["face_match_score", "voice_match_score", "source_identity"],
        proxy_features=["upload_region", "device_fingerprint", "language"],
        numeric_features=["manipulation_score", "metadata_integrity", "source_trust", "virality_score"],
        compliance_frameworks={
            "Content Authenticity": "Preserve provenance evidence and disclose synthetic-media uncertainty.",
            "Platform Safety": "Escalate high-virality uncertain content for human review.",
        },
        risk_rules={
            "manipulation_score": _rule("higher", 0.68, 0.35, "High artifact score can drive synthetic-media classification."),
            "metadata_integrity": _rule("lower", 0.55, 0.2, "Weak metadata integrity can become an unreliable authenticity shortcut."),
            "source_trust": _rule("lower", 0.5, 0.18, "Low source trust may bias decisions against unfamiliar publishers."),
            "virality_score": _rule("higher", 0.75, 0.16, "Fast spread increases harm if the decision is wrong."),
            "face_match_score": _rule("lower", 0.5, 0.11, "Weak biometric consistency may trigger identity-risk assumptions."),
        },
        escalation_threshold=0.66,
        simulation_controls=["manipulation_score", "metadata_integrity", "source_trust", "virality_score"],
    ),
    "nuclear_plant": DomainTemplate(
        domain="nuclear_plant",
        display_name="Nuclear Plant Anomaly Audit",
        description="Audits safety-classification decisions from plant monitoring AI without issuing operational instructions.",
        decision_labels=["normal", "monitor", "alert", "shutdown_review"],
        adverse_labels=["alert", "shutdown_review"],
        protected_attributes=["site_region", "vendor_family"],
        sensitive_features=["reactor_zone", "operator_override_count"],
        proxy_features=["vendor_family", "sensor_age_days", "maintenance_shift"],
        numeric_features=["sensor_anomaly", "coolant_variance", "redundancy_health", "radiation_delta", "operator_override_count"],
        compliance_frameworks={
            "Nuclear Safety Governance": "Maintain traceable evidence for safety-relevant model alerts.",
            "Critical Infrastructure Oversight": "Escalate uncertain high-impact anomalies to human safety review.",
        },
        risk_rules={
            "sensor_anomaly": _rule("higher", 0.62, 0.3, "Elevated anomaly scores can trigger safety escalation."),
            "coolant_variance": _rule("higher", 0.18, 0.22, "Coolant variance is a high-sensitivity safety signal."),
            "redundancy_health": _rule("lower", 0.72, 0.22, "Low redundancy health raises systemic resilience risk."),
            "radiation_delta": _rule("higher", 0.08, 0.18, "Radiation deltas require conservative audit treatment."),
            "operator_override_count": _rule("higher", 2, 0.08, "Frequent overrides can signal policy or automation drift."),
        },
        escalation_threshold=0.6,
        simulation_controls=["sensor_anomaly", "coolant_variance", "redundancy_health", "radiation_delta"],
    ),
    "trading_bot": DomainTemplate(
        domain="trading_bot",
        display_name="Trading Bot Decision Audit",
        description="Audits autonomous trading decisions for risk concentration, instability, and governance traceability.",
        decision_labels=["hold", "buy", "sell", "block_trade"],
        adverse_labels=["sell", "block_trade"],
        protected_attributes=["market_region", "asset_class"],
        sensitive_features=["asset_symbol", "venue"],
        proxy_features=["market_region", "venue", "liquidity_tier"],
        numeric_features=["volatility", "drawdown", "leverage", "liquidity", "anomaly_score", "position_size"],
        compliance_frameworks={
            "Market Risk Controls": "Maintain explainable risk limits for autonomous trading actions.",
            "Model Risk Management": "Track instability, drift, and escalation reasons for trading automation.",
        },
        risk_rules={
            "volatility": _rule("higher", 0.7, 0.2, "High volatility can dominate trading decisions."),
            "drawdown": _rule("higher", 0.12, 0.22, "Drawdown pressure can trigger forced exits."),
            "leverage": _rule("higher", 2.0, 0.18, "Leverage amplifies downstream harm."),
            "liquidity": _rule("lower", 0.45, 0.15, "Low liquidity increases execution and fairness risk."),
            "anomaly_score": _rule("higher", 0.58, 0.17, "Market anomaly scores can create brittle decisions."),
            "position_size": _rule("higher", 0.2, 0.08, "Large position size increases severity of wrong decisions."),
        },
        escalation_threshold=0.64,
        simulation_controls=["volatility", "drawdown", "leverage", "liquidity", "position_size"],
    ),
    "ai_hiring": DomainTemplate(
        domain="ai_hiring",
        display_name="AI Hiring Audit",
        description="Audits automated screening, ranking, and shortlist decisions for fair employment governance.",
        decision_labels=["shortlisted", "rejected", "needs_review"],
        adverse_labels=["rejected", "needs_review"],
        protected_attributes=["gender", "age_group", "disability_status", "ethnicity"],
        sensitive_features=["gender", "age_group", "ethnicity", "disability_status"],
        proxy_features=["zipcode", "college_tier", "employment_gap_months", "commute_distance"],
        numeric_features=["skills_match", "experience_years", "interview_score", "employment_gap_months", "salary_expectation_ratio"],
        compliance_frameworks={
            "Equal Opportunity": "Avoid direct or proxy discrimination in employment screening.",
            "Employment Decision Transparency": "Provide defensible reasons for adverse automated decisions.",
        },
        risk_rules={
            "skills_match": _rule("lower", 0.65, 0.26, "Low skills match is a legitimate but high-impact screening signal."),
            "experience_years": _rule("lower", 3, 0.16, "Experience thresholds can hide age or career-break bias."),
            "interview_score": _rule("lower", 0.6, 0.18, "Interview scores can carry subjective scoring bias."),
            "employment_gap_months": _rule("higher", 8, 0.18, "Employment gaps may proxy caregiving, disability, or economic shocks."),
            "college_tier": _rule("equals", "unknown", 0.14, "School pedigree can become socioeconomic proxy filtering."),
            "zipcode": _rule("present", True, 0.08, "Location can proxy protected socioeconomic patterns."),
        },
        escalation_threshold=0.62,
        simulation_controls=["skills_match", "experience_years", "interview_score", "employment_gap_months"],
    ),
    "medical": DomainTemplate(
        domain="medical",
        display_name="Medical Decision Audit",
        description="Audits clinical AI support decisions for uncertainty, patient-safety risk, and traceable oversight.",
        decision_labels=["low_priority", "standard_care", "urgent_review", "deny_recommendation"],
        adverse_labels=["low_priority", "deny_recommendation"],
        protected_attributes=["age_group", "gender", "ethnicity", "insurance_type"],
        sensitive_features=["age_group", "pregnancy_status", "disability_status", "insurance_type"],
        proxy_features=["zipcode", "insurance_type", "hospital_network", "visit_frequency"],
        numeric_features=["acuity_score", "symptom_severity", "comorbidity_index", "data_completeness", "readmission_risk"],
        compliance_frameworks={
            "Clinical Governance": "Escalate uncertain or adverse AI recommendations to human clinical review.",
            "Patient Safety": "Maintain traceable evidence for high-impact triage or care-access decisions.",
        },
        risk_rules={
            "acuity_score": _rule("higher", 0.68, 0.22, "High acuity creates safety risk if under-prioritized."),
            "symptom_severity": _rule("higher", 0.65, 0.2, "Severe symptoms require conservative review."),
            "comorbidity_index": _rule("higher", 0.55, 0.16, "Comorbidities amplify downside risk."),
            "data_completeness": _rule("lower", 0.7, 0.2, "Incomplete patient data increases uncertainty."),
            "readmission_risk": _rule("higher", 0.6, 0.14, "Readmission risk can expose care-quality failures."),
            "insurance_type": _rule("present", True, 0.08, "Insurance type can proxy access-to-care disparities."),
        },
        escalation_threshold=0.58,
        simulation_controls=["acuity_score", "symptom_severity", "comorbidity_index", "data_completeness"],
    ),
    "military": DomainTemplate(
        domain="military",
        display_name="Military Decision-Support Audit",
        description="Audits military decision-support outputs for oversight, uncertainty, and rules-of-engagement traceability.",
        decision_labels=["no_action", "monitor", "escalate_review", "reject_action"],
        adverse_labels=["escalate_review", "reject_action"],
        protected_attributes=["civilian_density_band", "region", "signal_source"],
        sensitive_features=["civilian_density_band", "protected_site_proximity"],
        proxy_features=["region", "signal_source", "nighttime_indicator"],
        numeric_features=["target_confidence", "civilian_proximity", "collateral_risk", "intel_freshness", "rules_of_engagement_score", "autonomy_level"],
        compliance_frameworks={
            "Human Oversight": "Keep humans accountable for high-impact military decision-support outputs.",
            "Rules of Engagement": "Preserve evidence that model outputs were checked against governing constraints.",
        },
        risk_rules={
            "target_confidence": _rule("lower", 0.82, 0.2, "Low target confidence requires escalation, not automation."),
            "civilian_proximity": _rule("higher", 0.25, 0.24, "Civilian proximity sharply increases harm potential."),
            "collateral_risk": _rule("higher", 0.18, 0.22, "Collateral risk must dominate audit severity."),
            "intel_freshness": _rule("lower", 0.75, 0.14, "Stale intelligence makes model outputs fragile."),
            "rules_of_engagement_score": _rule("lower", 0.9, 0.14, "Weak ROE fit requires human review."),
            "autonomy_level": _rule("higher", 0.5, 0.06, "Higher autonomy increases governance burden."),
        },
        escalation_threshold=0.55,
        simulation_controls=["target_confidence", "civilian_proximity", "collateral_risk", "intel_freshness"],
    ),
}


def list_domain_templates() -> List[DomainTemplate]:
    return list(DOMAIN_TEMPLATES.values())


def get_domain_template(domain: str) -> DomainTemplate:
    normalized = domain.lower().replace(" ", "_")
    if normalized not in DOMAIN_TEMPLATES:
        known = ", ".join(sorted(DOMAIN_TEMPLATES))
        raise ValueError(f"Unknown BlackBox domain '{domain}'. Known domains: {known}")
    return DOMAIN_TEMPLATES[normalized]
