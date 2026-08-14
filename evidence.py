"""
Ultimate Reality Researcher - Evidence Ledger Engine
===================================================
Structures evidence records, computes confidence, maps claims to
hypotheses, and retrieves high-value evidence for prompt assembly.
"""

from typing import List, Dict, Any, Optional
from memory import ResearchMemory

class EvidenceLedger:
    def __init__(self, memory: Optional[ResearchMemory] = None):
        self.memory = memory or ResearchMemory()

    def add_evidence_record(self,
                            claim: str,
                            source: str,
                            source_url: str,
                            source_type: str = "Academic/Peer-Reviewed",
                            evidence_category: str = "PHILOSOPHICAL_ARGUMENT",
                            is_primary: bool = False,
                            evidence_for: str = "",
                            evidence_against: str = "",
                            reliability_score: float = 0.75,
                            supports_hypothesis: str = "",
                            challenges_hypothesis: str = "",
                            confidence: str = "SUPPORTED",
                            cycle_num: int = 0) -> int:
        """Records a new evidence entry into persistent SQLite storage."""
        record = {
            "claim": claim,
            "source": source,
            "source_url": source_url,
            "source_type": source_type,
            "evidence_category": evidence_category,
            "is_primary": is_primary,
            "evidence_for": evidence_for,
            "evidence_against": evidence_against,
            "reliability_score": reliability_score,
            "supports_hypothesis": supports_hypothesis,
            "challenges_hypothesis": challenges_hypothesis,
            "confidence": confidence,
            "cycle_num": cycle_num
        }
        self.memory.add_evidence_item(record)
        return cycle_num

    def get_compact_summary(self, query_terms: List[str] = None, limit: int = 6) -> str:
        """
        Formats a compact string of top relevant evidence records for LLM context,
        preventing prompt token explosion ($0 budget free-tier defense).
        """
        records = self.memory.search_evidence_for_prompt(query_terms or [], limit=limit)
        if not records:
            return "No previous evidence records stored for this query."

        lines = []
        for r in records:
            primary_tag = "[PRIMARY SOURCE]" if r.get("is_primary") else "[SECONDARY SOURCE]"
            cat = r.get("evidence_category", "PHILOSOPHICAL_ARGUMENT")
            lines.append(
                f"- Claim: {r['claim']}\n"
                f"  Category: [{cat}] | Source: {r['source']} ({r['source_type']}, Reliability: {r['reliability_score']:.2f}) {primary_tag}\n"
                f"  Supports: {r['supports_hypothesis'] or 'General'} | Challenges: {r['challenges_hypothesis'] or 'None'}\n"
                f"  Evidence For: {r['evidence_for'][:120]}...\n"
                f"  Evidence Against: {r['evidence_against'][:120]}..."
            )
        return "\n".join(lines)
