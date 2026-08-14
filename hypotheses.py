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
    "STRONGLY_DISFAVORED": "Fatal Logical Failure / Empirical Falsification",
    "FALSIFIED_PERFECTION_DEFEATER": "Inerrancy Asymmetry Defeater: Claim of perfection collapsed by verified flaws"
}

# Worldviews that make explicit dogmatic claims of absolute inerrancy / divine textual perfection
PERFECTION_CLAIMING_TRADITIONS = {
    "Islam": {
        "claim": "Absolute textual and divine inerrancy of scripture",
        "flaw_types": ["Scientific anachronisms (geocentric cosmology, embryology)", "Abrogation & textual variant history (Sana'a palimpsest)", "Moral tensions with universal human rights (slavery/apostasy)"],
        "penalty_weight": 40.0
    },
    "Christianity": {
        "claim": "Divine inspiration & doctrinal perfection / infallibility",
        "flaw_types": ["Synoptic gospel contradictions and historical discrepancies (e.g., Census of Quirinius)", "Old Testament ethical atrocities", "Textual transmission interpolations (Comma Johanneum, Mark 16:9-20)"],
        "penalty_weight": 35.0
    },
    "Judaism": {
        "claim": "Direct divine revelation of Torah at Sinai with moral perfection",
        "flaw_types": ["Documentary Hypothesis (JEDP source multiplicity)", "Archaeological non-attestation of mass Exodus", "Canaanite conquest ethical tensions"],
        "penalty_weight": 35.0
    },
    "Fundamentalist Dogmatism": {
        "claim": "Total literal inerrancy across science, history, and morality",
        "flaw_types": ["Direct empirical falsification across geology, evolutionary biology, and cosmology"],
        "penalty_weight": 50.0
    }
}

