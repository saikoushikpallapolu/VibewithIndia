"""Compatibility wrapper for the Decision Reconstruction Engine."""

from __future__ import annotations

from .decision_reconstruction import DecisionReconstructionEngine


def explain_decision(record, template):
    return DecisionReconstructionEngine().reconstruct(record, template)
