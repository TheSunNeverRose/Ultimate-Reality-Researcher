"""Methods-first review for the Ultimate Reality research workflow."""

import json
import hashlib
import os
from datetime import datetime, timezone
from typing import Any, Dict, List

from config import DATA_DIR, DB_PATH
from sources import FreeSourceInspector

_db_key = hashlib.sha256(os.path.abspath(DB_PATH).encode("utf-8")).hexdigest()[:12]
REVIEW_PATH = os.path.join(DATA_DIR, f"research_methodology_{_db_key}.json")
METHODS_QUESTIONS = [
    "philosophical methodology conceptual analysis argument reconstruction metaphysics limitations",
    "comparative philosophy methodology context commensurability translation cultural traditions",
    "academic religious studies method comparison traditions insider outsider source interpretation",
    "historical textual criticism method evaluating religious historical claims primary sources",
    "Indigenous research methodologies community authority reciprocity knowledge sovereignty",
    "systematic literature review search strategy source appraisal bias inclusion exclusion methods",
    "empirical cosmology evidence model assumptions interpretation limits scientific method",
]


def build_methodology_review(llm: Any, refresh: bool = False) -> Dict[str, Any]:
    """Research and record a bounded methodological review before substantive cycles."""
    if not refresh and os.path.exists(REVIEW_PATH):
        try:
            with open(REVIEW_PATH, "r", encoding="utf-8") as handle:
                cached = json.load(handle)
            if isinstance(cached, dict) and isinstance(cached.get("review"), dict):
                return cached
        except (OSError, ValueError):
            pass

    sources: List[Dict[str, Any]] = []
    retrieval_log = []
    seen = set()
    for query in METHODS_QUESTIONS:
        found, retrieved_count, accepted_count, rejected_count, status = FreeSourceInspector.acquire_sources_for_question(query)
        retrieval_log.append({"query": query, "retrieved": retrieved_count, "accepted": accepted_count,
                              "rejected": rejected_count, "status": status})
        for source in found:
            key = source.get("canonical_url") or source.get("url") or source.get("title")
            if key and key not in seen:
                seen.add(key)
                sources.append(source)
    retrieved = sum(item["retrieved"] for item in retrieval_log)
    accepted = len(sources)
    rejected = max(0, retrieved - accepted)
    status = "PARTIAL" if accepted else "NO_SOURCES_RETRIEVED"
    source_lines = [
        "- {title} | {url} | quality={quality} | snippet={snippet}".format(
            title=s.get("title", "Untitled"), url=s.get("url", ""),
            quality=s.get("source_type", "unassessed"), snippet=s.get("snippet", "")[:500]
        ) for s in sources
    ]
    source_text = "\n".join(source_lines[:50]) if source_lines else "No sources were retrieved."
    prompt = f"""Before investigating ultimate reality, assess these research approaches for fit and limits:
- Conceptual analysis, formal argument reconstruction, and validity/soundness checks for metaphysical arguments.
- Hermeneutics and historical/textual criticism for tradition-specific texts and historical claims.
- Comparative philosophy/religious studies that preserve original context, internal diversity, translation limits, and asymmetries.
- Empirical science only for empirically answerable claims; distinguish model results from metaphysical interpretations.
- Transparent literature searches, citation chaining, inclusion limits, and source appraisal; do not call this a systematic review unless exhaustive procedures were actually followed.
- Indigenous research protocols, community authority, reciprocity, and limits on outsider interpretation.
- Adversarial analysis, rival explanations, premise/dependency maps, uncertainty, and explicit disconfirmation conditions.

Retrieved sources and snippets:
{source_text}

Return JSON with: methods_and_fit (array of objects with method, appropriate_use, limits), workflow (ordered array), source_appraisal_rules (array), comparison_safeguards (array), known_gaps (array), and synthesis (string). Assess only what these sources support. If retrieval failed or metadata is thin, say so and do not invent citations or claim consensus. Treat traditions fairly, don't equate AI-generated summaries with primary sources, and don't force a final metaphysical verdict. Where Indigenous knowledge or restricted/community-held knowledge is concerned, do not imply that public availability makes it appropriate to use; recommend community-led sources and consent."""
    review = llm.generate_structured_json(prompt, role_name="Methodology_Review", stage="PRELIMINARY_METHODS")
    result: Dict[str, Any] = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "questions": METHODS_QUESTIONS,
        "search_log": retrieval_log,
        "retrieval": {"retrieved": retrieved, "accepted": accepted, "rejected": rejected, "status": status},
        "sources": sources,
        "review": review,
        "limitations": "This is a preliminary, bounded methods scan. Search coverage is incomplete; source metadata and AI synthesis require independent verification.",
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(REVIEW_PATH, "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
    return result


def methodology_summary(review: Dict[str, Any]) -> str:
    """Compact, auditable method guidance injected into each research cycle."""
    data = review.get("review", {})
    lines = ["METHODS-FIRST REVIEW (apply critically; this is guidance, not proof):"]
    for item in data.get("methods_and_fit", [])[:8]:
        if isinstance(item, dict):
            lines.append(f"- {item.get('method', 'Method')}: use {item.get('appropriate_use', '')}; limits: {item.get('limits', '')}")
    for rule in data.get("comparison_safeguards", [])[:8]:
        lines.append(f"- Comparison safeguard: {rule}")
    if len(lines) == 1:
        lines.append("- Methods review did not yield structured findings; use explicit search logs, source verification, rival arguments, context-sensitive comparison, and uncertainty. Do not claim a method review established consensus.")
    lines.append("- Review limitations: " + review.get("limitations", "Coverage is incomplete."))
    return "\n".join(lines)