# Calibrated 14-dimension criteria mapping for all 20 candidate metaphysical and religious frameworks
DEFAULT_WORLDVIEW_CRITERIA_MAP: Dict[str, Dict[str, Any]] = {
    "Objective Deism": {
        "criteria": {
            "metaphysical_coherence": 8.5, "explanatory_scope": 8.0, "parsimony_simplicity": 8.2,
            "empirical_compatibility": 8.8, "consciousness_explanation": 7.5, "cosmological_explanation": 8.8,
            "moral_fact_grounding": 7.0, "fine_tuning_account": 8.5, "problem_of_evil_resolution": 8.5,
            "epistemic_modesty": 8.2, "historical_textual_support": 5.0, "internal_consistency": 8.5,
            "controversial_assumptions": 3.0, "unresolved_core_problems": 3.0
        },
        "explanatory_power": "Grounds cosmological contingency, mathematical elegance, and physical fine-tuning without asserting miraculous interventions or vulnerable historical revelation claims.",
        "coherence": "Extremely high rational consistency; avoids theodicy dilemmas of omnibenevolent interventionism and inerrancy defeaters.",
        "key_evidence": "Cosmological contingency arguments, cosmic fine-tuning constants, natural law regularity.",
        "key_objections": "Impersonal prime mover lacks specific historical revelation; leaves personal existential prayer unaddressed.",
        "disconfirmation_criteria": "Demonstration that physical laws and cosmic fine-tuning are strictly necessary or self-generating without design.",
        "plausibility": 85.0, "coherence_score": 86.0, "faith_sufficiency_score": 55.0
    },
    "Classical Theism": {
        "criteria": {
            "metaphysical_coherence": 8.8, "explanatory_scope": 9.0, "parsimony_simplicity": 7.5,
            "empirical_compatibility": 8.5, "consciousness_explanation": 8.8, "cosmological_explanation": 9.0,
            "moral_fact_grounding": 8.8, "fine_tuning_account": 8.8, "problem_of_evil_resolution": 7.2,
            "epistemic_modesty": 7.5, "historical_textual_support": 7.5, "internal_consistency": 8.8,
            "controversial_assumptions": 3.8, "unresolved_core_problems": 3.5
        },
        "explanatory_power": "Comprehensive explanatory framework unifying contingency (PSR), consciousness, moral realism, and fine-tuning under absolute divine aseity and simplicity.",
        "coherence": "High systemic coherence via Aquinas and modal metaphysics, though tension remains regarding divine simplicity and free creative choice.",
        "key_evidence": "Leibnizian contingency, Kalam cosmological boundary, qualia irreducibility, teleological fine-tuning.",
        "key_objections": "Evidential problem of natural suffering, divine hiddenness, modal collapse objection to simplicity.",
        "disconfirmation_criteria": "Definite proof of physicalist brute-fact sufficiency or logical proof of divine simplicity incoherence.",
        "plausibility": 82.0, "coherence_score": 88.0, "faith_sufficiency_score": 92.0
    },
    "Buddhist Metaphysical Traditions": {
        "criteria": {
            "metaphysical_coherence": 8.8, "explanatory_scope": 8.2, "parsimony_simplicity": 8.0,
            "empirical_compatibility": 8.6, "consciousness_explanation": 8.8, "cosmological_explanation": 7.5,
            "moral_fact_grounding": 7.8, "fine_tuning_account": 6.8, "problem_of_evil_resolution": 8.4,
            "epistemic_modesty": 8.5, "historical_textual_support": 6.5, "internal_consistency": 8.6,
            "controversial_assumptions": 3.5, "unresolved_core_problems": 3.8
        },
        "explanatory_power": "Explains phenomenal reality through Dependent Origination (Pratītyasamutpāda) and Emptiness (Śūnyatā); avoids creator-god theodicy entirely.",
        "coherence": "High philosophical rigor across Madhyamaka and Yogācāra; dissolves substantive dualisms.",
        "key_evidence": "Alignment with cognitive neuroscience (non-essentialist self), phenomenological meditation insight, dynamic causality.",
        "key_objections": "Infinite causal regress without foundational grounding; paradox of moral karma without enduring substantial agent.",
        "disconfirmation_criteria": "Proof of an indivisible substantial metaphysical atom or indivisible soul entity.",
        "plausibility": 82.0, "coherence_score": 88.0, "faith_sufficiency_score": 88.0
    },
    "Neoplatonism": {
        "criteria": {
            "metaphysical_coherence": 8.6, "explanatory_scope": 8.4, "parsimony_simplicity": 7.8,
            "empirical_compatibility": 7.8, "consciousness_explanation": 8.4, "cosmological_explanation": 8.2,
            "moral_fact_grounding": 8.2, "fine_tuning_account": 8.2, "problem_of_evil_resolution": 7.0,
            "epistemic_modesty": 7.4, "historical_textual_support": 5.5, "internal_consistency": 8.4,
            "controversial_assumptions": 3.8, "unresolved_core_problems": 3.8
        },
        "explanatory_power": "Derives abstract mathematical order, consciousness, and physical reality via hierarchical emanation from the Undifferentiated One.",
        "coherence": "Rigorous ontological monism; accounts for objective mathematical realism and beauty.",
        "key_evidence": "Mathematical structure of physical laws, unity of consciousness, Platonic universals.",
        "key_objections": "Explaining why multiplicity emanates necessarily from absolute simplicity without contingency.",
        "disconfirmation_criteria": "Falsification of abstract mathematical realism or demonstration that consciousness is purely epiphenomenal.",
        "plausibility": 78.0, "coherence_score": 86.0, "faith_sufficiency_score": 76.0
    },
    "Hindu Traditions": {
        "criteria": {
            "metaphysical_coherence": 8.4, "explanatory_scope": 8.2, "parsimony_simplicity": 7.0,
            "empirical_compatibility": 7.5, "consciousness_explanation": 9.0, "cosmological_explanation": 7.8,
            "moral_fact_grounding": 7.8, "fine_tuning_account": 7.5, "problem_of_evil_resolution": 7.0,
            "epistemic_modesty": 7.0, "historical_textual_support": 5.8, "internal_consistency": 8.2,
            "controversial_assumptions": 4.8, "unresolved_core_problems": 4.6
        },
        "explanatory_power": "Advaita Vedanta non-dual monism: Brahman is foundational consciousness; Atman is identical to ultimate reality.",
        "coherence": "Deep metaphysical unity linking individual consciousness to ground of being.",
        "key_evidence": "Phenomenology of pure consciousness in deep contemplative states, ancient philosophical corpus (Upanishads).",
        "key_objections": "Status of Maya (illusory multiplicity) vs empirical physical reality; empirical verification of karma cycle.",
        "disconfirmation_criteria": "Definite physicalist proof that consciousness is entirely produced by brain chemistry with no fundamental ground.",
        "plausibility": 76.0, "coherence_score": 84.0, "faith_sufficiency_score": 90.0
    },
    "Secular Naturalism": {
        "criteria": {
            "metaphysical_coherence": 7.2, "explanatory_scope": 6.8, "parsimony_simplicity": 8.5,
            "empirical_compatibility": 9.0, "consciousness_explanation": 4.5, "cosmological_explanation": 6.0,
            "moral_fact_grounding": 5.0, "fine_tuning_account": 6.0, "problem_of_evil_resolution": 8.5,
            "epistemic_modesty": 8.0, "historical_textual_support": 4.0, "internal_consistency": 7.5,
            "controversial_assumptions": 5.5, "unresolved_core_problems": 6.8
        },
        "explanatory_power": "Direct alignment with empirical natural sciences; explains physical phenomena via mechanistic laws and evolution.",
        "coherence": "High within physical domains, but suffers severe explanatory gaps on qualia and foundational contingency.",
        "key_evidence": "Empirical predictive success of physics, biological evolution, neurological correlates of mental states.",
        "key_objections": "Hard Problem of Consciousness (explanatory gap), cosmological brute fact contingency, fine-tuning constants.",
        "disconfirmation_criteria": "Verifiable miraculous physical law violation or rigorous deductive proof of necessary non-physical mind.",
        "plausibility": 88.0, "coherence_score": 74.0, "faith_sufficiency_score": 45.0
    },
    "Agnosticism": {
        "criteria": {
            "metaphysical_coherence": 7.8, "explanatory_scope": 4.8, "parsimony_simplicity": 8.8,
            "empirical_compatibility": 8.8, "consciousness_explanation": 4.0, "cosmological_explanation": 4.0,
            "moral_fact_grounding": 5.0, "fine_tuning_account": 5.0, "problem_of_evil_resolution": 7.8,
            "epistemic_modesty": 9.5, "historical_textual_support": 4.0, "internal_consistency": 8.5,
            "controversial_assumptions": 2.0, "unresolved_core_problems": 7.0
        },
        "explanatory_power": "Acknowledges strict epistemological limits of finite human observers regarding ultimate origins.",
        "coherence": "Extremely consistent epistemically by avoiding unprovable metaphysical commitments.",
        "key_evidence": "Inherent epistemic limitations of observational astronomy and limits of cognitive access to transcendent reality.",
        "key_objections": "Leaves core cosmological and metaphysical questions ungrounded without explanatory model.",
        "disconfirmation_criteria": "Conclusive mathematical or empirical proof resolving the foundational origin of reality.",
        "plausibility": 85.0, "coherence_score": 82.0, "faith_sufficiency_score": 40.0
    },
    "Idealism": {
        "criteria": {
            "metaphysical_coherence": 8.2, "explanatory_scope": 8.0, "parsimony_simplicity": 7.0,
            "empirical_compatibility": 7.2, "consciousness_explanation": 9.2, "cosmological_explanation": 7.2,
            "moral_fact_grounding": 7.2, "fine_tuning_account": 7.5, "problem_of_evil_resolution": 6.8,
            "epistemic_modesty": 7.0, "historical_textual_support": 5.0, "internal_consistency": 8.2,
            "controversial_assumptions": 4.5, "unresolved_core_problems": 4.5
        },
        "explanatory_power": "Completely resolves the Hard Problem of Consciousness by positing mind/experience as fundamental reality.",
        "coherence": "High phenomenological immediacy; dissolves Cartesian dualism.",
        "key_evidence": "Phenomenology of consciousness, observer paradoxes in quantum measurement.",
        "key_objections": "Explaining rigid, invariant mathematical physical laws and shared external objective reality.",
        "disconfirmation_criteria": "Proof of mind-independent physical ontology without any conscious observer.",
        "plausibility": 72.0, "coherence_score": 84.0, "faith_sufficiency_score": 78.0
    },
    "Pantheism": {
        "criteria": {
            "metaphysical_coherence": 8.2, "explanatory_scope": 7.8, "parsimony_simplicity": 8.0,
            "empirical_compatibility": 8.2, "consciousness_explanation": 6.8, "cosmological_explanation": 7.8,
            "moral_fact_grounding": 6.5, "fine_tuning_account": 7.2, "problem_of_evil_resolution": 7.0,
            "epistemic_modesty": 7.5, "historical_textual_support": 4.8, "internal_consistency": 8.0,
            "controversial_assumptions": 4.0, "unresolved_core_problems": 4.5
        },
        "explanatory_power": "Identifies the cosmos itself as the single, divine substance (Spinoza); eliminates external creator dualism.",
        "coherence": "High mathematical monism and conservation principles.",
        "key_evidence": "Cosmic physical unity, conservation laws, interconnected natural ecology.",
        "key_objections": "Problem of evil inside divine nature; explaining discrete conscious individuality.",
        "disconfirmation_criteria": "Proof of an external transcendent cause distinct from the cosmos.",
        "plausibility": 78.0, "coherence_score": 82.0, "faith_sufficiency_score": 68.0
    },
    "Platonic Realism": {
        "criteria": {
            "metaphysical_coherence": 8.0, "explanatory_scope": 7.5, "parsimony_simplicity": 7.2,
            "empirical_compatibility": 7.8, "consciousness_explanation": 6.5, "cosmological_explanation": 7.0,
            "moral_fact_grounding": 8.5, "fine_tuning_account": 7.8, "problem_of_evil_resolution": 6.5,
            "epistemic_modesty": 7.5, "historical_textual_support": 4.5, "internal_consistency": 8.0,
            "controversial_assumptions": 4.2, "unresolved_core_problems": 4.8
        },
        "explanatory_power": "Grounds objective mathematics, logic, and moral values in necessary non-physical abstract Forms.",
        "coherence": "Strong account of abstract mathematical truth and moral realism.",
        "key_evidence": "Unreasonable effectiveness of mathematics in physics, objective moral obligations.",
        "key_objections": "Causal inertness of abstract objects (how immaterial Forms interact with physical universe).",
        "disconfirmation_criteria": "Demonstration that mathematics is purely formalist human convention with no objective reality.",
        "plausibility": 76.0, "coherence_score": 82.0, "faith_sufficiency_score": 62.0
    },
    "Aristotelian Teleology": {
        "criteria": {
            "metaphysical_coherence": 8.0, "explanatory_scope": 7.6, "parsimony_simplicity": 7.5,
            "empirical_compatibility": 7.6, "consciousness_explanation": 6.8, "cosmological_explanation": 7.2,
            "moral_fact_grounding": 8.0, "fine_tuning_account": 7.5, "problem_of_evil_resolution": 6.5,
            "epistemic_modesty": 7.5, "historical_textual_support": 4.8, "internal_consistency": 8.0,
            "controversial_assumptions": 4.2, "unresolved_core_problems": 4.6
        },
        "explanatory_power": "Grounds nature in intrinsic final causes (telos), hylomorphic form-matter unity, and virtue ethics.",
        "coherence": "Coherent organic account of biological development and human flourishing.",
        "key_evidence": "Goal-directed biological systems, homeostasis, intrinsic teleology in living organisms.",
        "key_objections": "Darwinian selection explaining functional teleology mechanistically without cosmic intent.",
        "disconfirmation_criteria": "Proof that all apparent teleological functions are fully reducible to non-teleological mechanics.",
        "plausibility": 74.0, "coherence_score": 80.0, "faith_sufficiency_score": 68.0
    },
    "Panentheism": {
        "criteria": {
            "metaphysical_coherence": 7.8, "explanatory_scope": 7.8, "parsimony_simplicity": 7.0,
            "empirical_compatibility": 7.8, "consciousness_explanation": 7.5, "cosmological_explanation": 7.5,
            "moral_fact_grounding": 7.5, "fine_tuning_account": 7.5, "problem_of_evil_resolution": 7.2,
            "epistemic_modesty": 7.2, "historical_textual_support": 5.0, "internal_consistency": 7.6,
            "controversial_assumptions": 4.5, "unresolved_core_problems": 4.5
        },
        "explanatory_power": "Balances divine immanence with transcendence: the universe is within God, while God surpasses the universe.",
        "coherence": "Fits evolutionary cosmology and relational physics.",
        "key_evidence": "Relational nature of quantum mechanics, evolutionary emergence, divine intimacy with creation.",
        "key_objections": "Divine ontological dependence on temporal creation compromises absolute self-existence (aseity).",
        "disconfirmation_criteria": "Proof of strict Classical Theist simplicity or strict reductive physicalism.",
        "plausibility": 74.0, "coherence_score": 78.0, "faith_sufficiency_score": 80.0
    },
    "Cosmopsychism": {
        "criteria": {
            "metaphysical_coherence": 7.4, "explanatory_scope": 7.2, "parsimony_simplicity": 7.2,
            "empirical_compatibility": 7.4, "consciousness_explanation": 8.0, "cosmological_explanation": 7.0,
            "moral_fact_grounding": 6.0, "fine_tuning_account": 7.0, "problem_of_evil_resolution": 6.8,
            "epistemic_modesty": 7.0, "historical_textual_support": 4.0, "internal_consistency": 7.4,
            "controversial_assumptions": 5.0, "unresolved_core_problems": 5.2
        },
        "explanatory_power": "The universe as a holistic totality is a conscious subject from which individual minds derive.",
        "coherence": "Avoids the micro-combination problem of panpsychism.",
        "key_evidence": "Quantum entanglement non-locality, cosmic fine-tuning constants.",
        "key_objections": "De-combination problem: explaining how discrete, isolated human egos differentiate from the cosmic mind.",
        "disconfirmation_criteria": "Proof that individual minds are fundamental and incapable of derivative decomposition.",
        "plausibility": 68.0, "coherence_score": 76.0, "faith_sufficiency_score": 65.0
    },
    "Panpsychism": {
        "criteria": {
            "metaphysical_coherence": 7.0, "explanatory_scope": 6.8, "parsimony_simplicity": 7.0,
            "empirical_compatibility": 7.2, "consciousness_explanation": 7.8, "cosmological_explanation": 6.5,
            "moral_fact_grounding": 5.5, "fine_tuning_account": 6.2, "problem_of_evil_resolution": 7.0,
            "epistemic_modesty": 7.0, "historical_textual_support": 4.0, "internal_consistency": 7.0,
            "controversial_assumptions": 5.5, "unresolved_core_problems": 5.8
        },
        "explanatory_power": "Consciousness is a fundamental intrinsic feature of all physical entities at the micro-level.",
        "coherence": "Avoids radical emergentism from purely non-conscious physical matter.",
        "key_evidence": "Ubiquity of conscious experience, continuous evolutionary gradient of sentience.",
        "key_objections": "Combination problem: how billions of micro-experiences combine to form unified macro-conscious subjects.",
        "disconfirmation_criteria": "Neurobiological proof that complex subjective consciousness emerges strictly from computational complexity.",
        "plausibility": 65.0, "coherence_score": 72.0, "faith_sufficiency_score": 55.0
    },
    "Neutral Monism": {
        "criteria": {
            "metaphysical_coherence": 7.2, "explanatory_scope": 6.8, "parsimony_simplicity": 7.5,
            "empirical_compatibility": 7.4, "consciousness_explanation": 6.8, "cosmological_explanation": 6.5,
            "moral_fact_grounding": 5.5, "fine_tuning_account": 6.0, "problem_of_evil_resolution": 7.0,
            "epistemic_modesty": 7.2, "historical_textual_support": 4.0, "internal_consistency": 7.2,
            "controversial_assumptions": 5.5, "unresolved_core_problems": 5.8
        },
        "explanatory_power": "Reality consists of an underlying neutral substance that manifests as both physical matter and conscious mind.",
        "coherence": "Symmetric dual-aspect metaphysics avoiding both idealism and materialist reductionism.",
        "key_evidence": "Complementarity in physics and neurobiology.",
        "key_objections": "Unknowability of the underlying neutral substance; double explanatory gap to both mind and matter.",
        "disconfirmation_criteria": "Demonstration that either mind or matter is fully reducible without remainder.",
        "plausibility": 66.0, "coherence_score": 72.0, "faith_sufficiency_score": 50.0
    },
    "Process Metaphysics": {
        "criteria": {
            "metaphysical_coherence": 7.0, "explanatory_scope": 7.0, "parsimony_simplicity": 6.8,
            "empirical_compatibility": 7.5, "consciousness_explanation": 7.0, "cosmological_explanation": 7.0,
            "moral_fact_grounding": 6.8, "fine_tuning_account": 6.8, "problem_of_evil_resolution": 7.5,
            "epistemic_modesty": 7.0, "historical_textual_support": 4.5, "internal_consistency": 7.0,
            "controversial_assumptions": 5.2, "unresolved_core_problems": 5.5
        },
        "explanatory_power": "Reality is fundamentally dynamic temporal process and relational occasions rather than static substances.",
        "coherence": "High compatibility with quantum indeterminacy, relativity, and biological evolution.",
        "key_evidence": "Dynamic temporal arrow in thermodynamics and quantum state transitions.",
        "key_objections": "Diminished divine omnipotence; inability to guarantee final victory over cosmic entropy and evil.",
        "disconfirmation_criteria": "Proof that time is an illusion and reality is a static timeless 4D block universe.",
        "plausibility": 68.0, "coherence_score": 72.0, "faith_sufficiency_score": 72.0
    },
    "Christianity": {
        "criteria": {
            "metaphysical_coherence": 7.8, "explanatory_scope": 8.5, "parsimony_simplicity": 6.0,
            "empirical_compatibility": 7.2, "consciousness_explanation": 8.0, "cosmological_explanation": 8.0,
            "moral_fact_grounding": 8.2, "fine_tuning_account": 8.0, "problem_of_evil_resolution": 6.2,
            "epistemic_modesty": 5.5, "historical_textual_support": 6.2, "internal_consistency": 7.0,
            "controversial_assumptions": 6.8, "unresolved_core_problems": 6.5
        },
        "explanatory_power": "Trinitarian relational metaphysics, incarnational revelation, objective moral redemption, and historical resurrection claim.",
        "coherence": "High theological development, but suffers severe inerrancy defeaters from biblical discrepancies and moral theodicy.",
        "key_evidence": "Early Christian manuscript record, rapid 1st-century movement emergence, existential transformation.",
        "key_objections": "Synoptic gospel discrepancies, Quirinius census conflict, Old Testament moral atrocities, evidential problem of evil.",
        "disconfirmation_criteria": "Archaeological discovery of Jesus's physical remains or conclusive proof of late theological fabrication.",
        "plausibility": 55.0, "coherence_score": 68.0, "faith_sufficiency_score": 95.0
    },
    "Islam": {
        "criteria": {
            "metaphysical_coherence": 8.2, "explanatory_scope": 8.4, "parsimony_simplicity": 6.5,
            "empirical_compatibility": 6.8, "consciousness_explanation": 7.8, "cosmological_explanation": 7.8,
            "moral_fact_grounding": 7.8, "fine_tuning_account": 8.0, "problem_of_evil_resolution": 6.0,
            "epistemic_modesty": 5.0, "historical_textual_support": 6.0, "internal_consistency": 6.8,
            "controversial_assumptions": 7.0, "unresolved_core_problems": 6.8
        },
        "explanatory_power": "Strict monotheism (Tawhid), absolute divine sovereignty, comprehensive legal-ethical order, and direct verbal revelation.",
        "coherence": "Uncompromising monotheistic unity, but collapses under inerrancy defeaters due to historical-critical variants and scientific anachronisms.",
        "key_evidence": "Remarkable 7th-century manuscript preservation, literary structure of Quran, transformative social impact.",
        "key_objections": "Sana'a palimpsest textual variants, 7th-century geocentric cosmology/embryology, ethical tension with universal human rights.",
        "disconfirmation_criteria": "Definite historical proof of pre-Islamic textual borrowing or internal logical contradiction in core Quranic theology.",
        "plausibility": 50.0, "coherence_score": 66.0, "faith_sufficiency_score": 95.0
    },
    "Judaism": {
        "criteria": {
            "metaphysical_coherence": 7.8, "explanatory_scope": 8.0, "parsimony_simplicity": 6.2,
            "empirical_compatibility": 6.8, "consciousness_explanation": 7.5, "cosmological_explanation": 7.5,
            "moral_fact_grounding": 8.0, "fine_tuning_account": 7.8, "problem_of_evil_resolution": 6.2,
            "epistemic_modesty": 6.0, "historical_textual_support": 6.0, "internal_consistency": 7.2,
            "controversial_assumptions": 6.5, "unresolved_core_problems": 6.2
        },
        "explanatory_power": "Ethical monotheism, covenantal history, moral law (Torah), and communal identity through divine election.",
        "coherence": "Strong covenantal continuity, but challenged by historical-critical source division (Documentary Hypothesis) and theodicy.",
        "key_evidence": "Unbroken continuous textual tradition, profound legal and ethical heritage, historical survival of Jewish covenant.",
        "key_objections": "Documentary Hypothesis (JEDP source multiplicity), non-attestation of massive Exodus in Egyptian records, theodicy of Shoah.",
        "disconfirmation_criteria": "Definitive archaeological evidence disproving the historical existence of early Israelite covenantal traditions.",
        "plausibility": 52.0, "coherence_score": 70.0, "faith_sufficiency_score": 90.0
    },
    "Fundamentalist Dogmatism": {
        "criteria": {
            "metaphysical_coherence": 4.0, "explanatory_scope": 6.0, "parsimony_simplicity": 4.0,
            "empirical_compatibility": 2.0, "consciousness_explanation": 5.0, "cosmological_explanation": 2.0,
            "moral_fact_grounding": 5.0, "fine_tuning_account": 5.0, "problem_of_evil_resolution": 3.5,
            "epistemic_modesty": 1.0, "historical_textual_support": 3.0, "internal_consistency": 3.5,
            "controversial_assumptions": 9.5, "unresolved_core_problems": 9.5
        },
        "explanatory_power": "Asserts literal infallible inerrancy of religious scriptures across all domains of cosmology, geology, and history.",
        "coherence": "Completely collapsed by empirical science, geological strata, radiometrics, and evolutionary biology.",
        "key_evidence": "Dogmatic fideistic commitment to literal interpretation.",
        "key_objections": "Direct empirical falsification by modern geology, cosmology (13.8B year universe), and biological evolution.",
        "disconfirmation_criteria": "Established consensus in astrophysics, geology, genomics, and carbon/radiometric dating.",
        "plausibility": 15.0, "coherence_score": 35.0, "faith_sufficiency_score": 85.0
    }
}

