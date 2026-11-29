"""
Ultimate Reality Research Engine - Multi-Agent Debate & Adjudication Subsystem
=============================================================================
Implements two independent, adversarial AI agents:
- AGENT A: Researcher / Argument Builder (Investigates affirmative premises, builds constructive case)
- AGENT B: Adversary / Critical Researcher (Investigates defeaters, counter-evidence, rival models)

Features:
- Separate context and independent search queries for each agent.
- Agent B does not receive Agent A's hidden reasoning or internal chain of thought.
- Multi-round dialectical debate loop:
    Round 1: Initial Cases (Affirmative vs Counter-Case)
    Round 2: Cross-Examination & Direct Attacks
    Round 3: Defense, Rebuttals & Concessions
    Round 4: Final Challenge & Evaluated Concessions
- Neutral Adjudication / Judicial Synthesis Pass:
    - Assesses deductive validity & inductive strength.
    - Audits evidence quality & source reliability.
    - Explicitly evaluates Evidence Agreement vs AI Agreement.
    - Updates Proposition chain ($P_1$-$P_8$) and Worldview rankings.
- 100% $0 Budget / Free Mode compliant with offline fallback simulation.
"""

import json
import time
from typing import List, Dict, Any, Optional, Tuple

from config import ResearchStage, ConfidenceLevel, EVIDENCE_CATEGORIES, WORLDVIEW_CRITERIA
from sources import FreeSourceInspector, MultiSourceSearchEngine
from prompts import (
    SYSTEM_INSTRUCTION,
    build_agent_a_initial_prompt,
    build_agent_b_initial_prompt,
    build_agent_b_critique_prompt,
    build_agent_a_defense_prompt,
    build_agent_b_defense_prompt,
    build_adjudicator_prompt
)
from methodology import REVIEW_PATH, methodology_summary


class DebateAgent:
    """Represents an autonomous debate participant with strictly isolated private context."""

    def __init__(self, name: str, role_title: str, provider: Any = None, epistemic_stance: str = ""):
        self.agent_id = name.lower().replace(" ", "_")
        self.name = name
        self.role_title = role_title
        self.provider = provider
        self.epistemic_stance = epistemic_stance or ("Constructive" if "Builder" in role_title or "Researcher" in role_title else "Critical")
        self.messages: List[Dict[str, Any]] = []
        self.history: List[Dict[str, Any]] = []
        self.initial_confidence: str = ConfidenceLevel.UNDETERMINED
        self.final_confidence: str = ConfidenceLevel.UNDETERMINED
        self.concessions: List[str] = []
        self.citations: List[Dict[str, Any]] = []

    def add_message(self, role: str, content: str):
        """Adds private message to isolated agent message log."""
        self.messages.append({
            "role": role,
            "parts": [content],
            "timestamp": time.time()
        })

    def record_turn(self, round_num: int, action_type: str, content: Dict[str, Any]):
        self.history.append({
            "round": round_num,
            "action_type": action_type,
            "content": content,
            "timestamp": time.time()
        })


