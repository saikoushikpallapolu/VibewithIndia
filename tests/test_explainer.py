import unittest

from agent.decision_reconstruction import DecisionReconstructionEngine
from agent.domain_templates import get_domain_template
from agent.schemas import DecisionRecord


class DecisionReconstructionEngineTest(unittest.TestCase):
    def test_reconstructs_hiring_decision_drivers_and_proxy_assumptions(self):
        record = DecisionRecord.from_dict(
            {
                "decision_id": "HIRE-001",
                "domain": "ai_hiring",
                "subject": "Candidate A",
                "decision": "rejected",
                "confidence": 0.71,
                "features": {
                    "skills_match": 0.52,
                    "employment_gap_months": 14,
                    "college_tier": "unknown",
                    "zipcode": "560045",
                },
                "protected_attributes": {"gender": "female", "age_group": "35-44"},
            }
        )
        template = get_domain_template("ai_hiring")

        summary, impacts, signals = DecisionReconstructionEngine().reconstruct(record, template)

        self.assertIn("Candidate A", summary)
        self.assertGreaterEqual(len(impacts), 3)
        self.assertEqual(impacts[0].name, "skills_match")
        self.assertTrue(any(signal.kind == "latent_proxy_assumption" for signal in signals))
        self.assertTrue(any(signal.kind == "sensitive_attribute_exposure" for signal in signals))


if __name__ == "__main__":
    unittest.main()