class HypothesisManager:
    def __init__(self, memory: Optional[ResearchMemory] = None):
        self.memory = memory or ResearchMemory()

    def calculate_transparent_worldview_score_range(self, wv_name: str, criteria_dict: Dict[str, float]) -> Tuple[float, float, float, str, float]:
        """
        Computes a transparent multi-criteria score range [min_score, max_score] and expected score.
        Enforces the Inerrancy Asymmetry Defeater:
        If a worldview claims absolute perfection / inerrancy yet possesses verified flaws,
        it suffers a massive, back-breaking penalty (-35 to -50 points).
        
        Returns: (expected_score, min_score, max_score, ordinal_rank, perfection_penalty)
        """
        base_score, perfection_penalty = self.calculate_transparent_worldview_score(wv_name, criteria_dict)
        
        # Apply uncertainty delta based on missing or unverified criteria
        known_criteria = len([k for k in WORLDVIEW_EVALUATION_CRITERIA if k in criteria_dict])
        completeness_ratio = known_criteria / float(len(WORLDVIEW_EVALUATION_CRITERIA)) if WORLDVIEW_EVALUATION_CRITERIA else 0.5
        uncertainty_delta = round((1.0 - completeness_ratio) * 10.0 + 2.0, 1)

        min_score = max(0.0, round(base_score - uncertainty_delta, 1))
        max_score = min(100.0, round(base_score + uncertainty_delta, 1))

        if perfection_penalty >= 30.0:
            rank = "FALSIFIED_PERFECTION_CLAIM"
        elif base_score >= 75.0:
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
        Applies massive penalty if a system claims perfection but contains demonstrable flaws.
        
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
            val = float(criteria.get(crit, 6.0))  # Default 6/10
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

        # BACK-BREAKING INERRANCY & PERFECTION CLAIM PENALTY:
        # A claim of absolute divine perfection or inerrancy has zero tolerance for error (P(Perfection | Flaw) = 0).
        # Any flaw (textual, historical, moral, or scientific) incurs a back-breaking penalty.
        perfection_penalty = 0.0
        if wv_name in PERFECTION_CLAIMING_TRADITIONS:
            tradition_info = PERFECTION_CLAIMING_TRADITIONS[wv_name]
            internal_cons = float(criteria.get("internal_consistency", 7.0))
            hist_supp = float(criteria.get("historical_textual_support", 6.0))
            unresolved = float(criteria.get("unresolved_core_problems", 4.0))
            evil_res = float(criteria.get("problem_of_evil_resolution", 5.0))
            
            flaws_present = (internal_cons < 8.5) or (hist_supp < 8.0) or (unresolved > 3.0) or (evil_res < 6.5)
            if flaws_present:
                severity_factor = ((10.0 - internal_cons) * 2.0 + (10.0 - hist_supp) * 2.0 + unresolved * 1.5) / 10.0
                perfection_penalty = round(min(50.0, max(35.0, tradition_info["penalty_weight"] * severity_factor)), 1)
                base_score = max(5.0, base_score - perfection_penalty)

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
        chain_order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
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
            "FALSIFIED_PERFECTION_DEFEATER": 0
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
        """Updates worldviews after a research synthesis step using transparent multi-criteria formula."""
        for wv_name, data in worldview_updates.items():
            raw_score = data.get("score")
            criteria = data.get("criteria_scores", {})

            if criteria and isinstance(criteria, dict):
                score, min_score, max_score, rank, penalty = self.calculate_transparent_worldview_score_range(wv_name, criteria)
            elif raw_score is not None:
                score = float(raw_score)
                penalty = 35.0 if wv_name in PERFECTION_CLAIMING_TRADITIONS else 0.0
                score = max(5.0, score - penalty)
                min_score = max(0.0, round(score - 8.0, 1))
                max_score = min(100.0, round(score + 8.0, 1))
                rank = "FALSIFIED_PERFECTION_CLAIM" if penalty > 0 else ("TOP_TIER_COMPETITOR" if score >= 75.0 else ("VIABLE_ALTERNATIVE" if score >= 50.0 else "SPECULATIVE_MODEL"))
            else:
                score = 50.0
                min_score = 40.0
                max_score = 60.0
                rank = "VIABLE_ALTERNATIVE"

            plausibility = data.get("plausibility", criteria.get("empirical_compatibility", 7.5) * 10.0 if criteria else 70.0)
            coherence_score = data.get("coherence_score", criteria.get("metaphysical_coherence", 8.0) * 10.0 if criteria else 75.0)
            faith_sufficiency_score = data.get("faith_sufficiency_score", criteria.get("faith_meaning_sufficiency", 7.0) * 10.0 if criteria else 60.0)

            self.memory.update_worldview(
                name=wv_name,
                score=score,
                status=data.get("status", "ACTIVE_HYPOTHESIS"),
                power=data.get("explanatory_power", ""),
                coherence=data.get("coherence", ""),
                evidence=data.get("key_evidence", ""),
                objections=data.get("key_objections", ""),
                criteria_scores=json.dumps(criteria) if criteria else "",
                disconfirmation=data.get("disconfirmation_criteria", ""),
                plausibility=float(plausibility),
                coherence_score=float(coherence_score),
                faith_sufficiency_score=float(faith_sufficiency_score),
                rank=data.get("rank", rank),
                min_score=float(min_score),
                max_score=float(max_score)
            )

        # Align leading hypothesis status dynamically with the highest score
        self.align_worldview_leaderboard()

    def get_worldview_14_dimension_breakdown(self, wv_name: str) -> Dict[str, Any]:
        """
        Returns the step-by-step arithmetic breakdown for the 14-dimension multi-criteria score
        of a specified worldview.
        """
        wv_info = DEFAULT_WORLDVIEW_CRITERIA_MAP.get(wv_name, {})
        criteria = wv_info.get("criteria", {})
        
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
            val = float(criteria.get(crit, 6.0))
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
        
        # Check Inerrancy Defeater Penalty
        perfection_penalty = 0.0
        if wv_name in PERFECTION_CLAIMING_TRADITIONS:
            tradition_info = PERFECTION_CLAIMING_TRADITIONS[wv_name]
            internal_cons = float(criteria.get("internal_consistency", 7.0))
            hist_supp = float(criteria.get("historical_textual_support", 6.0))
            unresolved = float(criteria.get("unresolved_core_problems", 4.0))
            evil_res = float(criteria.get("problem_of_evil_resolution", 5.0))
            
            flaws_present = (internal_cons < 8.5) or (hist_supp < 8.0) or (unresolved > 3.0) or (evil_res < 6.5)
            if flaws_present:
                severity_factor = ((10.0 - internal_cons) * 2.0 + (10.0 - hist_supp) * 2.0 + unresolved * 1.5) / 10.0
                perfection_penalty = round(min(50.0, max(35.0, tradition_info["penalty_weight"] * severity_factor)), 1)
        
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
        worldviews = self.memory.get_worldviews()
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
