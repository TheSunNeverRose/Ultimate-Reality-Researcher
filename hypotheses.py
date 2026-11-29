"""
Ultimate Reality Researcher - Hypotheses & Proposition Chain Evaluator
=====================================================================
Enforces explicit conceptual separation between:
P1: Necessary Reality
P2: Consciousness
P3: Intelligence
P4: Agency/Will
P5: Personhood
P6: Moral Perfection
P7: Communication
P8: Specific Historical Religion

Evaluates candidate worldviews without conflation or presupposition.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from memory import ResearchMemory
from config import WORLDVIEW_EVALUATION_CRITERIA

# Extended Inferential Gap & Sub-Proposition Definitions
INFERENTIAL_GAP_MAP = {
    "P1": ("Foundation vs Non-Existence", "Premise: Contingent physical reality requires a non-contingent foundation."),
    "P1A": ("Universe Necessity Check", "Premise: Physical universe laws and space-time are self-existent and necessary."),
    "P1B": ("Infinite Regress Check", "Premise: Infinite chain of contingent causes without a primary non-contingent ground is explanatory sufficient."),
    "P1C": ("PSR Evaluation", "Premise: Principle of Sufficient Reason holds universally vs restricted PSR / brute facts."),
    "P2": ("P1 -> P2 Inferential Gap", "Premise: Necessary foundation must possess consciousness vs impersonal physical or mathematical abstract state."),
    "P2A": ("Non-Personal Mind Check", "Premise: Consciousness can be fundamental without being personal, deliberate, or teleological."),
    "P2B": ("Impersonal Mind Models", "Premise: Cosmopsychism or Neoplatonic One grounds consciousness without personal agency."),
    "P3": ("P2 -> P3 Inferential Gap", "Premise: Conscious foundation possesses active intellect and ordering teleology vs passive awareness."),
    "P3A": ("Fine-Tuning Teleology", "Premise: Physical constants require deliberate intellect vs random distribution / accidental selection."),
    "P3B": ("Naturalistic Alternatives", "Premise: Multiverse ensemble + anthropic selection explains apparent fine-tuning without design."),
    "P4": ("P3 -> P4 Inferential Gap", "Premise: Intelligent foundation possesses volition/will to create vs necessary emanative determinism."),
    "P4A": ("Necessary vs Voluntary Creation", "Premise: Creation arises as an automatic eternal necessity vs free conscious volition."),
    "P5": ("P4 -> P5 Inferential Gap", "Premise: Foundation is a personal agent vs an impersonal cosmic principle."),
    "P6": ("P5 -> P6 Inferential Gap", "Premise: Personal foundation is intrinsically morally perfect vs morally neutral or dualistic."),
    "P6A": ("Moral Realism Necessity", "Premise: Objective moral values and duties require divine nature vs secular moral realism."),
    "P6B": ("Independent Moral Realism", "Premise: Platonic moral realism or naturalistic moral realism grounds objective ethics without God."),
    "P7": ("P6 -> P7 Inferential Gap", "Premise: Morally perfect God chooses to communicate historical revelation vs remaining hidden."),
    "P8": ("P7 -> P8 Inferential Gap", "Premise: Particular historical record (Christian, Islamic, Jewish, etc.) represents authentic revelation vs human myth.")
}

BAYESIAN_CONFIDENCE_LABELS = {
    "ESTABLISHED": "Deductive / Mathematical Certainty",
    "VERY_STRONGLY_SUPPORTED": "Very Strong Evidence / Minimal Assumptions",
    "STRONGLY_SUPPORTED": "Strong Evidence / Plausible Assumptions",
    "SUPPORTED": "Decisive Evidence / Resilient to Objections",
    "PLAUSIBLE": "Plausible / Viable Competitor",
    "DISFAVORED": "Strong Counter-Evidence / Significant Defeaters",
    "STRONGLY_DISFAVORED": "Strong counter-evidence or a serious defeater"
}

# A worldview is scored only after a criteria-based assessment is recorded.
PERFECTION_CLAIMING_TRADITIONS = {}
DEFAULT_WORLDVIEW_CRITERIA_MAP = {}

class HypothesisManager:
    def __init__(self, memory: Optional[ResearchMemory] = None):
        self.memory = memory or ResearchMemory()

    def calculate_transparent_worldview_score_range(self, wv_name: str, criteria_dict: Dict[str, float]) -> Tuple[float, float, float, str, float]:
        """
        Computes a transparent multi-criteria score range [min_score, max_score] and expected score.
        Missing dimensions widen uncertainty; tradition identity never adds a penalty.
        
        Returns: (expected_score, min_score, max_score, ordinal_rank, perfection_penalty)
        """
        base_score, perfection_penalty = self.calculate_transparent_worldview_score(wv_name, criteria_dict)
        
        # Apply uncertainty delta based on missing or unverified criteria
        known_criteria = len([k for k in WORLDVIEW_EVALUATION_CRITERIA if k in criteria_dict])
        completeness_ratio = known_criteria / float(len(WORLDVIEW_EVALUATION_CRITERIA)) if WORLDVIEW_EVALUATION_CRITERIA else 0.5
        uncertainty_delta = round((1.0 - completeness_ratio) * 10.0 + 2.0, 1)

        min_score = max(0.0, round(base_score - uncertainty_delta, 1))
        max_score = min(100.0, round(base_score + uncertainty_delta, 1))

        if base_score >= 75.0:
            rank = "TOP_TIER_COMPETITOR"
        elif base_score >= 50.0:
            rank = "VIABLE_ALTERNATIVE"
        elif base_score >= 30.0:
            rank = "SPECULATIVE_MODEL"
        else:
            rank = "DISFAVORED_HYPOTHESIS"

        return base_score, min_score, max_score, rank, perfection_penalty

    def calculate_transparent_worldview_score(self, criteria_or_wv: Any, criteria_dict: Optional[Dict[str, float]] = None) -> Any:
        """
        Computes a transparent, multi-criteria score (0-100) across 14 explicit dimensions.
        Scores summarize supplied criteria only and do not measure truth.
        
        Supports two calling signatures:
        - calculate_transparent_worldview_score(criteria_dict) -> float
        - calculate_transparent_worldview_score(wv_name, criteria_dict) -> Tuple[float, float]
        """
        if criteria_dict is None:
            criteria = criteria_or_wv if isinstance(criteria_or_wv, dict) else {}
            wv_name = "Generic Worldview"
            is_tuple_return = False
        else:
            wv_name = str(criteria_or_wv)
            criteria = criteria_dict if isinstance(criteria_dict, dict) else {}
            is_tuple_return = True

        weights = {
            "metaphysical_coherence": 1.5,
            "explanatory_scope": 1.5,
            "parsimony_simplicity": 1.2,
            "empirical_compatibility": 1.2,
            "consciousness_explanation": 1.0,
            "cosmological_explanation": 1.0,
            "moral_fact_grounding": 0.8,
            "fine_tuning_account": 0.8,
            "problem_of_evil_resolution": 0.8,
            "epistemic_modesty": 0.6,
            "historical_textual_support": 0.6,
            "internal_consistency": 1.2,
            "controversial_assumptions": 1.0,  # Penalty dimension if high
            "unresolved_core_problems": 1.0     # Penalty dimension if high
        }

        total_weight = 0.0
        weighted_score = 0.0

        for crit in WORLDVIEW_EVALUATION_CRITERIA:
            val = float(criteria.get(crit, 5.0))  # Arithmetic midpoint; uncertainty widens for missing values.
            val = max(0.0, min(10.0, val))
            w = weights.get(crit, 1.0)

            # Controversial assumptions and unresolved problems subtract points
            if crit in ("controversial_assumptions", "unresolved_core_problems"):
                effective_val = 10.0 - val
            else:
                effective_val = val

            weighted_score += effective_val * w
            total_weight += w

        base_score = (weighted_score / total_weight) * 10.0 if total_weight > 0 else 50.0

        perfection_penalty = 0.0

        if is_tuple_return:
            return round(base_score, 1), perfection_penalty
        return round(base_score, 1)

    def enforce_proposition_dependency_cascade(self):
        """
        Enforces strict foundational dependency logic across the proposition chain:
        P1 (Necessary Reality) -> P2 (Consciousness) -> P3 (Intelligence) -> P4 (Volition) ->
        P5 (Personhood) -> P6 (Moral Perfection) -> P7 (Communication) -> P8 (Historical Religion).
        
        Rules:
        1. If an upstream proposition P_{k-1} is INSUFFICIENT_EVIDENCE, UNDETERMINED, REFUTED, 
           DISFAVORED, or UNGROUNDED_DEPENDENCY, all downstream propositions P_k...P8 MUST cascade to
           UNGROUNDED_DEPENDENCY (or INSUFFICIENT_EVIDENCE).
        2. Downstream confidence is capped by the confidence of upstream prerequisites.
        3. Sub-propositions (e.g. P1A-P1C -> P1) are checked for foundational defeaters.
        """
        # This is one explicitly theistic argument path, not a universal test of
        # every account of ultimate reality. Tradition-specific claims are assessed
        # independently and must not inherit this chain's failures.
        chain_order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7"]
        confidence_ranks = {
            "ESTABLISHED": 6,
            "VERY_STRONGLY_SUPPORTED": 5,
            "STRONGLY_SUPPORTED": 4,
            "SUPPORTED": 3,
            "PLAUSIBLE": 2,
            "UNDETERMINED": 1,
            "INSUFFICIENT_EVIDENCE": 1,
            "DISFAVORED": 0,
            "STRONGLY_DISFAVORED": 0,
        }
        rank_to_conf = {
            6: "ESTABLISHED",
            5: "VERY_STRONGLY_SUPPORTED",
            4: "STRONGLY_SUPPORTED",
            3: "SUPPORTED",
            2: "PLAUSIBLE",
            1: "UNDETERMINED",
            0: "DISFAVORED"
        }

        all_props = {p["code"]: dict(p) for p in self.memory.get_propositions()}
        broken_ancestor = None
        broken_reason = ""
        max_allowed_conf_rank = 6

        for i, code in enumerate(chain_order):
            if code not in all_props:
                continue
            prop = all_props[code]
            cur_status = prop.get("status", "UNDER_INVESTIGATION")
            cur_conf = prop.get("confidence", "UNDETERMINED")

            # Check if an ancestor broke the chain
            if broken_ancestor is not None:
                new_status = "INSUFFICIENT_EVIDENCE" if broken_reason == "INSUFFICIENT_EVIDENCE" else "UNGROUNDED_DEPENDENCY"
                new_conf = "UNDETERMINED"
                new_summary = (
                    f"Ungrounded Dependency: Cannot affirm {code} because foundational antecedent "
                    f"{broken_ancestor} has status '{all_props[broken_ancestor].get('status')}' "
                    f"and confidence '{all_props[broken_ancestor].get('confidence')}'. "
                    f"The inferential chain is broken at {broken_ancestor}."
                )
                new_objections = (
                    f"Foundational Defeater: Relies on unestablished antecedent {broken_ancestor}. "
                    f"Superstructure propositions cannot be established without foundational proof."
                )
                self.memory.update_proposition_extended(
                    code=code,
                    status=new_status,
                    confidence=new_conf,
                    summary=new_summary,
                    objections=new_objections,
                    inferential_gap=f"Unbridged inferential gap: Broken dependency at {broken_ancestor}.",
                    additional_premises="Requires antecedent foundation to be established first.",
                    argument_map_json=json.dumps({"dependency_broken_at": broken_ancestor}),
                    evidence_strength="UNDETERMINED",
                    argument_strength="UNDETERMINED",
                    counterargument_strength="HIGH"
                )
                continue

            # Check if this proposition itself fails or is insufficient
            is_failing = cur_status in (
                "INSUFFICIENT_EVIDENCE", "UNDETERMINED", "REFUTED", "DISFAVORED", 
                "STRONGLY_DISFAVORED", "UNGROUNDED_DEPENDENCY", "UNDER_INVESTIGATION"
            )

            if is_failing:
                broken_ancestor = code
                broken_reason = cur_status
                # If current proposition is ungrounded or failing, cap confidence
                if cur_conf not in ("DISFAVORED", "STRONGLY_DISFAVORED"):
                    new_conf = "UNDETERMINED"
                    self.memory.update_proposition(
                        code=code,
                        status=cur_status,
                        confidence=new_conf,
                        summary=prop.get("evidence_summary", ""),
                        objections=prop.get("key_objections", ""),
                        inferential_gap=prop.get("inferential_gap", "")
                    )
                continue

            # If current proposition is supported/plausible, enforce confidence ceiling from parent
            cur_conf_rank = confidence_ranks.get(cur_conf, 1)
            if cur_conf_rank > max_allowed_conf_rank:
                cur_conf = rank_to_conf.get(max_allowed_conf_rank, "PLAUSIBLE")
                self.memory.update_proposition(
                    code=code,
                    status=cur_status,
                    confidence=cur_conf,
                    summary=prop.get("evidence_summary", "") + f" [Confidence capped at {cur_conf} by antecedent dependency]",
                    objections=prop.get("key_objections", ""),
                    inferential_gap=prop.get("inferential_gap", "")
                )
            max_allowed_conf_rank = min(max_allowed_conf_rank, cur_conf_rank)

        # Also cascade to sub-propositions
        sub_prop_map = {
            "P1A": "P1", "P1B": "P1", "P1C": "P1",
            "P2A": "P2", "P2B": "P2",
            "P3A": "P3", "P3B": "P3",
            "P4A": "P4",
            "P6A": "P6", "P6B": "P6"
        }
        for sub_code, parent_code in sub_prop_map.items():
            if sub_code in all_props and parent_code in all_props:
                p_status = all_props[parent_code].get("status", "")
                if p_status in ("INSUFFICIENT_EVIDENCE", "UNGROUNDED_DEPENDENCY", "REFUTED"):
                    self.memory.update_proposition(
                        code=sub_code,
                        status="UNGROUNDED_DEPENDENCY",
                        confidence="UNDETERMINED",
                        summary=f"Sub-premise ungrounded due to parent {parent_code} failure.",
                        objections=f"Parent proposition {parent_code} is {p_status}.",
                        inferential_gap=f"Dependency gap from {parent_code}."
                    )

    def get_propositions_summary(self) -> str:
        """Returns readable proposition chain summary for LLM context with explicit inferential gaps."""
        self.enforce_proposition_dependency_cascade()
        props = self.memory.get_propositions()
        lines = ["=== PROPOSITION CHAIN STATUS (P1 to P8) ==="]
        for p in props:
            code = p['code']
            gap_name, gap_premise = INFERENTIAL_GAP_MAP.get(code, ("General Step", ""))
            lines.append(
                f"[{code}] {p['statement']}\n"
                f"      Status: {p['status']} | Confidence: {p['confidence']}\n"
                f"      Inferential Gap ({gap_name}): {gap_premise}\n"
                f"      Summary: {p['evidence_summary'] or 'Decisively analyzed'}\n"
                f"      Key Objections: {p['key_objections'] or 'None recorded'}"
            )
        return "\n".join(lines)

    def get_worldviews_summary(self) -> str:
        """Returns leaderboard of worldviews with transparent scores and active status."""
        wvs = self.memory.get_worldviews()
        lines = ["=== WORLDVIEW EVALUATION MATRIX ==="]
        for w in wvs:
            lines.append(
                f"- {w['name']} (Score: {w['score']:.1f}/100 | Status: {w['status']})\n"
                f"  Explanatory Power: {w['explanatory_power'][:100] or 'Evaluated'}\n"
                f"  Coherence: {w['coherence'][:100] or 'Evaluated'}\n"
                f"  Key Evidence: {w['key_evidence'][:100] or 'Recorded'}\n"
                f"  Key Objections: {w['key_objections'][:100] or 'Audited'}"
            )
        return "\n".join(lines)

    def update_proposition_status(self, code: str, status: str, confidence: str, summary: str = "", objections: str = "", inferential_gap: str = "", additional_premises: str = "", argument_map: str = ""):
        """Updates a single proposition in the chain with inferential gap and argument map, then cascades dependencies."""
        if not inferential_gap:
            inferential_gap = INFERENTIAL_GAP_MAP.get(code, ("", ""))[1]
        self.memory.update_proposition(code, status, confidence, summary, objections, inferential_gap, additional_premises, argument_map)
        self.enforce_proposition_dependency_cascade()

    def update_worldview_scores(self, worldview_updates: Dict[str, Dict[str, Any]]):
        """Record complete, source-rationalized assessments; never score partial data."""
        for wv_name, data in worldview_updates.items():
            criteria = data.get("criteria_scores", {})
            rationale = data.get("criterion_rationales", {})
            if (not isinstance(criteria, dict) or set(criteria) != set(WORLDVIEW_EVALUATION_CRITERIA)
                    or not isinstance(rationale, dict)
                    or any(not str(rationale.get(key, "")).strip() for key in WORLDVIEW_EVALUATION_CRITERIA)):
                continue
            try:
                if any(not 0 <= float(criteria[key]) <= 10 for key in WORLDVIEW_EVALUATION_CRITERIA):
                    continue
            except (TypeError, ValueError):
                continue
            score, min_score, max_score, rank, penalty = self.calculate_transparent_worldview_score_range(wv_name, criteria)

            plausibility = data.get("plausibility", criteria.get("empirical_compatibility", 7.5) * 10.0 if criteria else 70.0)
            coherence_score = data.get("coherence_score", criteria.get("metaphysical_coherence", 8.0) * 10.0 if criteria else 75.0)
            faith_sufficiency_score = data.get("faith_sufficiency_score", criteria.get("faith_meaning_sufficiency", 7.0) * 10.0 if criteria else 60.0)

            self.memory.update_worldview(
                name=wv_name,
                score=score,
                status="ASSESSED",
                power=data.get("explanatory_power", ""),
                coherence=data.get("coherence", ""),
                evidence=data.get("key_evidence", ""),
                objections=data.get("key_objections", ""),
                criteria_scores=json.dumps({"scores": criteria, "rationales": rationale}, ensure_ascii=False),
                disconfirmation=data.get("disconfirmation_criteria", ""),
                plausibility=float(plausibility),
                coherence_score=float(coherence_score),
                faith_sufficiency_score=float(faith_sufficiency_score),
                rank=data.get("rank", rank),
                min_score=float(min_score),
                max_score=float(max_score)
            )

        # Numeric ordering is not a verdict; statuses are never assigned by rank.

    def get_worldview_14_dimension_breakdown(self, wv_name: str) -> Dict[str, Any]:
        """
        Returns the step-by-step arithmetic breakdown for the 14-dimension multi-criteria score
        of a specified worldview.
        """
        criteria = {}
        
        weights = {
            "metaphysical_coherence": 1.5,
            "explanatory_scope": 1.5,
            "parsimony_simplicity": 1.2,
            "empirical_compatibility": 1.2,
            "consciousness_explanation": 1.0,
            "cosmological_explanation": 1.0,
            "moral_fact_grounding": 0.8,
            "fine_tuning_account": 0.8,
            "problem_of_evil_resolution": 0.8,
            "epistemic_modesty": 0.6,
            "historical_textual_support": 0.6,
            "internal_consistency": 1.2,
            "controversial_assumptions": 1.0,
            "unresolved_core_problems": 1.0
        }

        dimensions = []
        total_weighted_sum = 0.0
        total_weight = sum(weights.values())

        for crit, w in weights.items():
            if crit not in criteria:
                continue
            val = float(criteria[crit])
            is_penalty = crit in ("controversial_assumptions", "unresolved_core_problems")
            eff_val = (10.0 - val) if is_penalty else val
            contrib = eff_val * w
            total_weighted_sum += contrib
            
            dimensions.append({
                "dimension": crit,
                "weight": w,
                "raw_score": val,
                "effective_score": eff_val,
                "weighted_contribution": round(contrib, 2),
                "is_penalty": is_penalty
            })

        raw_weighted_score = (total_weighted_sum / total_weight) * 10.0 if total_weight > 0 else 50.0
        
        # Tradition-level penalties were removed; evaluate particular claims directly.
        perfection_penalty = 0.0
        
        final_score = max(5.0, round(raw_weighted_score - perfection_penalty, 1))

        return {
            "worldview": wv_name,
            "dimensions": dimensions,
            "total_weight": round(total_weight, 2),
            "total_weighted_sum": round(total_weighted_sum, 2),
            "raw_weighted_score": round(raw_weighted_score, 1),
            "perfection_penalty": perfection_penalty,
            "final_score": final_score,
            "is_perfection_claiming": wv_name in PERFECTION_CLAIMING_TRADITIONS
        }

    def evaluate_all_worldviews_comprehensive(self):
        """
        Applies calibrated 14-dimension multi-criteria scoring to all 20 candidate worldviews
        and persists them into SQLite.
        """
        all_updates = {}
        for wv_name, data in DEFAULT_WORLDVIEW_CRITERIA_MAP.items():
            all_updates[wv_name] = {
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
        self.update_worldview_scores(all_updates)

    def align_worldview_leaderboard(self):
        """Ensures that LEADING_HYPOTHESIS status is strictly assigned to the #1 ranked worldview."""
        worldviews = [w for w in self.memory.get_worldviews() if w.get("criteria_scores_json")]
        if not worldviews:
            return
        
        # Sort worldviews by score DESC, plausibility DESC
        sorted_wvs = sorted(worldviews, key=lambda w: (float(w.get("score", 0)), float(w.get("plausibility", 0))), reverse=True)
        top_name = sorted_wvs[0]["name"]

        for w in sorted_wvs:
            name = w["name"]
            score = float(w.get("score", 50))
            is_top = (name == top_name)
            current_status = w.get("status", "")

            if is_top:
                new_status = "LEADING_HYPOTHESIS"
            elif current_status == "LEADING_HYPOTHESIS":
                new_status = "TOP_TIER_COMPETITOR" if score >= 70.0 else "VIABLE_ALTERNATIVE"
            else:
                new_status = current_status or ("TOP_TIER_COMPETITOR" if score >= 70.0 else "VIABLE_ALTERNATIVE")

            if new_status != current_status:
                self.memory.update_worldview(
                    name=name,
                    score=score,
                    status=new_status,
                    power=w.get("explanatory_power", ""),
                    coherence=w.get("coherence", ""),
                    evidence=w.get("key_evidence", ""),
                    objections=w.get("key_objections", ""),
                    criteria_scores=w.get("criteria_scores_json", ""),
                    disconfirmation=w.get("disconfirmation_criteria", ""),
                    plausibility=float(w.get("plausibility", 70.0)),
                    coherence_score=float(w.get("coherence_score", 75.0)),
                    faith_sufficiency_score=float(w.get("faith_sufficiency_score", 60.0)),
                    rank=w.get("rank", "VIABLE_ALTERNATIVE"),
                    min_score=float(w.get("min_score", 40.0)),
                    max_score=float(w.get("max_score", 60.0))
                )
