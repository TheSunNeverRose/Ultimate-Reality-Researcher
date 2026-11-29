"""Auditable report generation from recorded project data only."""

import json
import os
import time
from typing import Any, Dict, Optional

from config import REPORTS_DIR, ensure_directories
from memory import ResearchMemory
from methodology import REVIEW_PATH


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


class ReportGenerator:
    def __init__(self, memory: Optional[ResearchMemory] = None):
        ensure_directories()
        self.memory = memory or ResearchMemory()

    def generate_report(self) -> str:
        state = self.memory.get_session_state()
        cycles = self.memory.get_all_cycles(limit=200)
        evidence = self.memory.get_recent_evidence(limit=200)
        sources = self.memory.get_all_sources(limit=500)
        propositions = self.memory.get_propositions()
        worldviews = self.memory.get_worldviews()
        questions = self.memory.get_all_questions()
        methods: Dict[str, Any] = {}
        if os.path.exists(REVIEW_PATH):
            try:
                with open(REVIEW_PATH, "r", encoding="utf-8") as handle:
                    methods = json.load(handle)
            except (OSError, ValueError):
                methods = {}

        lines = [
            "# Ultimate Reality Research Report", "",
            f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}",
            f"Recorded cycles: {state.get('cycle_count', len(cycles))}",
            f"Current stage: {state.get('current_stage', 'Not set')}",
            f"Overall confidence: {state.get('confidence', 'UNDETERMINED')}", "",
            "> This report describes the project ledger. AI output is not independent verification. Missing records and unresolved questions are shown as such.", "",
            "## Preliminary methods review", ""
        ]
        if methods:
            retrieval = methods.get("retrieval", {})
            lines += [f"- Search status: {_text(retrieval.get('status', 'unknown'))}",
                      f"- Results retrieved / accepted: {retrieval.get('retrieved', 0)} / {retrieval.get('accepted', 0)}",
                      f"- Limit: {_text(methods.get('limitations', 'Coverage is incomplete.'))}", "",
                      "### Methods assessment", "",
                      _text(methods.get("review", {}).get("synthesis", "No structured methods assessment was recorded.")), ""]
            for item in methods.get("review", {}).get("methods_and_fit", []):
                if isinstance(item, dict):
                    lines.append(f"- **{_text(item.get('method'))}:** {_text(item.get('appropriate_use'))} Limits: {_text(item.get('limits'))}")
            lines += ["", "### Sources retrieved for methods review", ""]
            for source in methods.get("sources", []):
                lines.append(f"- [{_text(source.get('title', 'Untitled'))}]({_text(source.get('url', ''))}) — {_text(source.get('source_type', 'unclassified'))}")
            if not methods.get("sources"):
                lines.append("No sources were retrieved.")
        else:
            lines.append("No preliminary methods review is recorded. Run `python main.py` once to begin it.")

        lines += ["", "## Current synthesis", "", _text(state.get("current_conclusion", "No synthesis recorded.")), "",
                  f"Strongest recorded support: {_text(state.get('strongest_evidence', 'None recorded.'))}",
                  f"Strongest recorded objection: {_text(state.get('strongest_objection', 'None recorded.'))}",
                  f"Remaining uncertainties: {_text(state.get('remaining_uncertainties', 'Not recorded.'))}", "",
                  "## Coverage and gaps", "",
                  f"- Tracked questions investigated at least once: {sum(1 for q in questions if q.get('times_investigated', 0) > 0)} / {len(questions)}",
                  f"- Questions still unexplored: {sum(1 for q in questions if q.get('times_investigated', 0) == 0)}",
                  f"- Worldviews with recorded criteria assessments: {sum(1 for w in worldviews if w.get('status') == 'ASSESSED' and w.get('criteria_scores_json'))} / {len(worldviews)}",
                  f"- Retrieved source records: {len(sources)}; evidence records: {len(evidence)}",
                  "- These counts measure project coverage only; they do not establish that a topic or tradition was adequately represented.", "",
                  "## Propositions", ""]
        for proposition in propositions:
            lines += [f"### {_text(proposition.get('code'))}: {_text(proposition.get('statement'))}",
                      f"- Status / confidence: {_text(proposition.get('status'))} / {_text(proposition.get('confidence'))}",
                      f"- Summary: {_text(proposition.get('evidence_summary', 'No summary recorded.'))}",
                      f"- Objections: {_text(proposition.get('key_objections', 'None recorded.'))}", ""]

        lines += ["## Worldview assessments", "",
                  "Unassessed positions have no score. Any recorded score is a heuristic summary, not a probability or measurement of truth.", ""]
        assessed = [w for w in worldviews if w.get("status") != "NOT_EVALUATED" and w.get("criteria_scores_json")]
        if assessed:
            for worldview in assessed:
                lines.append(f"### {_text(worldview.get('name'))}")
                lines.append(f"- Recorded score: {worldview.get('score', 0):.1f}/100 ({_text(worldview.get('status'))})")
                lines.append(f"- Rationale: {_text(worldview.get('explanatory_power', 'Not recorded.'))}")
                lines.append(f"- Objections: {_text(worldview.get('key_objections', 'Not recorded.'))}")
                lines.append(f"- Criteria: {_text(worldview.get('criteria_scores_json'))}")
                lines.append("")
        else:
            lines.append("No criteria-based assessments have been recorded.")

        lines += ["", "## Retrieved research sources", ""]
        if sources:
            for source in sources:
                lines.append(f"- [{_text(source.get('title', 'Untitled'))}]({_text(source.get('url', ''))}) — {_text(source.get('tier', source.get('source_type', 'unclassified')))}; {_text(source.get('peer_reviewed_status', 'peer-review status unknown'))}; {_text(source.get('snippet', ''))}")
        else:
            lines.append("No research sources are recorded.")

        lines += ["", "## Evidence ledger", ""]
        if evidence:
            for item in evidence:
                lines.append(f"- **{_text(item.get('evidence_category', 'Unclassified'))}:** {_text(item.get('claim', 'Claim not recorded.'))} — for: {_text(item.get('evidence_for', 'not recorded'))}; against: {_text(item.get('evidence_against', 'not recorded'))}; source: {_text(item.get('source_url', 'not recorded'))}")
        else:
            lines.append("No evidence records are recorded.")

        lines += ["", "## Research cycles", ""]
        if cycles:
            for cycle in cycles:
                lines += [f"### Cycle {cycle.get('cycle_num', '?')} — {_text(cycle.get('stage'))}",
                          f"**Question:** {_text(cycle.get('question'))}",
                          f"**Conclusion:** {_text(cycle.get('conclusion'))}",
                          f"**Confidence:** {_text(cycle.get('confidence', 'UNDETERMINED'))}",
                          f"**Offline fallback:** {'Yes' if cycle.get('is_offline_fallback') else 'No'}", ""]
        else:
            lines.append("No substantive research cycles have been recorded.")

        report_md = "\n".join(lines) + "\n"
        os.makedirs(REPORTS_DIR, exist_ok=True)
        filename = f"Ultimate_Reality_Research_Report_{time.strftime('%Y%m%d_%H%M%S', time.gmtime())}.md"
        for path in (os.path.join(REPORTS_DIR, filename), os.path.join(REPORTS_DIR, "LATEST_REPORT.md")):
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(report_md)
        return report_md

    def prune_reports_directory(self, max_reports: int = 5):
        files = sorted(f for f in os.listdir(REPORTS_DIR) if f.startswith("Ultimate_Reality_Research_Report_") and f.endswith(".md"))
        for filename in files[:-max_reports]:
            os.remove(os.path.join(REPORTS_DIR, filename))
