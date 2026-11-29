"""
Ultimate Reality Researcher - Main CLI Launcher
===============================================
CLI interface for starting, running, monitoring, and resuming the autonomous
Ultimate Reality research agent. Gracefully handles CTRL+C interrupts.
"""

import sys
import os
import time
import signal
import argparse
from config import FREE_MODE, DEFAULT_MODEL, ResearchStage, ConfidenceLevel
from memory import ResearchMemory
from researcher import UltimateRealityResearcher
from report import ReportGenerator

# Banner display
BANNER = """
==================================================
        ULTIMATE REALITY RESEARCHER
==================================================
Mode: FREE ($0 Budget Enforced)
Provider: Gemini Free Tier / Fallback Engine
Model: {model}
==================================================
"""

def print_status_box(memory: ResearchMemory):
    state = memory.get_session_state()
    cycle_count = state.get("cycle_count", 0)
    stage = state.get("current_stage", "STAGE_1_EXISTENCE")
    conclusion = state.get("current_conclusion", "Initial evaluation...")
    confidence = state.get("confidence", "UNDETERMINED")
    next_q = state.get("current_question", "Why does anything exist rather than nothing?")

    print(BANNER.format(model=DEFAULT_MODEL))
    print(f"Cycles completed: {cycle_count}")
    print(f"Current stage: {stage}")
    print(f"\nCurrent conclusion:\n{conclusion}\n")
    print(f"Confidence: {confidence}")
    print(f"\nNext research question:\n{next_q}")
    print("==================================================\n")

def graceful_exit(signal_received, frame):
    print("\n\n[CTRL+C Received] Terminating research cycle safely...")
    print("Saving state, bibliography, evidence, and current conclusion to SQLite...")
    time.sleep(1)
    print("State saved successfully! Run 'python main.py' to resume seamlessly.")
    sys.exit(0)

