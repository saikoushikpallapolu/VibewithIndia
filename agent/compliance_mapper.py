"""Compatibility wrapper for the Regulatory Risk Mapper."""

from __future__ import annotations

from .regulatory_risk import RegulatoryRiskMapper


def map_compliance(template, signals, risk_score):
    return RegulatoryRiskMapper().map(template, signals, risk_score)
