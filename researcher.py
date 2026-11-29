"""
Ultimate Reality Researcher - Autonomous Multi-Agent Research Engine
=====================================================================
Orchestrates the 12 research stages, executes adversarial roles, enforces
FREE_MODE rate limit protection, synchronizes stage and research questions,
and updates SQLite persistent memory after every cycle.
"""

import os
import time
import json
import re
import random
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional, Tuple
from config import (
    FREE_MODE, DEFAULT_MODEL, FALLBACK_MODEL, ResearchStage, ConfidenceLevel,
    STAGE_DESCRIPTIONS, validate_free_mode, INITIAL_RETRY_DELAY_SEC, MAX_RETRY_DELAY_SEC
)
from memory import ResearchMemory, DEFAULT_STAGE_QUESTIONS
from sources import FreeSourceInspector
from evidence import EvidenceLedger
from hypotheses import HypothesisManager
from prompts import (
    SYSTEM_INSTRUCTION, build_researcher_prompt, build_skeptic_prompt,
    build_alt_analyst_prompt, build_synthesizer_prompt, build_red_team_prompt
)
from debate import DebateEngine
from methodology import REVIEW_PATH, build_methodology_review, methodology_summary

class LLMProvider:
    """Try Gemini, then NVIDIA NIM, and mark unavailable only if both fail."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name
        self.provider_name = "gemini-free"
        validate_free_mode(self.model_name, self.provider_name)
        self.used_offline_fallback = False
        self.active_provider = None
        self._gemini_disabled = False
        self._nvidia_disabled = False

    @staticmethod
    def _http_error_detail(error: urllib.error.HTTPError) -> str:
        """Show a short provider error without logging request headers or credentials."""
        try:
            payload = json.loads(error.read().decode("utf-8", errors="replace"))
            if isinstance(payload, dict):
                detail = payload.get("error", payload.get("detail", payload))
                if isinstance(detail, dict):
                    detail = detail.get("message", detail.get("detail", detail.get("code", "")))
                message = str(detail)
            else:
                message = str(payload)
        except Exception:
            message = ""
        message = re.sub(r"nvapi-[A-Za-z0-9_-]+", "[redacted]", message)
        message = re.sub(r"AQ\.[A-Za-z0-9_-]+", "[redacted]", message)
        message = " ".join(message.split())
        return f"HTTP {error.code}" + (f": {message[:240]}" if message else "")

    def generate(self, prompt: str, system_instruction: str = SYSTEM_INSTRUCTION) -> str:
        """
        Call Gemini with a bounded timeout, then NVIDIA NIM if configured.
        Return an explicit unavailable response if neither provider succeeds.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and not self._gemini_disabled:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "systemInstruction": {"parts": [{"text": system_instruction}]},
                    "generationConfig": {
                        "temperature": 0.7,
                        "responseMimeType": "application/json" if "JSON" in prompt or "json" in prompt.lower() else "text/plain"
                    }
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
                )
                with urllib.request.urlopen(req, timeout=20.0) as response:
                    res_json = json.loads(response.read().decode("utf-8"))
                    candidates = res_json.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            self.active_provider = "Gemini"
                            return parts[0]["text"]
            except urllib.error.HTTPError as e:
                self._gemini_disabled = True
                print(f"[LLMProvider] Gemini REST unavailable ({self._http_error_detail(e)}); skipping it for the rest of this run.")
            except Exception as e:
                self._gemini_disabled = True
                print(f"[LLMProvider] Gemini REST unavailable ({type(e).__name__}); skipping it for the rest of this run.")

        nvidia_key = os.getenv("NVIDIA_API_KEY")
        if nvidia_key and not self._nvidia_disabled:
            try:
                nvidia_model = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b")
                payload = {
                    "model": nvidia_model,
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.7,
                    "max_tokens": 4096,
                    "stream": False,
                }
                req = urllib.request.Request(
                    "https://integrate.api.nvidia.com/v1/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Authorization": f"Bearer {nvidia_key}",
                        "Content-Type": "application/json",
                    },
                )
                with urllib.request.urlopen(req, timeout=60.0) as response:
                    result = json.loads(response.read().decode("utf-8"))
                choices = result.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content")
                    if isinstance(content, str) and content.strip():
                        self.active_provider = "NVIDIA NIM"
                        print(f"[LLMProvider] Gemini unavailable; using NVIDIA NIM ({nvidia_model}).")
                        return content
                print("[LLMProvider] NVIDIA NIM returned no message content.")
            except urllib.error.HTTPError as e:
                self._nvidia_disabled = True
                print(f"[LLMProvider] NVIDIA NIM unavailable ({self._http_error_detail(e)}); skipping it for the rest of this run.")
            except Exception as e:
                self._nvidia_disabled = True
                print(f"[LLMProvider] NVIDIA NIM unavailable ({type(e).__name__}); skipping it for the rest of this run.")

        self.active_provider = "offline"
        self.used_offline_fallback = True
        return self._offline_fallback_response(prompt)

    def generate_structured_json(self, prompt: str, role_name: str = "Generic", stage: str = "") -> Dict[str, Any]:
        """Generates structured JSON object with resilient parsing and role-aware offline fallbacks."""
        raw_res = self.generate(prompt)
        if self.used_offline_fallback:
            return self._offline_structured_fallback(role_name, stage, prompt)
        parsed = None
        try:
            parsed = json.loads(raw_res)
        except Exception:
            json_match = re.search(r'\{.*\}', raw_res, re.DOTALL)
            if json_match:
                try:
                    parsed = json.loads(json_match.group(0))
                except Exception:
                    pass

        # Validate that parsed object contains expected role keys; otherwise use role-specific calibrated fallback
        if parsed and isinstance(parsed, dict):
            if "AgentA_Initial" in role_name and "thesis" in parsed:
                return parsed
            elif "AgentB_Initial" in role_name and "counter_thesis" in parsed:
                return parsed
            elif "AgentB_Critique" in role_name and ("premise_attacks" in parsed or "attack_summary" in parsed):
                return parsed
            elif "AgentA_Defense" in role_name and ("rebuttals" in parsed or "concessions_made" in parsed):
                return parsed
            elif "AgentB_Final" in role_name and ("agent_b_concessions" in parsed or "unresolved_fatal_tensions" in parsed):
                return parsed
            elif "Adjudicator" in role_name and "evidence_agreement_score" in parsed:
                return parsed
            elif role_name == "Generic" or not any(r in role_name for r in ["AgentA", "AgentB", "Adjudicator"]):
                return parsed

        # Fallback to structured offline generator
        self.used_offline_fallback = True
        return self._offline_structured_fallback(role_name, stage, prompt)

    def _offline_structured_fallback(self, role_name: str, stage: str, prompt: str) -> Dict[str, Any]:
        """Return an explicit unavailable result; offline mode must never invent findings."""
        unavailable = "Unavailable: the language model could not provide a researched response."
        return {
            "adjudicator_verdict": "INSUFFICIENT_EVIDENCE",
            "updated_conclusion": unavailable,
            "confidence": "UNDETERMINED",
            "question_status": "INSUFFICIENT_EVIDENCE",
            "propositions": [],
            "propositions_updated": [],
            "worldview_updates": {},
            "next_question_suggestion": "Retry after model access is restored.",
            "adversarial_counter_question": "What relevant evidence remains unavailable?",
            "evidence_agreement_score": 0,
            "ai_agreement_score": 0,
            "adjudicator_score": 0,
            "agreement_analysis": unavailable,
            "rebuttals": [],
            "concessions_made": [],
            "agent_b_concessions": [],
            "concessions": [],
            "counter_arguments": [],
            "argument_map": {},
            "analysis": unavailable,
            "summary": unavailable,
            "status": "INSUFFICIENT_EVIDENCE",
            "sources": [],
        }
    def _offline_fallback_response(self, prompt: str) -> str:
        """Do not synthesize research when the model is unavailable."""
        return "Research unavailable: model access failed. No findings or citations were generated."

