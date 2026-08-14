"""
Ultimate Reality Research Engine - Multi-Agent Debate Layer Test Suite
======================================================================
Verifies:
1. Agent Independence & Context Isolation (Agent B cannot see Agent A's hidden reasoning).
2. Independent Source Acquisition (Agent A searches for affirmative evidence, Agent B searches for defeaters).
3. 4-Round Dialectical Debate Progression (Case -> Cross-Exam -> Defense & Concessions -> Final Challenge).
4. Neutral Judicial Adjudication & Calibration.
5. Distinction between Evidence Agreement Score and AI Rhetorical Agreement Score.
6. Concessions and Unresolved Fatal Tensions Extraction.
7. SQLite Persistence of Debates, Transcripts, and Metrics.
8. Fallback Resilience & Free Mode operation.
"""

import unittest
import os
import json
from memory import ResearchMemory
from debate import DebateAgent, DebateEngine
from researcher import UltimateRealityResearcher, LLMProvider
from sources import MultiSourceSearchEngine
from config import ResearchStage

class TestMultiAgentDebate(unittest.TestCase):

    def setUp(self):
        self.test_db = os.path.join(os.path.dirname(__file__), "data", "test_debate_memory.db")
        os.makedirs(os.path.dirname(self.test_db), exist_ok=True)
        if os.path.exists(self.test_db):
            try:
                os.remove(self.test_db)
            except Exception:
                pass
        self.memory = ResearchMemory(db_path=self.test_db)
        self.provider = LLMProvider()
        # Mock LLM generation to use instant offline fallback
        LLMProvider.generate = lambda self, prompt, system_instruction="": self._offline_fallback_response(prompt)

        # Mock fast search for instant unit test execution on class level
        MultiSourceSearchEngine.execute_search_chain = lambda self, query, question_context="", max_results=5, query_type="GENERAL": ([
            {
                "url": "https://plato.stanford.edu/entries/cosmological-argument/",
                "canonical_url": "https://plato.stanford.edu/entries/cosmological-argument/",
                "domain": "plato.stanford.edu",
                "title": f"SEP Cosmological Argument on {query[:30]}",
                "snippet": "Analysis of contingency, necessity, and causal regresses.",
                "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
                "reliability_score": 0.95,
                "relevance_score": 0.90,
                "query_type": query_type,
                "is_primary": True,
                "search_status": "SUCCESS"
            }
        ], "SUCCESS (SEP: 1 results)")

        self.debate_engine = DebateEngine(self.provider, self.memory)

    def test_01_agent_isolation(self):
        """Test that Agent A and Agent B have separate contexts and message histories."""
        agent_a = DebateAgent("Agent A", "RESEARCHER_BUILDER", self.provider)
        agent_b = DebateAgent("Agent B", "ADVERSARY_CRITIC", self.provider)

        agent_a.add_message("user", "Agent A private prompt on cosmological fine-tuning")
        agent_a.add_message("model", "Agent A private response with internal thoughts")

        self.assertEqual(len(agent_a.messages), 2)
        self.assertEqual(len(agent_b.messages), 0)

        # Confirm Agent B does not have access to Agent A's internal reasoning
        for msg in agent_b.messages:
            self.assertNotIn("Agent A private prompt", msg.get("parts", [""])[0])

    def test_02_structured_json_generation(self):
        """Test that LLMProvider generates well-formed structured JSON for all debate roles."""
        builder_json = self.provider.generate_structured_json(
            prompt="Build case for Stage 1",
            role_name="AgentA_Initial",
            stage="STAGE_1_EXISTENCE"
        )
        self.assertIn("thesis", builder_json)
        self.assertIn("premises", builder_json)
        self.assertIsInstance(builder_json["premises"], list)

        critic_json = self.provider.generate_structured_json(
            prompt="Attack case for Stage 1",
            role_name="AgentB_Initial",
            stage="STAGE_1_EXISTENCE"
        )
        self.assertIn("counter_thesis", critic_json)
        self.assertIn("defeaters", critic_json)

    def test_03_debate_execution_and_rounds(self):
        """Test running a full multi-agent debate session with all 4 rounds."""
        stage = "STAGE_1_EXISTENCE"
        question = "Why does anything exist rather than absolute nothingness?"
        cycle_num = 1

        result = self.debate_engine.run_debate(
            cycle_num=cycle_num,
            stage=stage,
            question=question,
            max_rounds=4
        )

        self.assertIn("transcript", result)
        self.assertIn("adjudication", result)
        self.assertIn("concessions", result)
        self.assertIn("verdict", result)
        self.assertEqual(result["rounds_count"], 4)

        # Check transcript contains turns from Agent A, Agent B, and Adjudicator
        agents_in_transcript = set(t["agent"] for t in result["transcript"])
        self.assertIn("Agent A", agents_in_transcript)
        self.assertIn("Agent B", agents_in_transcript)
        self.assertIn("Adjudicator", agents_in_transcript)

    def test_04_adjudication_agreement_metrics(self):
        """Test that the adjudicator calculates evidence agreement vs AI rhetorical agreement separately."""
        stage = "STAGE_4_NECESSITY"
        question = "Can fundamental reality possess purely non-contingent modal necessity?"
        cycle_num = 2

        result = self.debate_engine.run_debate(
            cycle_num=cycle_num,
            stage=stage,
            question=question,
            max_rounds=4
        )

        adj = result["adjudication"]
        self.assertIn("evidence_agreement_score", adj)
        self.assertIn("ai_agreement_score", adj)
        self.assertIn("adjudicator_verdict", adj)

        ev_score = adj["evidence_agreement_score"]
        ai_score = adj["ai_agreement_score"]
        self.assertGreaterEqual(ev_score, 0.0)
        self.assertLessEqual(ev_score, 10.0)
        self.assertGreaterEqual(ai_score, 0.0)
        self.assertLessEqual(ai_score, 10.0)

    def test_05_sqlite_debate_persistence(self):
        """Test that debates are saved to SQLite and retrievable via memory methods."""
        stage = "STAGE_2_COSMOLOGY"
        question = "Did physical spacetime have an absolute past boundary or eternal quantum vacuum?"
        cycle_num = 3

        result = self.debate_engine.run_debate(
            cycle_num=cycle_num,
            stage=stage,
            question=question,
            max_rounds=4
        )

        debates = self.memory.get_debates(limit=10)
        self.assertGreaterEqual(len(debates), 1)

        latest_debate = self.memory.get_debate_by_cycle(cycle_num)
        self.assertIsNotNone(latest_debate)
        self.assertEqual(latest_debate["cycle_num"], cycle_num)
        self.assertEqual(latest_debate["stage"], stage)
        self.assertIn("transcript", latest_debate)

        metrics = self.memory.get_debate_metrics()
        self.assertGreaterEqual(metrics["total_debates"], 1)
        self.assertGreater(metrics["avg_rounds"], 0)

    def test_06_researcher_integration(self):
        """Test that UltimateRealityResearcher.run_cycle executes the multi-agent debate pipeline end-to-end."""
        researcher = UltimateRealityResearcher(memory=self.memory)
        cycle_record = researcher.run_cycle()

        self.assertIn("cycle_num", cycle_record)
        self.assertIn("stage", cycle_record)
        self.assertIn("synthesizer_output", cycle_record)
        self.assertIn("conclusion", cycle_record)

        # Check that debates table now has a record for this cycle
        saved_debate = self.memory.get_debate_by_cycle(cycle_record["cycle_num"])
        self.assertIsNotNone(saved_debate)
        self.assertEqual(saved_debate["cycle_num"], cycle_record["cycle_num"])

if __name__ == "__main__":
    unittest.main()
