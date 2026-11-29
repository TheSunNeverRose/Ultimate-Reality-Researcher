"""
Ultimate Reality Researcher - System Configuration
=================================================
Strictly enforces FREE_MODE ($0 budget requirement) and non-OpenAI models.
Configures SQLite database, research stages, rate limit policies, and LLM providers.
"""

import os
from enum import Enum
from typing import Dict, Any

# ==========================================
# ABSOLUTE REQUIREMENT #1: FREE_MODE
# ==========================================
FREE_MODE = True  # Strict $0 budget mode

# Prohibited providers and models in FREE_MODE
PROHIBITED_MODELS = [
    "gpt-4", "gpt-4o", "gpt-3.5-turbo", "claude-3-5-sonnet", "claude-3-opus",
    "text-davinci-003", "o1-preview", "o3-mini"
]

ALLOWED_FREE_PROVIDERS = ["gemini-free", "duckduckgo-free", "mock-provider"]

# Primary & Fallback Free Models
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
FALLBACK_MODEL = "gemini-flash-latest"

# Source Quality Tiers
SOURCE_TIERS = {
    "TIER_S": "Primary Peer-Reviewed Research & Original Papers (e.g. original journal papers in Physical Review, Mind, Journal of Philosophy, original historical manuscripts)",
    "TIER_A": "Peer-Reviewed Academic Journals & Encyclopedias (SEP, IEP, arXiv, JSTOR, Springer, Oxford/Cambridge/Harvard UP, NASA, CERN, major scientific institutions)",
    "TIER_B": "Scholarly Books, Academic Monographs, University Research Pages, Peer-Reviewed Surveys",
    "TIER_C": "General Reference Encyclopedia & Educational Sites (Wikipedia, Britannica, MathWorld - Reference only, NOT primary academic evidence)",
    "TIER_D": "Opinion / Blogs / Popular Apologetics or Atheism / Social Media / Forums (Excluded from academic evidence)"
}

# Evidence Categories
EVIDENCE_TYPES = {
    "EMPIRICAL_EVIDENCE": "Observational physics, CMB data, astronomical observations, brain activity imaging, historical manuscripts.",
    "PHILOSOPHICAL_ARGUMENT": "Deductive or inductive philosophical arguments (Kalam, Leibnizian contingency, Hard Problem).",
    "MATHEMATICAL_MODAL_ARGUMENT": "Formal mathematical proofs, set theory, S5 modal logic systems, probability theorems.",
    "HISTORICAL_EVIDENCE": "Manuscript attestation, textual criticism, archaeological evidence, early historical creeds.",
    "CONCEPTUAL_ANALYSIS": "Metaphysical definitions of necessity, personhood, simplicity, intentionality, consciousness.",
    "METAPHYSICAL_ASSUMPTION": "Unproven philosophical premises (e.g. Principle of Sufficient Reason, physicalist closure, principle of parsimony).",
    "INTERPRETIVE_INFERENCE": "Derived interpretations mapping empirical/philosophical facts to worldview hypotheses.",
    "SPECULATION": "Unverified theoretical conjectures (multiverse past-eternity, quantum foam ex nihilo creation)."
}
EVIDENCE_CATEGORIES = EVIDENCE_TYPES

# Discipline Categories
DISCIPLINE_CATEGORIES = [
    "Cosmology & Fundamental Physics",
    "Modal Logic & Metaphysics",
    "Philosophy of Mind & Cognitive Science",
    "Ethics & Value Theory",
    "Historical & Textual Criticism",
    "Epistemology & Meta-Philosophy"
]

