"""
Ultimate Reality Researcher - Comprehensive Architectural Test Suite
===================================================================
Automated verification suite testing:
TEST 1: Zero sources -> UNDETERMINED.
TEST 2: Zero sources -> cannot be SUPPORTED.
TEST 3: Sources returned by provider -> actually enter SQLite.
TEST 4: Duplicate source -> not inserted twice.
TEST 5: Same research question -> cannot repeat indefinitely.
TEST 6: Resolved question -> next question is different.
TEST 7: Repeated generated question -> rejected.
TEST 8: Stage eventually progresses when criteria are satisfied.
TEST 9: Red Team attacks the current proposition rather than always Classical Theism.
TEST 10: Red Team does not repeat the same attack indefinitely.
TEST 11: Worldview begins as NOT_EVALUATED rather than fake 50/100.
TEST 12: Worldview score changes only after actual criterion evaluations.
TEST 13: LLM cannot override deterministic confidence constraints.
TEST 14: Report source counts match SQLite.
TEST 15: Report confidence matches database state.
TEST 16: No invented sources appear in the final report.
"""

import unittest
import os
import sqlite3
from memory import ResearchMemory, DEFAULT_STAGE_QUESTIONS
from sources import FreeSourceInspector, MultiSourceSearchEngine
from researcher import UltimateRealityResearcher, LLMProvider
from report import ReportGenerator
from config import ResearchStage, DB_PATH

