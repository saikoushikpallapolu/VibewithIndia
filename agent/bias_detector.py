"""Compatibility wrapper for Systemic Bias Intelligence."""

from __future__ import annotations

from .systemic_bias import SystemicBiasIntelligence


def detect_bias(record, template):
    return SystemicBiasIntelligence().analyze_decision(record, template)


def detect_batch_bias(records, template):
    return SystemicBiasIntelligence().analyze_batch(records, template)
