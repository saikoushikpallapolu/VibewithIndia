import tempfile
import unittest
from pathlib import Path

from agent.audit_trail import ForensicTraceLedger
from agent.engine import BlackBoxEngine
from agent.hindsight_memory import LocalHindsightMemory
from agent.historical_failure import HistoricalFailureIntelligence


def build_test_engine(tmpdir):
    root = Path(tmpdir)
    history = HistoricalFailureIntelligence(LocalHindsightMemory(root / "decision_ledger.json"))
    ledger = ForensicTraceLedger(root / "audit_sessions.jsonl")
    return BlackBoxEngine(history=history, ledger=ledger)


class BlackBoxEngineTest(unittest.TestCase):
    def test_audit_decision_returns_forensic_result(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            engine = build_test_engine(tmpdir)
            result = engine.audit_decision(
                {
                    "decision_id": "MED-101",
                    "domain": "medical",
                    "subject": "Patient A",
                    "decision": "low_priority",
                    "confidence": 0.55,
                    "features": {
                        "acuity_score": 0.82,
                        "symptom_severity": 0.79,
                        "comorbidity_index": 0.7,
                        "data_completeness": 0.42,
                        "insurance_type": "public",
                    },
                    "protected_attributes": {"age_group": "65+", "insurance_type": "public"},
                }
            )

            self.assertEqual(result.domain, "medical")
            self.assertGreater(result.risk_score, 0.45)
            self.assertIn(result.audit_depth, {"standard", "deep"})
            self.assertGreaterEqual(len(result.counterfactuals), 1)
            self.assertGreaterEqual(len(result.regulatory_findings), 1)
            self.assertTrue(result.trace_events)
            self.assertGreaterEqual(len(result.agent_findings), 8)
            self.assertTrue(all(finding.status == "completed" for finding in result.agent_findings))
            self.assertTrue(any(finding.agent_id == "decision_reconstruction_agent" for finding in result.agent_findings))
            self.assertTrue(any(finding.agent_id == "adaptive_cascade_routing_agent" for finding in result.agent_findings))
            self.assertTrue(any(event["stage"] == "audit_agent" for event in result.trace_events))

    def test_historical_failure_memory_recalls_similar_prior_audit(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            engine = build_test_engine(tmpdir)
            base = {
                "decision_id": "HIRE-777",
                "domain": "ai_hiring",
                "subject": "Candidate Memory",
                "decision": "rejected",
                "confidence": 0.69,
                "features": {
                    "skills_match": 0.51,
                    "employment_gap_months": 16,
                    "college_tier": "unknown",
                    "zipcode": "10001",
                },
                "protected_attributes": {"gender": "female", "age_group": "35-44"},
            }
            engine.audit_decision(base)

            followup = dict(base)
            followup["decision_id"] = "HIRE-778"
            followup["subject"] = "Candidate Followup"
            result = engine.audit_decision(followup)

            self.assertGreaterEqual(len(result.historical_patterns), 1)
            self.assertGreaterEqual(result.historical_patterns[0].similarity, 0.5)

    def test_simulation_sandbox_reports_risk_delta(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            engine = build_test_engine(tmpdir)
            decision = {
                "decision_id": "TRADE-900",
                "domain": "trading_bot",
                "subject": "Portfolio Simulation",
                "decision": "hold",
                "confidence": 0.72,
                "features": {
                    "volatility": 0.52,
                    "drawdown": 0.08,
                    "leverage": 1.4,
                    "liquidity": 0.68,
                    "position_size": 0.12,
                },
                "protected_attributes": {"market_region": "APAC", "asset_class": "equity"},
            }

            simulation = engine.simulate_decision(decision, {"volatility": 0.88, "drawdown": 0.2})

            self.assertIn("baseline", simulation)
            self.assertIn("simulated", simulation)
            self.assertGreater(simulation["risk_delta"], 0)


if __name__ == "__main__":
    unittest.main()