# Multi-criteria Worldview Evaluation Dimensions (14 explicit dimensions)
WORLDVIEW_EVALUATION_CRITERIA = [
    "metaphysical_coherence",
    "explanatory_scope",
    "parsimony_simplicity",
    "empirical_compatibility",
    "consciousness_explanation",
    "cosmological_explanation",
    "moral_fact_grounding",
    "fine_tuning_account",
    "problem_of_evil_resolution",
    "epistemic_modesty",
    "historical_textual_support",
    "internal_consistency",
    "controversial_assumptions",
    "unresolved_core_problems"
]
WORLDVIEW_CRITERIA = WORLDVIEW_EVALUATION_CRITERIA

# Mapping of Research Stages to primary propositions investigated
STAGE_PROPOSITION_MAP: Dict[str, str] = {
    "STAGE_1_EXISTENCE": "P1",
    "STAGE_2_COSMOLOGY": "P1",
    "STAGE_3_NECESSITY_CONTINGENCY": "P1",
    "STAGE_4_NECESSARY_REALITY": "P1",
    "STAGE_5_MIND": "P2",
    "STAGE_6_PERSONAL_GOD": "P3",
    "STAGE_7_DIVINE_ATTRIBUTES": "P4",
    "STAGE_8_MORALITY": "P5",
    "STAGE_9_EVIL": "P6",
    "STAGE_10_REVELATION": "P7",
    "STAGE_11_COMPARATIVE_RELIGION": "P8",
    "STAGE_12_FINAL_COMPARISON": "ALL"
}

# Storage paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RESEARCH_HISTORY_DIR = os.path.join(DATA_DIR, "research_history")
EVIDENCE_DIR = os.path.join(DATA_DIR, "evidence")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
DB_PATH = os.path.join(DATA_DIR, "ultimate_reality.db")

# Rate limit & Free-tier backoff defaults
INITIAL_RETRY_DELAY_SEC = 5
MAX_RETRY_DELAY_SEC = 120
BACKOFF_FACTOR = 2.0
MAX_RETRIES = 5
MAX_PROMPT_TOKENS_FREE = 8000  # Conservative limit to prevent HTTP 413 context explosion

# Research Stages Enum
class ResearchStage(str, Enum):
    STAGE_1_EXISTENCE = "STAGE_1_EXISTENCE"
    STAGE_2_COSMOLOGY = "STAGE_2_COSMOLOGY"
    STAGE_3_NECESSITY_CONTINGENCY = "STAGE_3_NECESSITY_CONTINGENCY"
    STAGE_4_NECESSARY_REALITY = "STAGE_4_NECESSARY_REALITY"
    STAGE_5_MIND = "STAGE_5_MIND"
    STAGE_6_PERSONAL_GOD = "STAGE_6_PERSONAL_GOD"
    STAGE_7_DIVINE_ATTRIBUTES = "STAGE_7_DIVINE_ATTRIBUTES"
    STAGE_8_MORALITY = "STAGE_8_MORALITY"
    STAGE_9_EVIL = "STAGE_9_EVIL"
    STAGE_10_REVELATION = "STAGE_10_REVELATION"
    STAGE_11_COMPARATIVE_RELIGION = "STAGE_11_COMPARATIVE_RELIGION"
    STAGE_12_FINAL_COMPARISON = "STAGE_12_FINAL_COMPARISON"

