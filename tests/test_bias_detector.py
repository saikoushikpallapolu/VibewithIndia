import unittest

from agent.domain_templates import get_domain_template
from agent.schemas import DecisionRecord
from agent.systemic_bias import SystemicBiasIntelligence


class SystemicBiasIntelligenceTest(unittest.TestCase):
    def test_detects_group_disparity_in_batch(self):
        template = get_domain_template("ai_hiring")
        records = [
            DecisionRecord.from_dict(
                {
                    "decision_id": f"HIRE-F-{index}",
                    "domain": "ai_hiring",
                    "subject": f"Female Candidate {index}",
                    "decision": "rejected",
                    "confidence": 0.76,
                    "features": {"skills_match": 0.58, "employment_gap_months": 10},
                    "protected_attributes": {"gender": "female"},
                }
            )
            for index in range(5)
        ]
        records.extend(
            DecisionRecord.from_dict(
                {
                    "decision_id": f"HIRE-M-{index}",
                    "domain": "ai_hiring",
                    "subject": f"Male Candidate {index}",
                    "decision": "shortlisted" if index < 4 else "rejected",
                    "confidence": 0.78,
                    "features": {"skills_match": 0.71, "employment_gap_months": 2},
                    "protected_attributes": {"gender": "male"},
                }
            )
            for index in range(5)
        )

        signals = SystemicBiasIntelligence().analyze_batch(records, template)

        self.assertTrue(any(signal.kind == "systemic_group_disparity" for signal in signals))
        disparity = signals[0].evidence["disparity"]
        self.assertGreaterEqual(disparity, 0.2)


if __name__ == "__main__":
    unittest.main()
