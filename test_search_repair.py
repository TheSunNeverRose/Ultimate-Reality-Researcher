"""
Ultimate Reality Researcher - Comprehensive Search & Research Integrity Test Suite
==================================================================================
Tests:
1. Multi-provider search retrieval (OpenAlex, Crossref, ArXiv, SEP, DDG, Wikipedia).
2. Provider failure simulation & automatic fallback chain execution.
3. Zero-source research cycle integrity (INSUFFICIENT_EVIDENCE status & UNDETERMINED confidence).
4. Multi-source academic cycle execution with real academic paper retrieval.
5. Stage and question synchronization.
6. Comprehensive report generation with search metrics.
"""

import os
import sys
import unittest
from sources import FreeSourceInspector, SearchProviderManager, ProviderStatus, BaseSearchProvider
from memory import ResearchMemory
from researcher import UltimateRealityResearcher
from report import ReportGenerator


class TestUltimateRealitySearchEngine(unittest.TestCase):

    def setUp(self):
        self.memory = ResearchMemory()
        self.researcher = UltimateRealityResearcher(self.memory)

    def test_01_multi_provider_retrieval(self):
        print("\n--- TEST 1: Multi-Provider Academic Source Acquisition ---")
        question = "Why does anything exist rather than absolute nothingness?"
        sources, ret_c, acc_c, rej_c, status = FreeSourceInspector.acquire_sources_for_question(question)
        print(f"Status: {status}")
        print(f"Sources retrieved: {len(sources)}")
        self.assertGreater(len(sources), 0, "Should retrieve at least 1 valid source.")

        tier_s_a = [s for s in sources if "TIER_S" in s["source_type"] or "TIER_A" in s["source_type"]]
        print(f"Tier S/A Primary Academic Sources: {len(tier_s_a)}")
        self.assertGreater(len(tier_s_a), 0, "Should retrieve Tier S/A primary academic sources.")

    def test_02_provider_failure_and_fallback(self):
        print("\n--- TEST 2: Provider Failure Simulation & Automatic Fallback ---")
        mgr = SearchProviderManager()

        # Mark DuckDuckGo and OpenAlex as COOLDOWN (simulating timeouts/failures)
        for p in mgr.providers:
            if p.name in ["DuckDuckGo", "OpenAlex"]:
                p.status = ProviderStatus.COOLDOWN
                p.cooldown_until = 9999999999.0

        sources, status = mgr.execute_search_chain("Borde Guth Vilenkin singularity theorem")
        print(f"Fallback Execution Status: {status}")
        print(f"Sources retrieved via fallback: {len(sources)}")
        for s in sources[:3]:
            print(f" - {s['title']} ({s['domain']}) | Tier: {s['source_type']}")

        self.assertGreater(len(sources), 0, "Fallback provider should retrieve valid sources when primary providers fail.")

    def test_03_zero_source_research_integrity(self):
        print("\n--- TEST 3: Zero-Source Cycle Research Integrity Enforcement ---")
        # Temporarily mock FreeSourceInspector to return 0 sources
        orig_func = FreeSourceInspector.acquire_sources_for_question
        FreeSourceInspector.acquire_sources_for_question = lambda q: ([], 0, 0, 0, "ALL_PROVIDERS_FAILED")

        try:
            record = self.researcher.run_cycle()
            print(f"Zero-source Cycle Status: {record.get('conclusion')[:100]}")
            print(f"Zero-source Cycle Confidence: {record.get('confidence')}")

            self.assertEqual(record.get("confidence"), "UNDETERMINED", "Zero-source cycle MUST enforce UNDETERMINED confidence.")
            self.assertIn("Insufficient", record.get("conclusion"), "Zero-source cycle conclusion must state insufficient evidence.")
        finally:
            FreeSourceInspector.acquire_sources_for_question = orig_func

    def test_04_full_research_cycle_execution(self):
        print("\n--- TEST 4: Full Research Cycle Execution ---")
        record = self.researcher.run_cycle()
        print(f"Cycle {record['cycle_num']} Stage: {record['stage']}")
        print(f"Question: {record['question']}")
        print(f"Confidence: {record['confidence']}")
        print(f"Conclusion: {record['conclusion'][:120]}...")

        self.assertIsNotNone(record["cycle_num"])
        self.assertIn(record["confidence"], ["SUPPORTED", "PLAUSIBLE", "CONTESTED", "UNDETERMINED"])

    def test_05_report_generation(self):
        print("\n--- TEST 5: Comprehensive Report Generation ---")
        reporter = ReportGenerator(self.memory)
        report_md = reporter.generate_report()
        self.assertIn("Ultimate Reality Research Report", report_md)
        self.assertIn("Multi-Provider Search Infrastructure Metrics", report_md)
        print("Report successfully generated and validated.")


if __name__ == "__main__":
    unittest.main()
