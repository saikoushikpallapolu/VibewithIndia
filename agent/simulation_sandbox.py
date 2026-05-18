"""Decision Simulation Sandbox."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict

from .schemas import DecisionRecord


def apply_simulation_changes(record: DecisionRecord, changes: Dict[str, Any]) -> DecisionRecord:
    mutated = deepcopy(record)
    for key, value in changes.items():
        if key in mutated.protected_attributes:
            mutated.protected_attributes[key] = value
        else:
            mutated.features[key] = value
    mutated.decision_id = f"{record.decision_id}::simulation"
    return mutated
