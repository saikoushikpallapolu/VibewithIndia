import unittest

from agent.cascadeflow_router import AdaptiveCascadeRouting
from agent.domain_templates import get_domain_template
from agent.schemas import DecisionRecord


class AdaptiveCascadeRoutingTest(unittest.TestCase):
    def test_escalates_high_risk_audit(self):
        record = DecisionRecord.from_dict(
            {
                "decision_id": "MED-009",
                "domain": "medical",
                "subject": "Patient X",
                "decision": "low_priority",
                "confidence": 0.54,
                "features": {
                    "acuity_score": 0.82,
                    "symptom_severity": 0.77,
                    "data_completeness": 0.48,
                },
            }
        )
        template = get_domain_template("medical")

        trace = AdaptiveCascadeRouting().route(
            record,
            template,
            preliminary_risk=0.82,
            uncertainty_score=0.7,
            signal_count=5,
            budget_remaining=1.0,
        )

        self.assertEqual(trace.route, "escalated_forensic_review")
        self.assertEqual(trace.audit_depth, "deep")
        self.assertIn("switch_model", trace.policy_actions)

    def test_uses_rapid_screen_for_low_risk_audit(self):
        record = DecisionRecord.from_dict(
            {
                "decision_id": "TRADE-001",
                "domain": "trading_bot",
                "subject": "Portfolio A",
                "decision": "hold",
                "confidence": 0.91,
                "features": {"volatility": 0.2, "drawdown": 0.02, "liquidity": 0.9},
            }
        )
        template = get_domain_template("trading_bot")

        trace = AdaptiveCascadeRouting().route(
            record,
            template,
            preliminary_risk=0.16,
            uncertainty_score=0.12,
            signal_count=0,
            budget_remaining=1.0,
        )

        self.assertEqual(trace.route, "rapid_screen")
        self.assertEqual(trace.audit_depth, "shallow")


if __name__ == "__main__":
    unittest.main()