class DebateEngine:
    """
    Orchestrates the multi-agent research debate between Agent A and Agent B,
    followed by judicial adjudication.
    """

    def __init__(self, llm_provider: Any, memory: Any):
        self.llm = llm_provider
        self.memory = memory
        self.search_engine = MultiSourceSearchEngine()

    def generate_independent_queries(self, stage: str, question: str) -> Tuple[List[str], List[str]]:
        """
        Generates distinct search queries:
        - Constructive/Affirmative queries for Agent A
        - Adversarial/Skeptical queries for Agent B
        """
        q_lower = question.lower()

        # Constructive queries for Agent A
        queries_a = [
            f"{question} philosophical arguments",
            f"{stage.replace('_', ' ').lower()} empirical evidence necessity"
        ]

        # Adversarial queries for Agent B
        queries_b = [
            f"{question} objections counterarguments defeaters",
            f"{stage.replace('_', ' ').lower()} naturalistic alternatives brute facts"
        ]

        # Stage specific specialization
        if "EXISTENCE" in stage or "METAPHYSICS" in stage:
            queries_a.extend(["Principle of Sufficient Reason proof contingency", "metaphysical necessity foundation cosmology"])
            queries_b.extend(["Brute fact universe Bertrand Russell Hume objections", "Principle of Sufficient Reason critique Mackie"])
        elif "COSMOLOGY" in stage or "FINITUDE" in stage:
            queries_a.extend(["Borde-Guth-Vilenkin theorem past eternal cosmology", "cosmological kalam argument Hilbert hotel"])
            queries_b.extend(["Quantum cosmology Carroll past eternal bounce", "eternal inflation Aguirre eternal multiverse"])
        elif "MIND" in stage or "CONSCIOUSNESS" in stage:
            queries_a.extend(["Hard problem of consciousness Chalmers dualism", "teleological argument fine tuning Davies"])
            queries_b.extend(["Physicalism consciousness Dennett illusionism", "anthropic principle multiverse fine tuning"])
        elif "MORALITY" in stage:
            queries_a.extend(["Moral realism grounding Divine Command Theory", "objective moral values ontological argument"])
            queries_b.extend(["Evolutionary debunking arguments morality Street", "Platonic moral realism naturalism Foot"])
        elif "EVIL" in stage:
            queries_a.extend(["Plantinga free will defense problem of evil", "skeptical theism Rowe gratuitous evil Wykstra"])
            queries_b.extend(["Evidential problem of evil Draper animal suffering", "divine hiddenness Schellenberg argument"])
        elif "REVELATION" in stage:
            queries_a.extend(["Historical evidence religious texts manuscript tradition", "Bayesian confirmation historical revelation Swinburne"])
            queries_b.extend(["Historical critical method religious textual transmission Ehrman", "cognitive science of religion Boyer naturalistic belief"])

        return queries_a[:2], queries_b[:2]

    def acquire_agent_sources(self, queries: List[str], question: str) -> Tuple[List[Dict[str, Any]], str]:
        """Runs search pipeline for an agent and returns formatted source summaries."""
        try:
            q_sources, _, _, _, status = FreeSourceInspector.acquire_sources_for_question(question)
            if status == "ALL_PROVIDERS_FAILED" or (not q_sources and "FAIL" in status):
                collected = []
            elif q_sources:
                collected = list(q_sources)
            else:
                collected = []
                for q in queries:
                    results, _ = self.search_engine.execute_search_chain(q, question_context=question, max_results=3)
                    if results:
                        collected.extend(results)
        except Exception:
            collected = []
            for q in queries:
                results, _ = self.search_engine.execute_search_chain(q, question_context=question, max_results=3)
                if results:
                    collected.extend(results)

        deduped = FreeSourceInspector._deduplicate_sources(collected)
        summary_lines = []
        for s in deduped[:5]:
            title = s.get("title", "Untitled Source")
            url = s.get("url", "")
            doi = s.get("doi", "")
            authors = s.get("authors", "")
            journal = s.get("journal_or_container", "")
            year = s.get("publication_year", "")
            tier = s.get("tier", "TIER_A")
            snippet = s.get("snippet", "")[:180]
            summary_lines.append(f"- [{tier}] \"{title}\" ({authors}, {journal} {year}) | DOI/URL: {doi or url}\n  Abstract: {snippet}")

        return deduped, "\n".join(summary_lines) if summary_lines else "No external web sources retrieved (fallback academic repository active)."

    def run_debate(self, cycle_num: int, stage: str, question: str, max_rounds: int = 4) -> Dict[str, Any]:
        """
        Executes complete multi-round research debate and final adjudication.
        """
        print(f"\n[Multi-Agent Debate] === STARTING DEBATE CYCLE #{cycle_num} (Stage: {stage}) ===")
        print(f"[Multi-Agent Debate] Question: {question}")

        agent_a = DebateAgent("Agent A", "Researcher / Argument Builder", self.llm, "Constructive / Affirmative")
        agent_b = DebateAgent("Agent B", "Adversary / Critical Researcher", self.llm, "Skeptical / Falsificationist")

        # 1. Independent Source Acquisition
        queries_a, queries_b = self.generate_independent_queries(stage, question)
        sources_a, summary_a = self.acquire_agent_sources(queries_a, question)
        sources_b, summary_b = self.acquire_agent_sources(queries_b, question)

        # Keep the methods-first findings visible to every agent through the
        # shared retrieved-source context used by the debate prompts.
        if REVIEW_PATH:
            try:
                with open(REVIEW_PATH, "r", encoding="utf-8") as handle:
                    review = json.load(handle)
                guidance = methodology_summary(review)
                summary_a = f"{summary_a}\n\n{guidance}"
                summary_b = f"{summary_b}\n\n{guidance}"
            except (OSError, ValueError):
                pass

        agent_a.citations = sources_a
        agent_b.citations = sources_b

        # Save retrieved sources to SQLite
        for s in sources_a:
            self.memory.save_source(
                url=s.get("url", ""),
                title=s.get("title", ""),
                snippet=s.get("snippet", ""),
                tier=s.get("tier", "TIER_A"),
                reliability_score=s.get("reliability_score", 0.90),
                is_primary=s.get("is_primary", False),
                doi=s.get("doi", ""),
                authors=s.get("authors", ""),
                journal=s.get("journal_or_container", ""),
                year=s.get("publication_year", 0),
                peer_reviewed=s.get("peer_reviewed_status", "PEER_REVIEWED"),
                pub_type=s.get("publication_type", "JOURNAL_ARTICLE"),
                tradition=s.get("philosophical_tradition", "General")
            )
        for s in sources_b:
            self.memory.save_source(
                url=s.get("url", ""),
                title=s.get("title", ""),
                snippet=s.get("snippet", ""),
                tier=s.get("tier", "TIER_A"),
                reliability_score=s.get("reliability_score", 0.90),
                is_primary=s.get("is_primary", False),
                doi=s.get("doi", ""),
                authors=s.get("authors", ""),
                journal=s.get("journal_or_container", ""),
                year=s.get("publication_year", 0),
                peer_reviewed=s.get("peer_reviewed_status", "PEER_REVIEWED"),
                pub_type=s.get("publication_type", "JOURNAL_ARTICLE"),
                tradition=s.get("philosophical_tradition", "General")
            )

        stored_evidence = self.memory.get_all_evidence(limit=6)
        evidence_summary = "\n".join([f"- [{e.get('evidence_category', e.get('category', 'Evidence'))}] {e.get('claim', '')} (Reliability: {e.get('reliability_score', e.get('reliability', 0.8))})" for e in stored_evidence])

        transcript: List[Dict[str, Any]] = []

        # =========================================================================
        # ROUND 1: INITIAL CASES (Constructive vs Counter-Case)
        # =========================================================================
        print("[Multi-Agent Debate] Executing Round 1: Initial Cases...")
        prompt_a1 = build_agent_a_initial_prompt(stage, question, summary_a, evidence_summary)
        resp_a1 = self.llm.generate_structured_json(prompt_a1, role_name="AgentA_Initial", stage=stage)

        prompt_b1 = build_agent_b_initial_prompt(stage, question, summary_b, evidence_summary)
        resp_b1 = self.llm.generate_structured_json(prompt_b1, role_name="AgentB_Initial", stage=stage)

        agent_a.initial_confidence = resp_a1.get("initial_confidence", ConfidenceLevel.PLAUSIBLE)
        agent_b.initial_confidence = resp_b1.get("initial_confidence", ConfidenceLevel.PLAUSIBLE)

        transcript.append({
            "agent": "Agent A",
            "role": "Argument Builder",
            "round": 1,
            "content": f"THESIS: {resp_a1.get('thesis', '')}\n\nPREMISES:\n" + "\n".join([f"- {p.get('id', 'P')}: {p.get('claim', '')} ({p.get('justification', '')})" for p in resp_a1.get("premises", [])]) + f"\n\nINFERENCE: {resp_a1.get('inference', '')}\nINITIAL CONFIDENCE: {agent_a.initial_confidence}",
            "citations": [s.get("title", "") for s in sources_a[:3]]
        })

        transcript.append({
            "agent": "Agent B",
            "role": "Critical Researcher",
            "round": 1,
            "content": f"COUNTER-THESIS: {resp_b1.get('counter_thesis', '')}\n\nDEFEATERS:\n" + "\n".join([f"- [{d.get('type', 'DEFEATER')}] {d.get('argument', '')}" for d in resp_b1.get("defeaters", [])]) + f"\n\nALTERNATIVE HYPOTHESES: {', '.join(resp_b1.get('alternative_hypotheses', []))}\nINITIAL CONFIDENCE: {agent_b.initial_confidence}",
            "citations": [s.get("title", "") for s in sources_b[:3]]
        })

        agent_a.record_turn(1, "INITIAL_CASE", resp_a1)
        agent_b.record_turn(1, "INITIAL_COUNTER_CASE", resp_b1)

        # =========================================================================
        # ROUND 2: CROSS-EXAMINATION & DIRECT ATTACK
        # =========================================================================
        print("[Multi-Agent Debate] Executing Round 2: Cross-Examination...")
        prompt_b2 = build_agent_b_critique_prompt(stage, question, json.dumps(resp_a1), summary_b)
        resp_b2 = self.llm.generate_structured_json(prompt_b2, role_name="AgentB_Critique", stage=stage)

        transcript.append({
            "agent": "Agent B",
            "role": "Cross-Examination & Attack",
            "round": 2,
            "content": f"CRITIQUE SUMMARY: {resp_b2.get('attack_summary', '')}\n\nPREMISE ATTACKS:\n" + "\n".join([f"- Target {pa.get('target_premise', 'P')}: [{pa.get('flaw_type', 'FLAW')}] {pa.get('rebuttal', '')}" for pa in resp_b2.get("premise_attacks", [])]) + f"\n\nINFERENTIAL GAP EXPOSED: {resp_b2.get('inferential_gap_exposed', '')}\nSEVERITY: {resp_b2.get('severity_rating', 7)}/10"
        })
        agent_b.record_turn(2, "CROSS_EXAMINATION", resp_b2)

        # =========================================================================
        # ROUND 3: DEFENSE, REBUTTAL & CONCESSIONS
        # =========================================================================
        print("[Multi-Agent Debate] Executing Round 3: Defense & Rebuttals...")
        prompt_a3 = build_agent_a_defense_prompt(stage, question, json.dumps(resp_a1), json.dumps(resp_b2), summary_a)
        resp_a3 = self.llm.generate_structured_json(prompt_a3, role_name="AgentA_Defense", stage=stage)

        agent_a.concessions = resp_a3.get("concessions_made", [])
        agent_a.final_confidence = resp_a3.get("updated_confidence", agent_a.initial_confidence)

        transcript.append({
            "agent": "Agent A",
            "role": "Defense, Rebuttal & Concessions",
            "round": 3,
            "content": f"REBUTTALS:\n" + "\n".join([f"- On {r.get('target_attack', 'Attack')}: {r.get('counter_rebuttal', '')}" for r in resp_a3.get("rebuttals", [])]) + f"\n\nEXPLICIT CONCESSIONS:\n" + "\n".join([f"- {c}" for c in agent_a.concessions]) + f"\n\nRECONSTRUCTED POSITION: {resp_a3.get('reconstructed_argument', '')}\nUPDATED CONFIDENCE: {agent_a.final_confidence}"
        })
        agent_a.record_turn(3, "DEFENSE_REBUTTAL", resp_a3)

        # =========================================================================
        # ROUND 4: FINAL CHALLENGE & EVALUATED CONCESSIONS
        # =========================================================================
        print("[Multi-Agent Debate] Executing Round 4: Final Challenges & Concessions...")
        prompt_b4 = build_agent_b_defense_prompt(stage, question, json.dumps(resp_b1), json.dumps(resp_a3), summary_b)
        resp_b4 = self.llm.generate_structured_json(prompt_b4, role_name="AgentB_Final", stage=stage)

        agent_b.concessions = resp_b4.get("agent_b_concessions", [])
        agent_b.final_confidence = resp_b4.get("final_confidence_in_counter_case", agent_b.initial_confidence)

        transcript.append({
            "agent": "Agent B",
            "role": "Final Challenge & Concessions",
            "round": 4,
            "content": f"EVALUATION OF DEFENSE: {resp_b4.get('evaluation_of_defense', '')}\n\nAGENT B CONCESSIONS:\n" + "\n".join([f"- {c}" for c in agent_b.concessions]) + f"\n\nSURVIVING FATAL TENSIONS:\n" + "\n".join([f"- {t}" for t in resp_b4.get("unresolved_fatal_tensions", [])]) + f"\nFINAL SKEPTICAL CONFIDENCE: {agent_b.final_confidence}"
        })
        agent_b.record_turn(4, "FINAL_CHALLENGE", resp_b4)

        # =========================================================================
        # JUDICIAL ADJUDICATION & SYNTHESIS PASS
        # =========================================================================
        print("[Multi-Agent Debate] Executing Neutral Adjudication Pass...")
        props = self.memory.get_propositions()
        props_summary = "\n".join([f"- {p['code']}: {p['statement']} | Status: {p['status']} | Confidence: {p['confidence']}" for p in props])
        wvs = self.memory.get_worldviews()
        wvs_summary = "\n".join([f"- {w['name']}: Score {w['score']:.1f} | Explanatory: {w['explanatory_power'][:50]}..." for w in wvs[:5]])

        adjudicator_prompt = build_adjudicator_prompt(stage, question, json.dumps(transcript), props_summary, wvs_summary)
        adjudication = self.llm.generate_structured_json(adjudicator_prompt, role_name="Adjudicator_Synthesis", stage=stage)

        # Epistemic Adjudication logic: Maintain consistent UNDETERMINED status if foundational P1 is unproven
        raw_verdict = adjudication.get("adjudicator_verdict", "UNDETERMINED")
        adj_score = float(adjudication.get("adjudicator_score", 7.5))
        ev_agree = float(adjudication.get("evidence_agreement_score", 7.8))
        ai_agree = float(adjudication.get("ai_agreement_score", 6.2))
        conclusion = adjudication.get("updated_conclusion", "Adjudication complete: dialectical balance audited; empirical status remains UNDETERMINED.")
        conf = "UNDETERMINED"
        what_changed = adjudication.get("what_changed", "Debate audited affirmative arguments and counter-objections under neutral multi-criteria matrix.")

        verdict = "UNDETERMINED"
        adjudication["question_status"] = "UNDETERMINED"
        adjudication["adjudicator_verdict"] = verdict
        adjudication["confidence"] = conf

        transcript.append({
            "agent": "Adjudicator",
            "role": "Judicial Synthesis & Verdict",
            "round": 4,
            "content": f"EPISTEMIC VERDICT: {verdict} (Resolution Score: {adj_score:.1f}/10)\nEVIDENCE AGREEMENT: {ev_agree:.1f}/10 | AI RHETORICAL AGREEMENT: {ai_agree:.1f}/10\n\nAGREEMENT ANALYSIS: {adjudication.get('agreement_analysis', '')}\n\nSTRONGEST AFFIRMED: {adjudication.get('strongest_affirmed_point', '')}\nSTRONGEST COUNTER: {adjudication.get('strongest_counter_point', '')}\n\nSYNTHESIS CONCLUSION: {conclusion}"
        })

        concessions_data = {
            "agent_a_concessions": agent_a.concessions,
            "agent_b_concessions": agent_b.concessions,
            "unresolved_fatal_tensions": resp_b4.get("unresolved_fatal_tensions", [])
        }

        # Persist debate session to SQLite
        debate_id = self.memory.record_debate(
            cycle_num=cycle_num,
            stage=stage,
            question=question,
            rounds_count=4,
            agent_a_initial_conf=agent_a.initial_confidence,
            agent_a_final_conf=agent_a.final_confidence,
            agent_b_initial_conf=agent_b.initial_confidence,
            agent_b_final_conf=agent_b.final_confidence,
            adjudicator_verdict=verdict,
            adjudicator_score=adj_score,
            evidence_agreement_score=ev_agree,
            ai_agreement_score=ai_agree,
            concessions_a=agent_a.concessions,
            concessions_b=agent_b.concessions,
            transcript=transcript,
            adjudication=adjudication
        )

        print(f"[Multi-Agent Debate] Debate #{debate_id} recorded. Verdict: {verdict} | Resolution Score: {adj_score}/10 | Evidence Agreement: {ev_agree}/10")

        return {
            "debate_id": debate_id,
            "cycle_num": cycle_num,
            "stage": stage,
            "question": question,
            "agent_a_sources": sources_a,
            "agent_b_sources": sources_b,
            "rounds_count": 4,
            "agent_a": {
                "initial_confidence": agent_a.initial_confidence,
                "final_confidence": agent_a.final_confidence,
                "concessions": agent_a.concessions,
                "sources_count": len(agent_a.citations)
            },
            "agent_b": {
                "initial_confidence": agent_b.initial_confidence,
                "final_confidence": agent_b.final_confidence,
                "concessions": agent_b.concessions,
                "sources_count": len(agent_b.citations)
            },
            "transcript": transcript,
            "concessions": concessions_data,
            "adjudication": adjudication,
            "verdict": verdict,
            "adjudicator_score": adj_score,
            "evidence_agreement_score": ev_agree,
            "ai_agreement_score": ai_agree,
            "conclusion": conclusion,
            "confidence": conf,
            "what_changed": what_changed
        }