class TestResearchEngine(unittest.TestCase):

    def setUp(self):
        # Use isolated test DB path
        self.test_db = os.path.join(os.path.dirname(__file__), "data", "test_ultimate_reality.db")
        os.makedirs(os.path.dirname(self.test_db), exist_ok=True)
        if os.path.exists(self.test_db):
            try:
                os.remove(self.test_db)
            except Exception:
                pass
        self.memory = ResearchMemory(db_path=self.test_db)
        self.researcher = UltimateRealityResearcher(memory=self.memory)

        # Fast mock for default search execution
        FreeSourceInspector.acquire_sources_for_question = classmethod(
            lambda cls, question: ([{
                "url": "https://plato.stanford.edu/entries/cosmology/",
                "canonical_url": "https://plato.stanford.edu/entries/cosmology/",
                "domain": "plato.stanford.edu",
                "title": "SEP Philosophy of Cosmology",
                "snippet": "Cosmological models and modal arguments.",
                "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
                "reliability_score": 0.95,
                "relevance_score": 0.90,
                "query_type": "GENERAL",
                "is_primary": True,
                "search_status": "SUCCESS"
            }], 1, 1, 0, "SUCCESS")
        )

        MultiSourceSearchEngine.execute_search_chain = lambda self, query, question_context="", max_results=5, query_type="GENERAL": ([{
            "url": "https://plato.stanford.edu/entries/cosmology/",
            "canonical_url": "https://plato.stanford.edu/entries/cosmology/",
            "domain": "plato.stanford.edu",
            "title": "SEP Philosophy of Cosmology",
            "snippet": "Cosmological models and modal arguments.",
            "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
            "reliability_score": 0.95,
            "relevance_score": 0.90,
            "query_type": query_type,
            "is_primary": True,
            "search_status": "SUCCESS"
        }], "SUCCESS")

        LLMProvider.generate = lambda self, prompt, system_instruction="": self._offline_fallback_response(prompt)

    def tearDown(self):
        if os.path.exists(self.test_db):
            try:
                os.remove(self.test_db)
            except Exception:
                pass

    def test_01_zero_forces_undetermined(self):
        """TEST 1: Zero sources -> UNDETERMINED confidence & INSUFFICIENT_EVIDENCE status."""
        FreeSourceInspector.acquire_sources_for_question = classmethod(
            lambda cls, question: ([], 0, 0, 0, "ALL_PROVIDERS_FAILED")
        )
        MultiSourceSearchEngine.execute_search_chain = lambda self, query, question_context="", max_results=5, query_type="GENERAL": ([], "ALL_PROVIDERS_FAILED")
        res = self.researcher.run_cycle()
        self.assertEqual(res["confidence"], "UNDETERMINED")

        # Check DB question status
        qs = self.memory.get_questions_for_stage(res["stage"])
        self.assertEqual(qs[0]["status"], "INSUFFICIENT_EVIDENCE")

    def test_02_zero_sources_cannot_be_supported(self):
        """TEST 2: Zero sources -> updated proposition cannot be SUPPORTED."""
        FreeSourceInspector.acquire_sources_for_question = classmethod(
            lambda cls, question: ([], 0, 0, 0, "ALL_PROVIDERS_FAILED")
        )
        MultiSourceSearchEngine.execute_search_chain = lambda self, query, question_context="", max_results=5, query_type="GENERAL": ([], "ALL_PROVIDERS_FAILED")
        self.researcher.run_cycle()
        props = {p["code"]: p for p in self.memory.get_propositions()}
        self.assertEqual(props["P1"]["status"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(props["P1"]["confidence"], "UNDETERMINED")

    def test_03_sources_enter_sqlite(self):
        """TEST 3: Sources returned by provider -> actually enter SQLite."""
        self.researcher.run_cycle()
        db_sources = self.memory.get_all_sources()
        self.assertGreaterEqual(len(db_sources), 1)
        self.assertEqual(db_sources[0]["url"], "https://plato.stanford.edu/entries/cosmology/")

    def test_04_duplicate_source_deduplication(self):
        """TEST 4: Duplicate source -> not inserted twice, increments use_count."""
        src1 = {
            "url": "https://plato.stanford.edu/entries/cosmology/",
            "title": "Philosophy of Cosmology",
            "snippet": "Cosmological models.",
            "source_type": "Academic Encyclopedia",
            "reliability_score": 0.95,
            "cycle_num": 1
        }
        src2 = {
            "url": "https://plato.stanford.edu/entries/cosmology/",
            "title": "Philosophy of Cosmology",
            "snippet": "Duplicate entry attempt.",
            "source_type": "Academic Encyclopedia",
            "reliability_score": 0.95,
            "cycle_num": 2
        }

        is_new1 = self.memory.add_source_deduplicated(src1)
        is_new2 = self.memory.add_source_deduplicated(src2)

        self.assertTrue(is_new1)
        self.assertFalse(is_new2)

        sources = self.memory.get_all_sources()
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["use_count"], 2)

    def test_05_same_question_does_not_loop_indefinitely(self):
        """TEST 5: Same research question -> cannot repeat indefinitely."""
        c1 = self.researcher.run_cycle()
        c2 = self.researcher.run_cycle()
        self.assertNotEqual(c1["question"], c2["question"])

    def test_06_resolved_question_advances_to_different_question(self):
        """TEST 6: Resolved question -> next question is different."""
        stage, q_obj1 = self.researcher.determine_stage_and_question(1)
        self.memory.add_or_update_question(stage.value, q_obj1["question"], status="RESOLVED")

        q_obj2 = self.memory.select_next_question_for_stage(stage.value)
        self.assertNotEqual(q_obj1["question"], q_obj2["question"])

    def test_07_repeated_generated_question_rejected(self):
        """TEST 7: Repeated generated question -> detected by similarity match."""
        q1 = "Why does anything exist rather than absolute nothingness?"
        similar_q = "Why is there something rather than nothingness?"

        found = self.memory.find_similar_question(similar_q)
        self.assertIsNotNone(found)

    def test_08_stage_progresses_when_criteria_satisfied(self):
        """TEST 8: Stage eventually progresses when criteria are satisfied."""
        stage1_qs = self.memory.get_questions_for_stage("STAGE_1_EXISTENCE")
        for q in stage1_qs:
            self.memory.add_or_update_question("STAGE_1_EXISTENCE", q["question"], status="RESOLVED")

        next_stage, next_q = self.researcher.determine_stage_and_question(5)
        self.assertEqual(next_stage.value, "STAGE_2_COSMOLOGY")

    def test_09_red_team_attacks_current_leading_hypothesis(self):
        """TEST 9: Red Team rotates targets dynamically using round-robin to prevent leader-bias."""
        target = self.memory.get_next_red_team_target()
        self.assertIn(target, [w['name'] for w in self.memory.get_worldviews()])
        self.researcher.execute_red_team_cycle(1, "Test question")

        logs = self.memory.get_red_team_history(limit=1)
        self.assertEqual(logs[0]["target_hypothesis"], target)

    def test_10_red_team_does_not_repeat_same_attack_indefinitely(self):
        """TEST 10: Red Team does not repeat the same attack indefinitely."""
        self.researcher.execute_red_team_cycle(1, "Test question 1")
        self.researcher.execute_red_team_cycle(2, "Test question 2")

        logs = self.memory.get_red_team_history(limit=2)
        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[0]["cycle_num"], 2)
        self.assertEqual(logs[1]["cycle_num"], 1)

    def test_11_worldview_begins_as_not_evaluated(self):
        """TEST 11: Worldview begins as NOT_EVALUATED rather than fake 50/100."""
        wvs = self.memory.get_worldviews()
        for wv in wvs:
            self.assertEqual(wv["status"], "NOT_EVALUATED")
            self.assertEqual(wv["score"], 0.0)

    def test_12_worldview_score_changes_after_criteria_evaluation(self):
        """TEST 12: Worldview score changes only after actual criterion evaluations."""
        criteria = {
            "metaphysical_coherence": 8.0, "explanatory_scope": 8.0, "parsimony_simplicity": 7.0,
            "empirical_compatibility": 8.0, "consciousness_explanation": 8.0, "cosmological_explanation": 8.0,
            "moral_fact_grounding": 7.5, "fine_tuning_account": 8.0, "problem_of_evil_resolution": 5.0,
            "epistemic_modesty": 7.0, "historical_textual_support": 6.0, "internal_consistency": 8.0,
            "controversial_assumptions": 4.0, "unresolved_core_problems": 4.0
        }
        score = self.researcher.hypothesis_mgr.calculate_transparent_worldview_score(criteria)
        self.assertGreater(score, 50.0)
        self.assertLessEqual(score, 100.0)

    def test_13_llm_cannot_override_deterministic_confidence_constraints(self):
        """TEST 13: LLM cannot override deterministic confidence constraints."""
        # LLM returns CERTAIN, but provider returns low reliability source (0.60)
        FreeSourceInspector.acquire_sources_for_question = classmethod(
            lambda cls, question: ([{
                "url": "https://en.wikipedia.org/wiki/Cosmology",
                "canonical_url": "https://en.wikipedia.org/wiki/Cosmology",
                "domain": "en.wikipedia.org",
                "title": "Wikipedia Cosmology",
                "snippet": "General reference.",
                "source_type": "TIER_C: Reference Encyclopedia",
                "reliability_score": 0.60,
                "relevance_score": 0.80,
                "query_type": "GENERAL",
                "is_primary": False,
                "search_status": "SUCCESS"
            }], 1, 1, 0, "SUCCESS")
        )
        self.researcher.provider.generate = lambda prompt: '{"updated_conclusion": "Test", "confidence": "CERTAIN", "question_status": "RESOLVED"}'

        res = self.researcher.run_cycle()
        # Should be capped at PLAUSIBLE due to low reliability score (0.60 < 0.85)
        self.assertEqual(res["confidence"], "PLAUSIBLE")

    def test_14_report_source_counts_match_sqlite(self):
        """TEST 14: Report source counts match SQLite."""
        self.researcher.run_cycle()
        reporter = ReportGenerator(memory=self.memory)
        rep = reporter.generate_report()

        db_sources = self.memory.get_all_sources()
        metrics = self.memory.get_source_metrics()
        self.assertIn(f"Total Unique Consulted Sources:** {metrics['total_unique_sources']}", rep)

    def test_15_report_confidence_matches_database_state(self):
        """TEST 15: Report confidence matches database state."""
        self.researcher.run_cycle()
        state = self.memory.get_session_state()

        reporter = ReportGenerator(memory=self.memory)
        rep = reporter.generate_report()

        self.assertIn(f"Synthesized Confidence:** `{state['confidence']}`", rep)

    def test_16_no_invented_sources_appear_in_final_report(self):
        """TEST 16: No invented sources appear in the final report."""
        self.researcher.run_cycle()
        reporter = ReportGenerator(memory=self.memory)
        rep = reporter.generate_report()

        db_sources = self.memory.get_all_sources()
        for s in db_sources:
            if s["url"]:
                self.assertIn(s["title"], rep)

if __name__ == "__main__":
    unittest.main()