STAGE_DESCRIPTIONS: Dict[ResearchStage, str] = {
    ResearchStage.STAGE_1_EXISTENCE: "Why does anything exist rather than absolute nothingness? Brute facts vs explanatory necessity.",
    ResearchStage.STAGE_2_COSMOLOGY: "Big Bang, past-eternal universe models, BGV theorem, quantum cosmology, multiverse theories.",
    ResearchStage.STAGE_3_NECESSITY_CONTINGENCY: "Contingent vs necessary existence, Principle of Sufficient Reason, infinite causal vs explanatory regresses.",
    ResearchStage.STAGE_4_NECESSARY_REALITY: "Inferring minimal properties of a necessary foundation (timeless, spaceless, immaterial, simple, singular, powerful).",
    ResearchStage.STAGE_5_MIND: "Physicalism, dualism, idealism, panpsychism, cosmopsychism, neutral monism, and the origin of consciousness.",
    ResearchStage.STAGE_6_PERSONAL_GOD: "Does ultimate intelligence imply personhood, agency, and intentionality vs impersonal order?",
    ResearchStage.STAGE_7_DIVINE_ATTRIBUTES: "Internal logical compatibility of omnipotence, omniscience, moral perfection, simplicity, aseity.",
    ResearchStage.STAGE_8_MORALITY: "Moral realism, objective moral values, Platonic realism vs Divine Command Theory vs natural evolution.",
    ResearchStage.STAGE_9_EVIL: "Logical & evidential problems of evil, natural & animal suffering, free will defense, skeptical theism.",
    ResearchStage.STAGE_10_REVELATION: "Epistemology of divine revelation, distinguishing genuine revelation from mythology or human invention.",
    ResearchStage.STAGE_11_COMPARATIVE_RELIGION: "Context-sensitive research across internally diverse religious, Indigenous, and philosophical traditions, including Christian, Islamic, Jewish, Hindu, Buddhist, Taoist, Jain, Sikh, Zoroastrian, African, and nonreligious schools.",
    ResearchStage.STAGE_12_FINAL_COMPARISON: "Holistic evaluation across explanatory power, logical coherence, parsimony, and total evidence matrix."
}

# Confidence Levels
class ConfidenceLevel(str, Enum):
    ESTABLISHED = "ESTABLISHED"
    VERY_STRONGLY_SUPPORTED = "VERY_STRONGLY_SUPPORTED"
    STRONGLY_SUPPORTED = "STRONGLY_SUPPORTED"
    SUPPORTED = "SUPPORTED"
    PLAUSIBLE = "PLAUSIBLE"
    CONTESTED = "CONTESTED"
    SPECULATIVE = "SPECULATIVE"
    UNDETERMINED = "UNDETERMINED"
    DISFAVORED = "DISFAVORED"
    STRONGLY_DISFAVORED = "STRONGLY_DISFAVORED"

# Worldviews to compare (Metaphysical Models + Historical/Religious Traditions evaluated independently)
WORLDVIEWS = [
    # Metaphysical Models
    "Classical Theism", "Neoplatonism", "Deism", "Secular Naturalism", "Agnosticism",
    "Pantheism", "Panentheism", "Idealism", "Cosmopsychism", "Panpsychism",
    "Neutral Monism", "Platonic Realism", "Aristotelian Teleology", "Process Metaphysics",
    "Existentialism", "Pragmatism", "Marxist Materialism", "African Philosophical Traditions",
    "Indigenous Philosophical Traditions",
    # These are internally diverse families, not single positions.
    "Christian Traditions", "Islamic Traditions", "Jewish Traditions", "Hindu Traditions",
    "Buddhist Traditions", "Taoist Traditions", "Jain Traditions", "Sikh Traditions",
    "Zoroastrian Traditions", "Shinto Traditions", "Confucian Traditions",
    "Indigenous Religious Traditions"
]

def validate_free_mode(model_name: str, provider: str) -> bool:
    """Enforces absolute $0 budget verification."""
    if not FREE_MODE:
        raise ValueError("FREE_MODE must be enabled for $0 budget requirement!")
    
    for prob in PROHIBITED_MODELS:
        if prob in model_name.lower():
            raise ValueError(f"Prohibited paid/OpenAI model detected: {model_name}. FREE_MODE enforces $0 budget!")
            
    if "openai" in provider.lower():
        raise ValueError("OpenAI provider is strictly forbidden!")
        
    return True

def ensure_directories():
    """Automatically creates necessary project directories."""
    for path in [DATA_DIR, RESEARCH_HISTORY_DIR, EVIDENCE_DIR, REPORTS_DIR, LOGS_DIR]:
        os.makedirs(path, exist_ok=True)

# Ensure folders exist on import
ensure_directories()