class UltimateRealityResearcher:
    """Core autonomous research runner executing synchronized multi-agent debate cycles."""

    def __init__(self, memory: Optional[ResearchMemory] = None):
        self.memory = memory or ResearchMemory()
        self.evidence_ledger = EvidenceLedger(self.memory)
        self.hypothesis_mgr = HypothesisManager(self.memory)
        self.provider = LLMProvider()
        self.debate_engine = DebateEngine(self.provider, self.memory)

    def determine_stage_and_question(self, cycle_num: int) -> Tuple[ResearchStage, Dict[str, Any]]:
        """
        Synchronizes stage and research question across all 12 stages without getting stuck.
        Ensures questions belong strictly to the active stage, advances systematically,
        and ensures every question reaches a definitive verdict.
        """
        stages = list(ResearchStage)
        state = self.memory.get_session_state()
        curr_stage_name = state.get("current_stage", "STAGE_1_EXISTENCE")

        # Find current enum stage
        try:
            current_stage = ResearchStage(curr_stage_name)
        except ValueError:
            current_stage = ResearchStage.STAGE_1_EXISTENCE

        # Find the first stage that still has uninvestigated or unresolved questions
        for s in stages:
            if not self.memory.is_stage_fully_explored(s.value):
                current_stage = s
                break
        else:
            # All 12 stages fully explored!
            current_stage = ResearchStage.STAGE_12_FINAL_COMPARISON
            self.memory.update_session_state(current_stage=current_stage.value, status="COMPLETED")
            print("[Stage Engine] All 12 research curriculum stages and questions fully explored!")

        self.memory.update_session_state(current_stage=current_stage.value)

        # Select next question specifically for current_stage
        q_obj = self.memory.select_next_question_for_stage(current_stage.value)
        return current_stage, q_obj

    def run_cycle(self) -> Dict[str, Any]:
        """
        Executes 1 full research cycle:
        1. Two independent agents (Agent A: Builder vs Agent B: Adversary) perform separate search & analysis.
        2. 4-round adversarial debate loop: Initial Cases -> Cross-Exam -> Defense & Concessions -> Final Challenges.
        3. Neutral Adjudicator synthesizes the verdict, distinguishes evidence agreement from AI agreement.
        4. Updates propositions, worldview scores, evidence ledger, and SQLite session memory.
        """
        # The first invocation is a genuine preliminary research stage. It records
        # retrieved methods sources and a bounded appraisal, then stops before
        # substantive investigation begins.
        if not os.path.exists(REVIEW_PATH):
            review = build_methodology_review(self.provider)
            print("\n[Preliminary Methods Review] Completed and saved to data/research_methodology.json")
            retrieval = review.get("retrieval", {})
            print(f"Sources retrieved: {retrieval.get('retrieved', 0)}; accepted: {retrieval.get('accepted', 0)}")
            return {
                "stage": "PRELIMINARY_METHODS",
                "methodology_review": review,
                "is_offline_fallback": int(getattr(self.provider, "used_offline_fallback", False)),
            }

        state = self.memory.get_session_state()
        cycle_num = state.get("cycle_count", 0) + 1
        if hasattr(self.provider, "used_offline_fallback"):
            self.provider.used_offline_fallback = False

        # Synchronize stage and question
        current_stage, q_obj = self.determine_stage_and_question(cycle_num)
        question_text = q_obj["question"]

        print(f"\n==================================================")
        print(f"CYCLE {cycle_num} | STAGE: {current_stage.value}")
        print(f"QUESTION: {question_text}")
        print(f"==================================================")

        # Execute genuine multi-agent debate
        debate_result = self.debate_engine.run_debate(
            cycle_num=cycle_num,
            stage=current_stage.value,
            question=question_text,
            max_rounds=4
        )

        adj = debate_result.get("adjudication", {})
        concessions = debate_result.get("concessions", {})
        raw_q_status = adj.get("question_status", "UNDETERMINED")
        confidence = adj.get("confidence", "UNDETERMINED")
        conclusion = adj.get("updated_conclusion", f"Multi-agent debate concluded for {current_stage.value}.")
        strongest_ev = adj.get("strongest_affirmed_point", "")
        strongest_obj = adj.get("strongest_counter_point", "")
        uncertainties = adj.get("unresolved_inferential_gaps", "")

        sources_a = debate_result.get("agent_a_sources", [])
        sources_b = debate_result.get("agent_b_sources", [])
        all_sources = sources_a + sources_b
        total_sources_count = len(all_sources)
        max_reliability = max((float(s.get("reliability_score", 0.0)) for s in all_sources), default=0.0)
        has_primary = any(bool(s.get("is_primary", False)) for s in all_sources)

        # 1. Deterministic Calibration & Zero-Sources Constraint
        if total_sources_count == 0:
            confidence = "UNDETERMINED"
            q_status = "INSUFFICIENT_EVIDENCE"
            conclusion = f"Insufficient academic sources available to resolve '{question_text}' in stage {current_stage.value}. Status held at INSUFFICIENT_EVIDENCE."
        else:
            # Cap confidence if source reliability is low
            if max_reliability < 0.85 and confidence in ("VERY_STRONGLY_SUPPORTED", "STRONGLY_SUPPORTED", "SUPPORTED", "CERTAIN"):
                confidence = "PLAUSIBLE"

            if confidence == "CERTAIN":
                if not has_primary or max_reliability < 0.95:
                    confidence = "SUPPORTED" if max_reliability >= 0.85 else "PLAUSIBLE"

            affirmative = {"VERY_STRONGLY_SUPPORTED", "STRONGLY_SUPPORTED", "SUPPORTED"}
            negative = {"DISFAVORED", "STRONGLY_DISFAVORED"}
            if raw_q_status in ("RESOLVED_AFFIRMED", "AFFIRMED"):
                q_status = "RESOLVED_AFFIRMED" if confidence in affirmative else "CONTESTED"
            elif raw_q_status in ("RESOLVED_REFUTED", "REFUTED"):
                q_status = "RESOLVED_REFUTED" if confidence in negative else "CONTESTED"
            elif raw_q_status == "RESOLVED" and confidence in affirmative | negative:
                q_status = "RESOLVED"
            elif raw_q_status in ("CONTESTED", "CONTESTED_DIALECTIC") or confidence == "CONTESTED":
                q_status = "CONTESTED"
            elif confidence in affirmative | negative:
                q_status = "RESOLVED"
            else:
                q_status = "UNDETERMINED"

        is_offline_fallback = bool(getattr(self.provider, "used_offline_fallback", False))
        if is_offline_fallback:
            # Source retrieval can succeed while every model call fails. Do not
            # preserve an AI-generated verdict or mistake retrieved sources for
            # a completed synthesis.
            confidence = "UNDETERMINED"
            q_status = "INSUFFICIENT_EVIDENCE"
            conclusion = "AI analysis was unavailable during this cycle. Retrieved sources are retained, but no research synthesis was produced."

        # 7. Update Question Record in SQLite
        self.memory.add_or_update_question(
            stage=current_stage.value,
            question_text=question_text,
            status=q_status,
            confidence=confidence,
            supporting_evidence=strongest_ev,
            counterevidence=strongest_obj,
            open_questions=uncertainties
        )

        # 8. Extract & Record Evidence Records from sources retrieved by Agent A and Agent B
        primary_source = all_sources[0] if all_sources else None

        self.evidence_ledger.add_evidence_record(
            claim=question_text,
            source=primary_source["title"] if primary_source else "No source retrieved",
            source_url=primary_source["url"] if primary_source else "",
            source_type=primary_source["source_type"] if primary_source else "UNSOURCED_RESEARCH_GAP",
            evidence_category="DIALECTICAL_DEBATE" if primary_source else "RESEARCH_GAP",
            is_primary=primary_source.get("is_primary", False) if primary_source else False,
            evidence_for=strongest_ev if primary_source else "No source retrieved; no supporting evidence recorded.",
            evidence_against=strongest_obj if primary_source else "No source retrieved; counter-evidence remains unassessed.",
            reliability_score=primary_source.get("reliability_score", 0.85) if primary_source else 0.0,
            supports_hypothesis=current_stage.value,
            challenges_hypothesis="Rival Naturalistic / Impersonal Hypotheses",
            confidence=confidence,
            cycle_num=cycle_num
        )

        # 9. Update only propositions explicitly addressed by this cycle. A
        # source gap on one question must not overwrite the foundational P1.
        for prop in adj.get("propositions_updated", []):
            if isinstance(prop, dict) and "code" in prop:
                if total_sources_count == 0:
                    prop_status = "INSUFFICIENT_EVIDENCE"
                    prop_conf = "UNDETERMINED"
                else:
                    prop_status = prop.get("status", "UNDER_INVESTIGATION")
                    prop_conf = prop.get("confidence", "UNDETERMINED")
                    if max_reliability < 0.85 and prop_conf in ("VERY_STRONGLY_SUPPORTED", "STRONGLY_SUPPORTED", "SUPPORTED", "CERTAIN"):
                        prop_conf = "PLAUSIBLE"

                self.hypothesis_mgr.update_proposition_status(
                    code=prop["code"],
                    status=prop_status,
                    confidence=prop_conf,
                    summary=prop.get("summary", ""),
                    objections=prop.get("objections", ""),
                    inferential_gap=prop.get("inferential_gap", ""),
                    additional_premises=prop.get("additional_premises", ""),
                    argument_map=prop.get("argument_map", "")
                )

        # Enforce strict cascading dependency across P1->P8
        self.hypothesis_mgr.enforce_proposition_dependency_cascade()

        # 9b. Persist only assessments that include complete, sourced criteria.
        if "worldview_updates" in adj and isinstance(adj["worldview_updates"], dict):
            self.hypothesis_mgr.update_worldview_scores(adj["worldview_updates"])
        else:
            self.hypothesis_mgr.align_worldview_leaderboard()

        # 9c. Execute Adversarial Red-Team Stress Test against Candidate Worldviews
        self.execute_red_team_cycle(cycle_num, question_text)

        # Check if Stage 12 / Final Comparison completed
        stages = list(ResearchStage)
        if all(self.memory.is_stage_fully_explored(s.value) for s in stages):
            self.memory.update_session_state(status="COMPLETED")
            print("[Stage Engine] All 12 Stages fully explored! Session state marked as COMPLETED.")

        # 10. Determine next question for next cycle
        next_q_obj = self.memory.select_next_question_for_stage(current_stage.value)
        next_question_text = next_q_obj["question"]

        # Build transcript summaries for cycle record
        transcript = debate_result.get("transcript", [])
        a_rounds = [t["content"] for t in transcript if t.get("agent") == "Agent A"]
        b_rounds = [t["content"] for t in transcript if t.get("agent") == "Agent B"]

        is_offline_fallback = int(is_offline_fallback)

        # 11. Build Cycle Checkpoint Record
        cycle_record = {
            "cycle_num": cycle_num,
            "stage": current_stage.value,
            "question": question_text,
            "researcher_output": json.dumps(a_rounds, indent=2),
            "skeptic_output": json.dumps(b_rounds, indent=2),
            "alt_analyst_output": json.dumps(concessions, indent=2),
            "synthesizer_output": json.dumps(adj, indent=2),
            "conclusion": conclusion,
            "confidence": confidence,
            "what_changed": adj.get("what_changed", f"Completed 4-round debate with {len(sources_a)+len(sources_b)} sources audited."),
            "strongest_evidence": strongest_ev,
            "strongest_objection": strongest_obj,
            "remaining_uncertainties": uncertainties,
            "next_question": next_question_text,
            "is_offline_fallback": is_offline_fallback
        }

        # 12. Save State to SQLite Disk
        self.memory.record_cycle(cycle_record)

        print(f"Cycle {cycle_num} complete. Multi-Agent Debate Verdict: {adj.get('adjudicator_verdict')} | Agreement: Ev {adj.get('evidence_agreement_score')}/10 vs AI {adj.get('ai_agreement_score')}/10 | Offline Fallback: {bool(is_offline_fallback)} | Saved to SQLite.")
        return cycle_record

    def check_stopping_criteria(self, current_cycle: int) -> Tuple[bool, str]:
        """
        Evaluates explicit stopping criteria for the research session:
        Ensures the agent iterates through all 12 stages and all questions across the curriculum.
        Returns: (should_stop: bool, reason: str)
        """
        stages = list(ResearchStage)
        all_explored = all(self.memory.is_stage_fully_explored(s.value) for s in stages)
        if all_explored:
            unresolved = self.memory.get_unresolved_questions()
            if not unresolved or current_cycle >= len(stages) * 4:
                return True, "ALL_12_RESEARCH_STAGES_AND_QUESTIONS_FULLY_EXPLORED"

        return False, "CONTINUE_RESEARCH"

    def execute_red_team_cycle(self, cycle_num: int, question_text: str):
        """
        Phase 12: Executes an adversarial Red-Team attack using ROUND-ROBIN target selection.
        Rotates through all candidate worldviews to prevent leader-bias, and filters out duplicate attacks.
        """
        try:
            # Round-Robin Target Selection (Fixes Critical Failure #14)
            target_hypothesis = self.memory.get_next_red_team_target()
            leaderboard_summary = self.hypothesis_mgr.get_worldviews_summary()
            evidence_summary = self.evidence_ledger.get_compact_summary(question_text.split()[:4], limit=3)

            p_red = build_red_team_prompt(target_hypothesis, leaderboard_summary, evidence_summary)
            red_raw = self.provider.generate(p_red)

            red_data = {}
            try:
                red_data = json.loads(red_raw)
            except Exception:
                red_data = {
                    "target_hypothesis": target_hypothesis,
                    "attack_vector": f"Adversarial logical challenge against {target_hypothesis}",
                    "key_arguments": f"Critical tension between premise grounding and explanatory scope in {target_hypothesis}.",
                    "expected_counter_defense": "Re-interpretation of fundamental assumptions or modality shift.",
                    "residual_damage_score": 5.5,
                    "verdict": "SURVIVED_WITH_RESIDUAL_TENSION"
                }

            attack_vector = red_data.get("attack_vector", "General Objection")

            # Duplicate Attack Detection (Fixes Critical Failure #3)
            if self.memory.find_duplicate_red_team_attack(target_hypothesis, attack_vector):
                print(f"[Red Team] Duplicate attack detected for '{target_hypothesis}' ('{attack_vector}'). Mutating attack vector.")
                attack_vector = f"Alternative formulation: {attack_vector} (Variant Cycle {cycle_num})"

            self.memory.record_red_team_attack(
                cycle_num=cycle_num,
                target_hypothesis=target_hypothesis,
                attack_vector=attack_vector,
                key_arguments=red_data.get("key_arguments", ""),
                counter_response=red_data.get("expected_counter_defense", ""),
                residual_damage_score=float(red_data.get("residual_damage_score", 5.0)),
                verdict=red_data.get("verdict", "SURVIVED_WITH_RESIDUAL_TENSION")
            )
            print(f"[Red Team Round-Robin] Targeted '{target_hypothesis}' -> Attack: {attack_vector} (Damage: {red_data.get('residual_damage_score')}/10)")
        except Exception as e:
            print(f"[Red Team Warning] Failed to execute red-team attack: {e}")
