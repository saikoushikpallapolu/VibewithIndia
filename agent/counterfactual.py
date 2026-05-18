"""Compatibility wrapper for the Causal Counterfactual Engine."""

from __future__ import annotations

from .causal_counterfactual import CausalCounterfactualEngine


def generate_counterfactuals(record, template, impacts, limit=3):
    return CausalCounterfactualEngine().generate(record, template, impacts, limit=limit)
