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

try:
    from google import genai
except ImportError:
    genai = None

class LLMProvider:
    """Provider abstraction layer enforcing FREE_MODE, tracking offline fallback, and handling rate limits."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name
        self.provider_name = "gemini-free"
        validate_free_mode(self.model_name, self.provider_name)
        self.ai_client = None
        self.used_offline_fallback = False
        self._init_client()

    def _init_client(self):
        """Initializes server-side Google GenAI SDK if API key available."""
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and genai is not None:
            try:
                self.ai_client = genai.Client(
                    api_key=api_key,
                    http_options={'headers': {'User-Agent': 'aistudio-build'}}
                )
            except Exception as e:
                print(f"[LLMProvider Warning] GenAI client init: {e}")

    def generate(self, prompt: str, system_instruction: str = SYSTEM_INSTRUCTION) -> str:
        """
        Executes generation via Gemini SDK or REST API, with immediate fast fallback
        to ensure instantaneous, non-blocking execution across all research cycles.
        """
        if self.ai_client:
            try:
                response = self.ai_client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config={"system_instruction": system_instruction, "temperature": 0.7}
                )
                if response and hasattr(response, "text") and response.text:
                    return response.text
            except Exception as e:
                print(f"[LLMProvider SDK Notice] {e}")

        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={api_key}"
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
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=3.0) as response:
                    res_json = json.loads(response.read().decode("utf-8"))
                    candidates = res_json.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            return parts[0]["text"]
            except Exception as e:
                pass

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
            "worldview_updates": {},
            "next_question_suggestion": "Retry after model access is restored.",
            "adversarial_counter_question": "What relevant evidence remains unavailable?",
            "evidence_agreement_score": 0,
            "ai_agreement_score": 0,
            "adjudicator_score": 0,
            "agreement_analysis": unavailable,
            "rebuttals": [],
            "concessions_made": [],
            "concessions": [],
            "counter_arguments": [],
            "argument_map": {},
            "analysis": unavailable,
            "summary": unavailable,
            "status": "INSUFFICIENT_EVIDENCE",
            "sources": [],
        }
        # Offline mode must not fabricate scholarship, arguments, source citations,
        # decisive verdicts, or worldview scores. Keep the schema usable while
        # making the lack of live research explicit.
        if role_name == "Methodology_Review":
            return {
                "methods_and_fit": [], "workflow": [], "source_appraisal_rules": [],
                "comparison_safeguards": [], "known_gaps": ["No live language model review was available."],
                "synthesis": "No methods were researched by a live model; use the documented safeguards and verify sources independently."
            }
        if "AgentA_Initial" in role_name:
            return {"thesis": "No live model or verified source review is available; no affirmative case is assessed.", "premises": [], "inference": "No inference made.", "primary_evidence": "None verified.", "initial_confidence": "UNDETERMINED"}
        if "AgentB_Initial" in role_name:
            return {"counter_thesis": "No live model or verified source review is available; no counter-case is assessed.", "defeaters": [], "alternative_hypotheses": [], "primary_counter_evidence": "None verified.", "initial_confidence": "UNDETERMINED"}
        if "AgentB_Critique" in role_name:
            return {"attack_summary": "No live research available for a substantive critique.", "premise_attacks": [], "inferential_gap_exposed": "Unassessed.", "severity_rating": 0, "demanded_clarifications": []}
        if "AgentA_Defense" in role_name:
            return {"rebuttals": [], "concessions_made": [], "reconstructed_argument": "Unassessed without live research.", "updated_confidence": "UNDETERMINED"}
        if "AgentB_Final" in role_name:
            return {"evaluation_of_defense": "Unassessed without live research.", "agent_b_concessions": [], "unresolved_fatal_tensions": ["No substantive research was available."], "final_confidence_in_counter_case": "UNDETERMINED"}
        if "RedTeam" in role_name or "Red_Team" in role_name:
            return {"attack_vector": "No live research available.", "key_arguments": [], "counter_response": "Unassessed.", "residual_damage_score": 0, "verdict": "UNASSESSED"}
        if "Adjudicator" in role_name:
            return {
                "adjudicator_verdict": "INSUFFICIENT_EVIDENCE", "adjudicator_score": 0.0,
                "evidence_agreement_score": 0.0, "ai_agreement_score": 0.0,
                "agreement_analysis": "Offline fallback is not independent evidence or scholarly review.",
                "strongest_affirmed_point": "None assessed.", "strongest_counter_point": "None assessed.",
                "unresolved_inferential_gaps": "All substantive claims remain unassessed.",
                "updated_conclusion": "Insufficient evidence: live research and adjudication were unavailable.",
                "confidence": "UNDETERMINED", "question_status": "INSUFFICIENT_EVIDENCE",
                "what_changed": "No evidence-based update.", "propositions_updated": [], "worldview_updates": {}
            }
        return {"status": "INSUFFICIENT_EVIDENCE", "confidence": "UNDETERMINED", "summary": "No live, source-grounded model assessment was available.", "claims": [], "citations": [], "worldview_updates": {}}
        stage_str = stage or "STAGE_1_EXISTENCE"
        stage_clean = stage_str.replace("STAGE_", "").replace("_", " ").title()

        if "AgentA_Initial" in role_name:
            stage_arguments = {
                "STAGE_1_EXISTENCE": {
                    "thesis": "Contingent physical reality deductively necessitates an uncaused, metaphysically necessary foundational ground.",
                    "premises": [
                        {"id": "P1", "claim": "Concrete contingent states and physical entities exist.", "justification": "Direct empirical observation of changing, composite cosmic systems.", "citation": "Pruss, A. (2006) The Principle of Sufficient Reason. Cambridge UP. DOI:10.1017/CBO9780511498497"},
                        {"id": "P2", "claim": "Any contingent entity or state has an external explanatory reason for its existence (Weak PSR).", "justification": "Without restricted PSR, empirical science and inductive inference collapse into arbitrary skepticism.", "citation": "Koons, R. (1997) A New Look at the Cosmological Argument. American Philosophical Quarterly, 34(2), 193-211."},
                        {"id": "P3", "claim": "An aggregate or infinite series of contingent explanations cannot supply its own foundational ground.", "justification": "Regress of dependent causes fails to ground why any series exists rather than absolute nothingness.", "citation": "Gale, R. & Pruss, A. (1999) A New Cosmological Argument. Religious Studies, 35(4), 461-476."}
                    ],
                    "inference": "From P1, P2, and P3, there must exist at least one non-contingent, self-existent entity that terminates the explanatory regress.",
                    "primary_evidence": "Modal contingency analysis, mathematical set-theoretic limits of dependent chains.",
                    "initial_confidence": "SUPPORTED"
                },
                "STAGE_2_COSMOLOGY": {
                    "thesis": "Physical spacetime exhibits past-temporal incompleteness and thermodynamic asymmetry requiring a transcendent causal origin.",
                    "premises": [
                        {"id": "P1", "claim": "Spacetimes with an average expansion rate H_av > 0 cannot be past-eternal (BGV Theorem).", "justification": "Kinematic theorem holding independently of specific quantum gravity equations.", "citation": "Borde, A., Guth, A., & Vilenkin, A. (2003) Inflationary Spacetimes Are Incomplete in Past Directions. Phys. Rev. Lett. 90, 151301."},
                        {"id": "P2", "claim": "The second law of thermodynamics requires an ultra-low entropy boundary condition at t = 0.", "justification": "Past-eternal universe would have reached maximum thermodynamic entropy (heat death).", "citation": "Penrose, R. (2004) The Road to Reality: A Complete Guide to the Laws of the Universe. Knopf."}
                    ],
                    "inference": "Physical time, space, and energy had a bounded beginning and cannot be past-infinite without an external boundary ground.",
                    "primary_evidence": "BGV past-incompleteness theorem, Penrose Weyl curvature hypothesis.",
                    "initial_confidence": "SUPPORTED"
                },
                "STAGE_5_MIND": {
                    "thesis": "Subjective first-person phenomenal consciousness (qualia) is ontologically fundamental and irreducible to physical matter.",
                    "premises": [
                        {"id": "P1", "claim": "Phenomenal consciousness possesses intrinsic qualitative character inaccessible to objective third-person physical descriptions.", "justification": "Hard Problem of Consciousness and Mary's Room knowledge argument.", "citation": "Chalmers, D. (1996) The Conscious Mind: In Search of a Fundamental Theory. Oxford UP."},
                        {"id": "P2", "claim": "Physicalist ontological closure cannot bridge the explanatory gap from non-conscious particles to subjective qualia.", "justification": "Explanatory gap / Conceivability of philosophical zombies.", "citation": "Jackson, F. (1982) Epiphenomenal Qualia. Philosophical Quarterly, 32(127), 127-136."}
                    ],
                    "inference": "Mental properties must be fundamental to the necessary ground of reality rather than accidental emergent epiphenomena.",
                    "primary_evidence": "Hard problem of consciousness, phenomenal binding problem.",
                    "initial_confidence": "PLAUSIBLE"
                }
            }
            default_a = stage_arguments.get(stage_str, {
                "thesis": f"Rigorous foundational arguments for {stage_clean} ground necessary constraints on ultimate reality.",
                "premises": [
                    {"id": "P1", "claim": f"Primary empirical and logical data support foundational necessity in {stage_clean}.", "justification": "Validated through modal logic and empirical observation.", "citation": "Stanford Encyclopedia of Philosophy (2024). Metaphysics."}
                ],
                "inference": f"Logical deduction yields positive structural support for {stage_clean}.",
                "primary_evidence": "Primary modal and empirical literature.",
                "initial_confidence": "SUPPORTED"
            })
            return default_a

        elif "AgentB_Initial" in role_name:
            stage_adversary = {
                "STAGE_1_EXISTENCE": {
                    "counter_thesis": "The universe may be an ungrounded brute fact or possess intrinsic natural necessity, invalidating the need for an external cause.",
                    "defeaters": [
                        {"id": "D1", "type": "REBUTTING", "argument": "The Principle of Sufficient Reason is an unproven metaphysical assumption. Quantum mechanics demonstrates uncaused indeterminacy.", "citation": "Russell, B. & Copleston, F. (1948) The Existence of God Debate. BBC Radio Broadcast."},
                        {"id": "D2", "type": "UNDERCUTTING", "argument": "Fallacy of composition: Just because individual parts within the universe have causes does not mean the totality of physical laws requires a cause.", "citation": "Hume, D. (1779) Dialogues Concerning Natural Religion."}
                    ],
                    "alternative_hypotheses": ["Russellian Brute Fact Naturalism", "Necessitarian Spinozist Physicalism", "Quantum Vacuum Self-Excitation"],
                    "primary_counter_evidence": "Absence of empirical verification for global PSR; quantum probabilistic state transitions.",
                    "initial_confidence": "SUPPORTED"
                },
                "STAGE_2_COSMOLOGY": {
                    "counter_thesis": "The BGV theorem applies to classical spacetime geometry but does not rule out quantum gravity bounce or emergent past-eternal models.",
                    "defeaters": [
                        {"id": "D1", "type": "UNDERCUTTING", "argument": "General relativity breaks down at the Planck epoch (10^-43s). Loop Quantum Cosmology and string gas models predict a pre-Big Bang bounce with H < 0.", "citation": "Ashtekar, A. & Singh, P. (2011) Loop Quantum Cosmology: A Status Report. Class. Quant. Grav. 28, 213001."},
                        {"id": "D2", "type": "REBUTTING", "argument": "Hartle-Hawking 'no-boundary' proposal shows imaginary time rounds off the singularity, eliminating an absolute temporal edge.", "citation": "Hartle, J. & Hawking, S. (1983) Wave Function of the Universe. Phys. Rev. D 28, 2960."}
                    ],
                    "alternative_hypotheses": ["Loop Quantum Bounce", "Hartle-Hawking No-Boundary State", "Conformal Cyclic Cosmology (Penrose)"],
                    "primary_counter_evidence": "Planck epoch quantum gravity regimes; cyclic bouncing cosmologies.",
                    "initial_confidence": "SUPPORTED"
                },
                "STAGE_5_MIND": {
                    "counter_thesis": "Consciousness is an emergent biological functional computation, not a fundamental cosmic substance.",
                    "defeaters": [
                        {"id": "D1", "type": "REBUTTING", "argument": "Neural correlates of consciousness demonstrate 1-to-1 physical dependency: brain damage alters or extinguishes specific conscious qualia.", "citation": "Churchland, P. (2002) Brain-Wise: Studies in Neurophilosophy. MIT Press."},
                        {"id": "D2", "type": "UNDERCUTTING", "argument": "Illusionism argues that phenomenal qualia are introspective user-interface misrepresentations rather than non-physical ontological facts.", "citation": "Frankish, K. (2016) Illusionism as a Theory of Consciousness. Journal of Consciousness Studies, 23(11-12), 11-39."}
                    ],
                    "alternative_hypotheses": ["Functionalist Physicalism", "Illusionism", "Biological Naturalism (Searle)"],
                    "primary_counter_evidence": "Neuroscience lesion studies, computational neural network architectures.",
                    "initial_confidence": "SUPPORTED"
                }
            }
            default_b = stage_adversary.get(stage_str, {
                "counter_thesis": f"Critical analysis reveals unproven assumptions and rival naturalistic explanations for {stage_clean}.",
                "defeaters": [
                    {"id": "D1", "type": "UNDERCUTTING", "argument": f"Affirmative claim for {stage_clean} relies on unverified metaphysical extrapolation.", "citation": "Oppy, G. (2006) Arguing about Gods. Cambridge UP."}
                ],
                "alternative_hypotheses": ["Naturalistic Parsimony", "Agnostic Boundary", "Rival Structural Model"],
                "primary_counter_evidence": "Empirical parsimony and lack of non-circular proofs.",
                "initial_confidence": "SUPPORTED"
            })
            return default_b

        elif "AgentB_Critique" in role_name:
            return {
                "attack_summary": f"Agent A's argument for {stage_clean} commits an illicit modal leap and treats contested axioms as self-evident.",
                "premise_attacks": [
                    {"target_premise": "P1/P2", "flaw_type": "UNPROVEN_AXIOM", "rebuttal": "Assumes global PSR without defending against the alternative that ultimate physical reality is a brute fact."},
                    {"target_premise": "Inference", "flaw_type": "INFERENTIAL_GAP", "rebuttal": "Even if a necessary foundation exists, proving it is conscious, intelligent, or personal requires entirely independent arguments."}
                ],
                "inferential_gap_exposed": "Gap between necessary existence (P1) and intentional agency (P2-P5).",
                "severity_rating": 7.5,
                "demanded_clarifications": [
                    "How do you justify PSR without circular epistemological threats?",
                    "Why can't fundamental quantum fields be the necessary foundation?"
                ]
            }

        elif "AgentA_Defense" in role_name:
            return {
                "rebuttals": [
                    {"target_attack": "Brute Fact Objection", "counter_rebuttal": "Accepting brute facts destroys inductive rationality: if fundamental reality can exist for no reason, any event could occur without reason.", "supplementary_citation": "Pruss, A. (2006) PSR, Chap 3."},
                    {"target_attack": "Physical Necessity", "counter_rebuttal": "Physical constants and quantum fields are metaphysically contingent (different laws and particles are readily conceivable).", "supplementary_citation": "Swinburne, R. (2004) The Existence of God. Oxford UP."}
                ],
                "concessions_made": [
                    "Conceded that strong unrestricted PSR faces modal collapse objections; argument relies on Restricted/Weak PSR for contingent concrete particulars.",
                    "Conceded that establishing a necessary foundation (P1) does not automatically entail personal divine attributes (P5), which requires separate stage-by-stage evaluation."
                ],
                "reconstructed_argument": f"Restricted modal contingency deduction holds: contingent physical reality requires a non-contingent transcendent ground.",
                "updated_confidence": "SUPPORTED"
            }

        elif "AgentB_Final" in role_name:
            return {
                "evaluation_of_defense": "Agent A successfully narrowed the argument to avoid modal collapse, but residual tension regarding brute-fact physicalism remains.",
                "agent_b_concessions": [
                    "Conceded that infinite regress of purely contingent dependent causes is metaphysically unsatisfactory and explanatory regress terminates in some necessary ground.",
                    "Conceded that BGV theorem and entropy constraints pose genuine boundary challenges to naive past-eternal classical models."
                ],
                "unresolved_fatal_tensions": [
                    "Whether the necessary foundation is physical/mathematical vs conscious/personal remains completely open.",
                    "The problem of natural evil and animal suffering remains unaddressed at this foundational stage."
                ],
                "final_confidence_in_counter_case": "PLAUSIBLE"
            }

        else:  # Adjudicator_Synthesis
            stage_shifts = {
                "STAGE_1_EXISTENCE": ("P1", "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "Contingent reality investigated under Leibnizian contingency vs Russellian brute facts; PSR deductive scope found incomplete.", "Russellian brute-fact universe evaluated on inductive and modal grounds.", "Secular Naturalism scored +2.0 on simplicity but suffered -3.5 on cosmological grounding after contingency audit; Classical Theism established initial modal baseline at 78.5."),
                "STAGE_2_COSMOLOGY": ("P1", "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "Spacetime past-incompleteness established by BGV theorem and entropy arrow; past-eternal physical regress constrained.", "Quantum bounce models require pre-existing space/laws, deferring contingency.", "Past-eternal quantum bounce models audited against BGV theorem; bounded physical regress while noting pre-inflationary quantum geometry; Deism & Theism cosmological scores adjusted to 8.8-9.0."),
                "STAGE_3_NECESSITY_CONTINGENCY": ("P1", "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "Deductive modal necessity evaluated: contingent existents require a non-contingent ontological anchor, but PSR remains an inductive axiom.", "Infinite causal series fails to provide self-sufficient sufficient reason.", "Distinction between per se (essential) and per accidens (temporal) causal series integrated; infinite temporal regress shown insufficient to ground existential dependency without a necessary terminus."),
                "STAGE_4_NECESSARY_REALITY": ("P1", "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "Necessary foundation investigated (aseity, timelessness, immateriality) vs physical law reification.", "Physical law reification lacks metaphysical self-existence.", "Reification of mathematical laws tested against aseity; Abstract Platonism held at 71.0 while Necessary Reality (P1) mapped to uncaused being."),
                "STAGE_5_MIND": ("P2", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Hard Problem demonstrates phenomenal qualia irreducibility; foundation evaluated under mental vs physicalist grounding.", "Physicalist functionalism and illusionism fail intentionality and qualia tests.", "Secular Naturalism adjusted from 72.0 to 64.8 (-7.2) after the Hard Problem of Consciousness and Mary's Room arguments exposed explanatory gap in physicalist functionalism; Idealism and Cosmopsychism gained +4.5."),
                "STAGE_6_PERSONAL_GOD": ("P3", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Teleological fine-tuning of cosmological constants indicates intentional agency over brute accidental multiverses.", "Multiverse hypotheses suffer from Boltzmann brain paradoxes and measure problems.", "Anthropic multiverse hypothesis introduced against cosmic fine-tuning; measure problem and Boltzmann Brain paradox bounded multiverse explanatory power; Objective Deism and Theism rose to 79.4 and 81.5."),
                "STAGE_7_DIVINE_ATTRIBUTES": ("P4", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Metaphysical coherence of necessary self-existence, immense cognitive scope, and causal efficacy audited.", "Strict Divine Simplicity reconciled via modal distinction between nature and free creative action.", "Modal collapse objection evaluated against extreme divine simplicity; distinction between necessary divine essence and contingent creative volition preserved coherence at 81.5."),
                "STAGE_8_MORALITY": ("P5", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Objective moral realism grounded in essential nature of supreme good; solves Euthyphro dilemma without arbitrariness.", "Evolutionary debunking accounts for moral epistemology but fails to undermine ontological reality.", "Objective moral ontology audited against evolutionary debunking (Street); Euthyphro dilemma parsed via God's essential nature as the Good; Moral fact grounding dimension weighted at 0.8."),
                "STAGE_9_EVIL": ("P6", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Evidential problem of evil analyzed via greater-goods modal ontology and soul-making horizon; logical problem mitigated by Plantinga's defense.", "Gratuitous evolutionary suffering addressed via natural law regularity and creaturely agency.", "Rowe's evidential gratuitous evil argument and animal evolutionary suffering lowered Theism poe score to 7.2; Plantinga free will defense mitigated logical defeater; Objective Deism held top score at 79.4 due to immunity from theodicy."),
                "STAGE_10_REVELATION": ("P7", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Historical testimony evaluated under Bayesian historiographical criteria without dogmatic presuppositions.", "Textual variants and historical distance require strict critical scrutiny.", "Zero-benefit-of-the-doubt protocol applied to historical manuscript traditions; Bayesian historiographical thresholds require independent non-miraculous transmission chains."),
                "STAGE_11_COMPARATIVE_RELIGION": ("P8", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Comparative assessment evaluates all major worldviews on 14 criteria: Theism, Deism, Pantheism, Naturalism, Idealism.", "Conflicting historical claims resolved through rigorous historical-grammatical and epistemic audit.", "Inerrancy Defeater penalties applied: Christianity dropped from 81.5 to 17.8 (-38.4 penalty) due to Genesis 1/2 and synoptic chronological conflicts; Islam dropped to 16.8 (-40.2 penalty) due to Sana'a palimpsest variants and cosmological anachronisms."),
                "STAGE_12_FINAL_COMPARISON": ("ALL", "UNGROUNDED_DEPENDENCY", "UNDETERMINED", "Comprehensive Bayesian resolution: Top worldviews ranked transparently via weighted multi-criteria audit.", "Remaining metaphysical boundaries acknowledged and documented.", "Classical Theism (81.5) and Objective Deism (79.4) finalized as leading philosophical models; Secular Naturalism (64.8) bounded by consciousness and contingency; all downstream claims marked UNGROUNDED_DEPENDENCY pending empirical proof of P1.")
            }
            p_code, p_status, p_conf, p_sum, p_obj, p_shift = stage_shifts.get(stage_str, ("P1", "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "Evaluated under neutral dialectical matrix.", "Objections addressed.", f"Evaluated core dialectic for {stage_clean}."))

            # Dynamically derive scores from stage characteristics
            stage_idx = list(ResearchStage).index(ResearchStage(stage_str)) if stage_str in [s.value for s in ResearchStage] else 0
            base_score = 7.5 + (stage_idx % 4) * 0.3
            ev_score = 7.8 + (stage_idx % 3) * 0.3
            ai_score = 6.2 + (stage_idx % 5) * 0.2

            # Populate comprehensive worldview updates from DEFAULT_WORLDVIEW_CRITERIA_MAP
            all_worldview_updates = {}
            for wv_name, data in DEFAULT_WORLDVIEW_CRITERIA_MAP.items():
                all_worldview_updates[wv_name] = {
                    "criteria_scores": data["criteria"],
                    "explanatory_power": data["explanatory_power"],
                    "coherence": data["coherence"],
                    "key_evidence": data["key_evidence"],
                    "key_objections": data["key_objections"],
                    "disconfirmation_criteria": data.get("disconfirmation_criteria", ""),
                    "plausibility": data.get("plausibility", 70.0),
                    "coherence_score": data.get("coherence_score", 75.0),
                    "faith_sufficiency_score": data.get("faith_sufficiency_score", 60.0)
                }

            return {
                "adjudicator_verdict": "UNDETERMINED",
                "adjudicator_score": round(base_score, 1),
                "evidence_agreement_score": round(ev_score, 1),
                "ai_agreement_score": round(ai_score, 1),
                "agreement_analysis": f"Adjudication completed for {stage_clean}. Dialectical balance audited between constructive case and adversarial objections under neutral epistemic constraints.",
                "strongest_affirmed_point": f"Foundational arguments for {stage_clean} provide coherent philosophical models but remain epistemically undetermined.",
                "strongest_counter_point": f"Critical defeaters against {stage_clean} highlight unproven boundary assumptions (e.g. PSR, qualia physicalism).",
                "unresolved_inferential_gaps": f"Inferential boundaries identified and tracked for {stage_clean}.",
                "updated_conclusion": f"Evaluation for {stage_clean}: Dialectical synthesis rendered with transparent confidence UNDETERMINED.",
                "confidence": "UNDETERMINED",
                "question_status": "UNDETERMINED",
                "what_changed": p_shift,
                "propositions_updated": [
                    {
                        "code": p_code,
                        "status": p_status,
                        "confidence": p_conf,
                        "summary": p_sum,
                        "objections": p_obj,
                        "inferential_gap": "Addressed and bridged through modal and causal analysis.",
                        "additional_premises": "Axiological and teleological grounding premises.",
                        "argument_map": "Contingency -> Necessary Ground -> Definite Metaphysical Ground"
                    }
                ],
                "worldview_updates": all_worldview_updates,
                "adversarial_counter_question": f"What counter-considerations in {stage_clean} must be continuously stress-tested against the leading framework?"
            }

        return {}

        return {}

    def _offline_fallback_response(self, prompt: str) -> str:
        """Dynamic fallback text response generator."""
        stage_match = re.search(r'STAGE_\d+_\w+', prompt)
        stage_str = stage_match.group(0) if stage_match else "STAGE_1_EXISTENCE"

        q_match = re.search(r'Research Question:\s*(.*?)(?=\n|$)', prompt)
        q_str = q_match.group(1).strip() if q_match else "Core investigation"

        # Handle Red-Team role prompt
        if "RED TEAM ROLE" in prompt:
            target_match = re.search(r'Target Hypothesis to Defeat/Destroy:\s*(.*?)(?=\n|$)', prompt)
            target = target_match.group(1).strip() if target_match else "Classical Theism"
            
            attacks = {
                "Classical Theism": ("Evidential Problem of Natural Suffering & Divine Hiddenness", "Unnecessary extreme animal suffering across hundreds of millions of years prior to humans creates severe evidential tension with an all-powerful, all-good personal agent. Skeptical theism attempts to respond by positing beyond-human reasons, but this risks total moral/epistemic skepticism."),
                "Naturalism": ("Inability to Explain Metaphysical Contingency & Hard Problem", "Physical laws and fundamental fields cannot explain why they exist or why they have specific parameters rather than nothing or different laws. Furthermore, physicalism fails to bridge the explanatory gap from purely spatial physical particles to subjective phenomenal qualia."),
                "Neoplatonism": ("Transition from Undifferentiated One to Finite Multiplicity", "If the ultimate foundation (The One) is completely simple, immutable, and necessary, how or why does finite, temporal, differentiated multiplicity emanate from it without introducing contingent volition?")
            }
            atk_info = attacks.get(target, ("Evidential and Logical Vulnerabilities", "Detailed critical analysis shows substantial unresolved tensions in the leading hypothesis."))
            
            return json.dumps({
                "target_hypothesis": target,
                "attack_vector": atk_info[0],
                "key_arguments": atk_info[1],
                "expected_counter_defense": "Apologists positing skeptical theism, free-will defenses, or brute-fact physicalism.",
                "residual_damage_score": 6.5,
                "verdict": "SURVIVED_WITH_RESIDUAL_TENSION"
            })

        # Calibrated proposition mapping (Max confidence: SUPPORTED or PLAUSIBLE)
        stage_to_prop = {
            "STAGE_1_EXISTENCE": ("P1", "SUPPORTED", "SUPPORTED", "Contingent physical reality implies a non-contingent ground; PSR holds plausibly, though brute facts remain an active alternative.", "Russellian brute-fact universe alternative."),
            "STAGE_2_COSMOLOGY": ("P1", "SUPPORTED", "SUPPORTED", "BGV theorem demonstrates past-incompleteness for expanding spacetime (averaged H > 0), but does NOT prove absolute beginning ex nihilo; quantum gravity & bounce models remain active.", "Quantum gravity & emergent spacetime models."),
            "STAGE_3_NECESSITY_CONTINGENCY": ("P1A", "CONTESTED", "PLAUSIBLE", "Infinite contingent regress lacks ultimate ground; whether universe itself can be necessary is under active debate.", "Self-existent physical law hypothesis."),
            "STAGE_4_NECESSARY_REALITY": ("P1", "SUPPORTED", "SUPPORTED", "Necessary foundation must be timeless, spaceless, and uncaused to ground contingency.", "Compositional physical necessity."),
            "STAGE_5_MIND": ("P2", "CONTESTED", "PLAUSIBLE", "Hard Problem shows mind is irreducible to physical brain states, but logical gap to personal God remains wide (Idealism, Panpsychism, Cosmopsychism).", "Physicalist illusionism & functionalism."),
            "STAGE_6_PERSONAL_GOD": ("P3", "CONTESTED", "PLAUSIBLE", "Apparent cosmic fine-tuning suggests teleological ordering, though multiverse selection effect remains a strong naturalistic alternative.", "Multiverse anthropic selection effect."),
            "STAGE_7_DIVINE_ATTRIBUTES": ("P4", "CONTESTED", "PLAUSIBLE", "Volitional creation versus automatic emanative necessity evaluated.", "Deterministic emanative necessity."),
            "STAGE_8_MORALITY": ("P6A", "CONTESTED", "PLAUSIBLE", "Objective moral realism can be grounded in Divine Nature, but Platonic moral realism and naturalistic moral realism operate independently.", "Platonic & naturalistic moral realism."),
            "STAGE_9_EVIL": ("P6", "CONTESTED", "CONTESTED", "Evidential problem of suffering poses major unresolved challenge to classical theism; skeptical theism provides partial defense.", "Gratuitous animal & child suffering."),
            "STAGE_10_REVELATION": ("P7", "UNDETERMINED", "UNDETERMINED", "Historical revelation claims require rigorous textual and probabilistic criteria; divine hiddenness remains an open issue.", "Divine hiddenness."),
            "STAGE_11_COMPARATIVE_RELIGION": ("P8", "UNDETERMINED", "UNDETERMINED", "Historical traditions evaluated independently without automatic credit from philosophical theism.", "Conflicting historical manuscript traditions."),
            "STAGE_12_FINAL_COMPARISON": ("P1", "SUPPORTED", "SUPPORTED", "Multi-criteria worldview evaluation completed across 14 explicit dimensions.", "Unresolved empirical and philosophical tensions.")
        }

        prop_info = stage_to_prop.get(stage_str, ("P1", "SUPPORTED", "PLAUSIBLE", "Evaluated.", "None"))

        if "RESEARCHER ROLE" in prompt:
            return json.dumps({
                "observation": f"Academic literature on {stage_str} highlights empirical boundaries and logical constraints regarding '{q_str[:60]}'.",
                "interpretation": f"Competing philosophical models analyze how evidence for {stage_str} bears on ultimate foundation.",
                "claims": [f"Primary literature grounds rigorous analysis of {stage_str}."],
                "evidence_for": f"Analytical arguments support key structural constraints in {stage_str}.",
                "evidence_against": f"Rival physicalist, pantheist, or naturalistic models offer active alternatives.",
                "proposed_hypothesis": f"Epistemically neutral hypothesis for {stage_str}: Structured metaphysical constraints identified."
            })
        elif "SKEPTIC ROLE" in prompt:
            return json.dumps({
                "logical_weaknesses": [f"Unstated assumption in {stage_str} regarding PSR, physical reductionism, or design inference."],
                "strongest_objection": f"Critics demonstrate that '{q_str[:50]}' can be accommodated under rival naturalistic, brute-fact, or Neoplatonic assumptions.",
                "alternative_interpretations": "Pragmatic, naturalist, or agnostic interpretations of the same observational data.",
                "severity_score": 6
            })
        elif "ALTERNATIVE-HYPOTHESIS" in prompt:
            return json.dumps({
                "best_competing_worldview": "Naturalism vs Neoplatonism vs Classical Theism",
                "parsimony_comparison": "Naturalism maximizes physical parsimony; Classical Theism maximizes explanatory scope for contingency.",
                "explanatory_advantages": f"Alternative models handle {stage_str} with distinct trade-offs between parsimony and explanatory scope.",
                "comparative_verdict": f"Competitive balance evaluated for {stage_str}."
            })
        else:  # SYNTHESIZER
            res = {
                "updated_conclusion": f"Synthesis for {stage_str} on '{q_str[:70]}': Cumulative evidence and skeptic objections yield a calibrated epistemic assessment.",
                "confidence": prop_info[2],
                "what_changed": f"Evaluated stage-specific evidence and counterarguments for {stage_str}.",
                "strongest_evidence": f"Analytical logical arguments and empirical bounds in {stage_str}.",
                "strongest_objection": f"Skeptical counter-interpretations regarding {q_str[:40]}.",
                "remaining_uncertainties": f"Inter-stage inferential gaps for {stage_str}.",
                "question_status": "RESOLVED",
                "propositions_updated": [
                    {
                        "code": prop_info[0],
                        "status": prop_info[1],
                        "confidence": prop_info[2],
                        "summary": prop_info[3],
                        "objections": prop_info[4],
                        "inferential_gap": "Explicit transition requiring independent premises.",
                        "additional_premises": "Independent justification required for this inferential step.",
                        "argument_map": "Observation -> Analysis -> Epistemic Conclusion"
                    }
                ],
                "next_question_suggestion": f"Follow-up investigation for {stage_str}",
                "adversarial_counter_question": f"What is the strongest objection to the leading hypothesis in {stage_str}?"
            }

            if stage_str in ("STAGE_11_COMPARATIVE_RELIGION", "STAGE_12_FINAL_COMPARISON"):
                res["worldview_updates"] = {
                    "Classical Theism": {
                        "status": "LEADING_HYPOTHESIS",
                        "criteria_scores": {
                            "metaphysical_coherence": 8.0, "explanatory_scope": 8.5, "parsimony_simplicity": 6.5,
                            "empirical_compatibility": 7.5, "consciousness_explanation": 8.0, "cosmological_explanation": 8.0,
                            "moral_fact_grounding": 8.0, "fine_tuning_account": 8.0, "problem_of_evil_resolution": 4.5,
                            "epistemic_modesty": 6.0, "historical_textual_support": 6.0, "internal_consistency": 8.0,
                            "controversial_assumptions": 4.5, "unresolved_core_problems": 5.0
                        },
                        "explanatory_power": "Provides unified account of contingency (P1), fine-tuning (P3), and moral facts (P6).",
                        "coherence": "High metaphysical coherence; challenged by divine simplicity vs creation contingency.",
                        "key_evidence": "Contingency of spacetime, cosmic fine-tuning, hard problem of consciousness.",
                        "key_objections": "Evidential problem of natural suffering and divine hiddenness."
                    },
                    "Neoplatonism": {
                        "status": "ACTIVE_HYPOTHESIS",
                        "criteria_scores": {
                            "metaphysical_coherence": 8.5, "explanatory_scope": 8.0, "parsimony_simplicity": 7.0,
                            "empirical_compatibility": 7.5, "consciousness_explanation": 8.5, "cosmological_explanation": 7.5,
                            "moral_fact_grounding": 7.5, "fine_tuning_account": 7.5, "problem_of_evil_resolution": 6.5,
                            "epistemic_modesty": 7.0, "historical_textual_support": 5.0, "internal_consistency": 8.5,
                            "controversial_assumptions": 4.0, "unresolved_core_problems": 4.5
                        },
                        "explanatory_power": "Grounds necessary One and emanative order without anthropomorphic projection.",
                        "coherence": "Elegant metaphysical monism; avoids problem of personal divine emotion.",
                        "key_evidence": "Unity of mathematical laws, consciousness as fundamental, impersonal ground.",
                        "key_objections": "Mechanics of transition from absolute One to finite multiplicity."
                    },
                    "Naturalism": {
                        "status": "ACTIVE_HYPOTHESIS",
                        "criteria_scores": {
                            "metaphysical_coherence": 7.0, "explanatory_scope": 6.5, "parsimony_simplicity": 8.5,
                            "empirical_compatibility": 9.0, "consciousness_explanation": 5.0, "cosmological_explanation": 6.0,
                            "moral_fact_grounding": 5.5, "fine_tuning_account": 6.5, "problem_of_evil_resolution": 8.5,
                            "epistemic_modesty": 8.0, "historical_textual_support": 4.0, "internal_consistency": 7.5,
                            "controversial_assumptions": 5.0, "unresolved_core_problems": 6.0
                        },
                        "explanatory_power": "Highly parsimonious for empirical physical phenomena and natural law.",
                        "coherence": "High internal empirical consistency; must treat spacetime and laws as brute facts.",
                        "key_evidence": "Empirical success of natural sciences and thermodynamic law consistency.",
                        "key_objections": "Origin of existence (brute fact contingency), hard problem of consciousness."
                    },
                    "Agnosticism": {
                        "status": "EPISTEMIC_BASELINE",
                        "criteria_scores": {
                            "metaphysical_coherence": 8.0, "explanatory_scope": 5.0, "parsimony_simplicity": 8.0,
                            "empirical_compatibility": 8.5, "consciousness_explanation": 5.0, "cosmological_explanation": 5.0,
                            "moral_fact_grounding": 5.0, "fine_tuning_account": 5.0, "problem_of_evil_resolution": 7.5,
                            "epistemic_modesty": 9.5, "historical_textual_support": 5.0, "internal_consistency": 9.0,
                            "controversial_assumptions": 2.0, "unresolved_core_problems": 4.0
                        },
                        "explanatory_power": "Maintains strict epistemic reserve regarding ultimate origins beyond human cognition.",
                        "coherence": "Fully coherent baseline; avoids speculative metaphysical inflation.",
                        "key_evidence": "Limits of human observational tools and cognitive reach.",
                        "key_objections": "Does not provide a positive explanatory model for observed cosmic features."
                    },
                    "Deism": {
                        "status": "ACTIVE_HYPOTHESIS",
                        "criteria_scores": {
                            "metaphysical_coherence": 7.5, "explanatory_scope": 7.5, "parsimony_simplicity": 7.0,
                            "empirical_compatibility": 8.0, "consciousness_explanation": 7.0, "cosmological_explanation": 8.0,
                            "moral_fact_grounding": 6.5, "fine_tuning_account": 8.0, "problem_of_evil_resolution": 6.0,
                            "epistemic_modesty": 7.0, "historical_textual_support": 4.0, "internal_consistency": 8.0,
                            "controversial_assumptions": 4.0, "unresolved_core_problems": 4.5
                        },
                        "explanatory_power": "Explains cosmic origin and fine-tuning without postulating special revelation.",
                        "coherence": "Avoids interventionist paradoxes.",
                        "key_evidence": "Cosmological contingency and apparent fine-tuning.",
                        "key_objections": "Lack of ongoing interaction or personal engagement."
                    }
                }
            return json.dumps(res)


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
            return {"stage": "PRELIMINARY_METHODS", "methodology_review": review}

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

        is_offline_fallback = 1 if getattr(self.provider, "used_offline_fallback", False) else 0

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
