import tempfile
import unittest
from pathlib import Path

from agent.audit_agents import AuditAgentCouncil
from agent.audit_trail import ForensicTraceLedger
from agent.engine import BlackBoxEngine
from agent.hindsight_memory import LocalHindsightMemory
from agent.historical_failure import HistoricalFailureIntelligence


class AuditAgentCouncilTest(unittest.TestCase):
    def test_engine_exposes_multi_agent_council(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoricalFailureIntelligence(LocalHindsightMemory(Path(tmpdir) / "memory.json"))
            engine = BlackBoxEngine(
                history=history,
                ledger=ForensicTraceLedger(Path(tmpdir) / "trace.jsonl"),
            )

            self.assertIsInstance(engine.agent_council, AuditAgentCouncil)
            agent_ids = [agent.agent_id for agent in engine.agent_council.agents]

            self.assertIn("decision_reconstruction_agent", agent_ids)
            self.assertIn("systemic_bias_agent", agent_ids)
            self.assertIn("historical_failure_agent", agent_ids)
            self.assertIn("predictive_risk_agent", agent_ids)
            self.assertGreaterEqual(len(agent_ids), 8)


if __name__ == "__main__":
    unittest.main()