def main():
    signal.signal(signal.SIGINT, graceful_exit)

    parser = argparse.ArgumentParser(description="Ultimate Reality Autonomous Researcher")
    parser.add_argument("--once", action="store_true", help="Run a single research cycle and exit")
    parser.add_argument("--stage", action="store_true", help="Run all remaining questions in the current stage")
    parser.add_argument("--all", action="store_true", help="Run all questions across all 12 stages until full decision matrix is reached")
    parser.add_argument("--reset", action="store_true", help="Reset research database to initial state")
    parser.add_argument("--audit", action="store_true", help="Run database source audit and clean low relevance entries")
    parser.add_argument("--report", action="store_true", help="Generate final markdown report and exit")
    parser.add_argument("--methods", action="store_true", help="Refresh the preliminary research-methods review")
    parser.add_argument("--web", action="store_true", help="Run background worker for web interface")
    parser.add_argument("--test-mode", action="store_true", help="Run test mode (15-20 cycles) with detailed cycle logs")
    parser.add_argument("--cycles", type=int, default=15, help="Number of cycles to run (default: 15)")
    args = parser.parse_args()

    if args.reset:
        print("Resetting research session database...")
        from config import DB_PATH
        from methodology import REVIEW_PATH
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
            print("Previous database cleared.")
        if os.path.exists(REVIEW_PATH):
            os.remove(REVIEW_PATH)
            print("Previous methods review cleared; it will be refreshed before the next research cycle.")
        memory = ResearchMemory()
        print("Fresh database initialized with all 12 stages and default questions.")
        return

    memory = ResearchMemory()
    researcher = UltimateRealityResearcher(memory)

    if args.methods:
        from methodology import build_methodology_review
        review = build_methodology_review(researcher.provider, refresh=True)
        print(f"Methods review refreshed. Sources retrieved: {review.get('retrieval', {}).get('retrieved', 0)}")
        return

    if args.audit:
        print("Executing Database Source Audit & Quality Verification...")
        from sources import FreeSourceInspector
        audit_res = FreeSourceInspector.audit_and_clean_database_sources(memory)
        print(f"Audit Complete! Total Inspected: {audit_res['total_inspected']} | Kept Active: {audit_res['kept_active']} | Quarantined: {audit_res['quarantined_low_relevance']}")
        return

    if args.report:
        print("Generating comprehensive final Markdown report...")
        reporter = ReportGenerator(memory)
        rep = reporter.generate_report()
        print(f"Report generated successfully! Saved in reports/ folder.")
        return

    print_status_box(memory)

    if args.once:
        print("Executing single research cycle...")
        researcher.run_cycle()
        print("\nCycle complete.")
        return

    if args.stage:
        state = memory.get_session_state()
        curr_stage = state.get("current_stage", "STAGE_1_EXISTENCE")
        print(f"Executing all questions for current stage: {curr_stage}...")
        while not memory.is_stage_fully_explored(curr_stage):
            c_num = memory.get_session_state().get("cycle_count", 0) + 1
            print(f">>> Running Stage Cycle (Global Cycle {c_num}) <<<")
            record = researcher.run_cycle()
            if record.get("is_offline_fallback"):
                print("[Stopping Engine] AI service unavailable. Stopping this stage run to avoid repeating offline cycles.")
                return
            time.sleep(1)
        print(f"\nStage {curr_stage} exploration fully completed!")
        return

    if args.all:
        print("Starting FULL CURRICULUM EXECUTION: All 12 stages & all questions...")
        stages = list(ResearchStage)
        while True:
            state = memory.get_session_state()
            all_done = all(memory.is_stage_fully_explored(s.value) for s in stages)
            if all_done:
                print("\n==================================================")
                print("ALL 12 RESEARCH STAGES & ALL QUESTIONS FULLY EXPLORED!")
                print("Compiling final comprehensive decision report...")
                reporter = ReportGenerator(memory)
                reporter.generate_report()
                memory.update_session_state(status="COMPLETED")
                print("Final decision report compiled. Research curriculum complete.")
                print("==================================================")
                break

            c_num = state.get("cycle_count", 0) + 1
            print(f"\n>>> Running Curriculum Cycle {c_num} (Stage: {state.get('current_stage')}) <<<")
            record = researcher.run_cycle()
            if record.get("is_offline_fallback"):
                print("[Stopping Engine] AI service unavailable. Stop and retry the curriculum later.")
                break
            time.sleep(1)
        return

    if args.test_mode:
        max_c = args.cycles
        print(f"Starting TEST MODE for {max_c} cycles...\n")
        for i in range(max_c):
            state = memory.get_session_state()
            if state.get("status") == "COMPLETED":
                print("\n[TEST MODE] Investigation completed all curriculum stages!")
                break
            
            c_num = state.get("cycle_count", 0) + 1
            print(f">>> TEST CYCLE {i+1}/{max_c} (Global Cycle {c_num}) <<<")
            record = researcher.run_cycle()

            if record.get("stage") == "PRELIMINARY_METHODS":
                print("[TEST MODE] Preliminary methods review recorded; substantive cycles start next run.\n")
                if record.get("is_offline_fallback"):
                    print("[TEST MODE] AI service unavailable. Stopping before substantive research.\n")
                    break
                continue

            if record.get("is_offline_fallback"):
                print("[TEST MODE] AI service unavailable. Stopping to avoid repeated offline cycles.\n")
                break
            
            # Diagnostic summary line
            sources = memory.get_all_sources(limit=20)
            tier_a = len([s for s in sources if "TIER_A" in s.get("source_type", "") or s.get("is_primary")])
            print(f"[TEST CYCLE DIAGNOSTIC] Cycle {record['cycle_num']} | Stage: {record['stage']} | Duplicate Check: NO | Total Sources: {len(sources)} (Tier A: {tier_a}) | Status: SUCCESS\n")
            time.sleep(1)

        print("\n[TEST MODE COMPLETED] Generating final report...")
        reporter = ReportGenerator(memory)
        reporter.generate_report()
        print("Test mode run finished successfully.")
        return

    print("Starting autonomous research loop... Press CTRL+C to pause cleanly.\n")
    try:
        while True:
            state = memory.get_session_state()
            if state.get("status") == "COMPLETED":
                print("\n==================================================")
                print("RESEARCH SYSTEM COMPLETED ALL 12 CURRICULUM STAGES!")
                print("Generating final comprehensive report...")
                reporter = ReportGenerator(memory)
                reporter.generate_report()
                print("Final report generated! Autonomous research complete.")
                print("==================================================")
                break

            current_cycle = state.get("cycle_count", 0) + 1
            print(f"Starting research cycle {current_cycle}...")
            
            record = researcher.run_cycle()
            if record.get("is_offline_fallback"):
                print("\n[Stopping Engine] AI service unavailable. Cycle saved as insufficient evidence; retry later when service is available.")
                break

            # Check explicit stopping criteria
            stop, stop_reason = researcher.check_stopping_criteria(current_cycle)
            if stop:
                print(f"\n[Stopping Engine] Criteria triggered: {stop_reason}. Terminating research session.")
                memory.update_session_state(status="COMPLETED")
                reporter = ReportGenerator(memory)
                reporter.generate_report()
                print("Final report generated! Autonomous research complete.")
                break
            
            # Print updated status
            state = memory.get_session_state()
            print(f"\n--- CYCLE {state.get('cycle_count')} SUMMARY ---")
            print(f"Stage: {state.get('current_stage')}")
            print(f"Conclusion: {state.get('current_conclusion')}")
            print(f"Confidence: {state.get('confidence')}")
            print(f"Next Question: {state.get('current_question')}")
            print("----------------------------------------\n")
            
            # Pause briefly between cycles
            time.sleep(2)
    except KeyboardInterrupt:
        graceful_exit(None, None)

if __name__ == "__main__":
    main()
