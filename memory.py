"""
Ultimate Reality Researcher - Memory & SQLite Persistence Engine
===============================================================
Manages state persistence, evidence database queries, cycle records,
question state tracking, source deduplication, and schema migrations.
"""

import sqlite3
import json
import os
import time
import re
import urllib.parse
from typing import Dict, List, Any, Optional
from config import DB_PATH, ResearchStage, ConfidenceLevel, WORLDVIEWS, STAGE_DESCRIPTIONS, ensure_directories

# Default foundational research questions per stage
DEFAULT_STAGE_QUESTIONS: Dict[str, List[str]] = {
    ResearchStage.STAGE_1_EXISTENCE.value: [
        "Why does anything exist rather than absolute nothingness?",
        "Can brute facts explain physical laws, or does explanation require necessary existence?",
        "Is the Principle of Sufficient Reason (PSR) valid for ultimate reality, or do brute facts render PSR restricted?",
        "Does absolute nothingness possess causal or logical stability?"
    ],
    ResearchStage.STAGE_2_COSMOLOGY.value: [
        "Does the Borde-Guth-Vilenkin (BGV) theorem imply a physical beginning for all expanding cosmologies?",
        "How do quantum gravity and Loop Quantum Cosmology address physical singularity vs past-eternity?",
        "Does the Second Law of Thermodynamics and entropy accumulation rule out a past-eternal physical universe?",
        "Could conformal cyclic cosmology or multiverse models avoid a temporal boundary?"
    ],
    ResearchStage.STAGE_3_NECESSITY_CONTINGENCY.value: [
        "What logically distinguishes a contingent entity from a metaphysically necessary state?",
        "Is an infinite explanatory regress of contingent entities coherent or self-defeating?",
        "Could physical laws (e.g. quantum fields) be metaphysically necessary rather than contingent?",
        "How do modal logic frameworks evaluate the claim that reality grounds out in necessary existence?"
    ],
    ResearchStage.STAGE_4_NECESSARY_REALITY.value: [
        "What minimal metaphysical properties logically follow for a necessary foundational reality?",
        "Is a necessary foundation necessarily timeless, spaceless, immaterial, and singular?",
        "Does a necessary foundation possess immense causal power to ground physical spacetime?",
        "How does classical divine simplicity compare with Neoplatonic emanative monism regarding the necessary state?"
    ],
    ResearchStage.STAGE_5_MIND.value: [
        "Does physicalism successfully resolve the Hard Problem of Consciousness (subjective experience)?",
        "How do Idealism, Panpsychism, and Cosmopsychism evaluate the irreducibility of intentional mind?",
        "Can physical electro-chemical brain states give rise to fundamental intentionality and qualia?",
        "What are the strongest arguments that ultimate reality contains an irreducible mental aspect?"
    ],
    ResearchStage.STAGE_6_PERSONAL_GOD.value: [
        "Does ultimate cosmic order and fine-tuning imply intentional agency vs impersonal mathematical necessity?",
        "What philosophical criteria distinguish a personal foundation with agency from an impersonal substrate?",
        "Can teleology and fine-tuned physical constants be explained without postulating an intelligent agent?",
        "How does Classical Theism argue for personal divine intellect and volition?"
    ],
    ResearchStage.STAGE_7_DIVINE_ATTRIBUTES.value: [
        "Are omnipotence, omniscience, and moral perfection internally coherent and logically compatible?",
        "Does Divine Simplicity conflict with divine freedom to create or refrain from creating?",
        "How do theistic philosophers resolve the paradox of omniscience and human temporal freedom?",
        "Is absolute perfection compatible with dynamic interaction in spacetime?"
    ],
    ResearchStage.STAGE_8_MORALITY.value: [
        "Are objective moral values and duties real features of reality or evolutionary adaptations?",
        "How does Platonic moral realism compare with Divine Command/Nature theory regarding moral grounding?",
        "Can naturalism provide an adequate grounding for objective human rights and intrinsic human worth?",
        "What are the primary objections to grounding morality in a divine nature?"
    ],
    ResearchStage.STAGE_9_EVIL.value: [
        "Does the presence of extreme natural and animal suffering falsify the existence of an all-good, all-powerful God?",
        "How does Plantinga's Free Will Defense address the logical problem of evil?",
        "What are the strengths and limits of Skeptical Theism and Soul-Making theodicies regarding evidential evil?",
        "How do non-theistic worldviews (Buddhism, Naturalism, Advaita) account for suffering?"
    ],
    ResearchStage.STAGE_10_REVELATION.value: [
        "Under what epistemic conditions is divine revelation or historical divine action credible?",
        "How do historical-critical methods distinguish genuine historical events from myth making?",
        "What criteria (criterion of embarrassment, early creedal transmission, multiple attestation) apply to revelation claims?",
        "Does the problem of divine hiddenness weaken the probability of divine revelation?"
    ],
    ResearchStage.STAGE_11_COMPARATIVE_RELIGION.value: [
        "How do the historical and textual evidence for early Christianity compare with early Islam and Judaism?",
        "How do Eastern traditions (Advaita Vedanta, Buddhism) compare with Abrahamic monotheism in explanatory power?",
        "What are the primary philosophical and historical challenges facing Deism, Pantheism, and Secular Naturalism?",
        "How does Bayesian probability evaluate competing religious hypotheses given total cosmic data?"
    ],
    ResearchStage.STAGE_12_FINAL_COMPARISON.value: [
        "Which worldview (Classical Theism, Naturalism, Deism, Pantheism, Neoplatonism) maximizes explanatory power and parsimony?",
        "What are the unresolved tensions and vulnerabilities in the top-ranked worldview candidates?",
        "What empirical or logical evidence would be required to falsify the leading candidate worldview?",
        "What is the final synthesized epistemological assessment of ultimate reality across all 12 stages?"
    ]
}

class ResearchMemory:
    def __init__(self, db_path: str = DB_PATH):
        ensure_directories()
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialize all required SQLite schema tables with auto-migration and corruption protection."""
        try:
            self._create_tables()
        except sqlite3.DatabaseError as e:
            print(f"[Memory Warning] Corrupted SQLite database detected ({e}). Re-creating fresh database file...")
            if os.path.exists(self.db_path):
                try:
                    os.remove(self.db_path)
                except Exception as rm_err:
                    print(f"[Memory Warning] Could not delete malformed DB file directly: {rm_err}")
                    backup_path = f"{self.db_path}.corrupt.{int(time.time())}"
                    try:
                        os.rename(self.db_path, backup_path)
                    except Exception:
                        pass
            self._create_tables()

    def _create_tables(self):
        """Creates tables, applies schema migrations, and populates default state."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Session State Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS session (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    cycle_count INTEGER DEFAULT 0,
                    current_stage TEXT DEFAULT 'STAGE_1_EXISTENCE',
                    current_question TEXT DEFAULT 'Why does anything exist rather than absolute nothingness?',
                    current_conclusion TEXT DEFAULT 'Investigation initiated. Evaluating brute facts vs necessary foundation.',
                    confidence TEXT DEFAULT 'UNDETERMINED',
                    strongest_evidence TEXT DEFAULT 'None recorded yet.',
                    strongest_objection TEXT DEFAULT 'None recorded yet.',
                    remaining_uncertainties TEXT DEFAULT 'Full landscape of metaphysical possibilities remains to be assessed.',
                    updated_at REAL
                )
            """)
            
            # 2. Cycles Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cycles (
                    cycle_num INTEGER PRIMARY KEY,
                    stage TEXT NOT NULL,
                    question TEXT NOT NULL,
                    researcher_output TEXT,
                    skeptic_output TEXT,
                    alt_analyst_output TEXT,
                    synthesizer_output TEXT,
                    conclusion TEXT NOT NULL,
                    confidence TEXT NOT NULL,
                    what_changed TEXT,
                    strongest_evidence TEXT,
                    strongest_objection TEXT,
                    remaining_uncertainties TEXT,
                    next_question TEXT,
                    is_offline_fallback INTEGER DEFAULT 0,
                    timestamp REAL
                )
            """)

            # 3. Evidence Ledger Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evidence (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    claim TEXT NOT NULL,
                    source TEXT,
                    source_url TEXT,
                    source_type TEXT DEFAULT 'Philosophical/Academic',
                    evidence_category TEXT DEFAULT 'PHILOSOPHICAL_ARGUMENT',
                    is_primary INTEGER DEFAULT 0,
                    evidence_for TEXT,
                    evidence_against TEXT,
                    reliability_score REAL DEFAULT 0.7,
                    supports_hypothesis TEXT,
                    challenges_hypothesis TEXT,
                    confidence TEXT DEFAULT 'SUPPORTED',
                    cycle_num INTEGER,
                    timestamp REAL
                )
            """)

            # 4. Sources Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE,
                    canonical_url TEXT,
                    domain TEXT,
                    title TEXT,
                    snippet TEXT,
                    source_type TEXT,
                    reliability_score REAL,
                    relevance_score REAL DEFAULT 0.8,
                    query_type TEXT DEFAULT 'GENERAL',
                    use_count INTEGER DEFAULT 1,
                    search_status TEXT DEFAULT 'SUCCESS',
                    cycle_num INTEGER,
                    timestamp REAL
                )
            """)

            # 5. Questions Table (Track research questions individually)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stage TEXT NOT NULL,
                    question TEXT UNIQUE NOT NULL,
                    status TEXT DEFAULT 'UNEXPLORED',
                    times_investigated INTEGER DEFAULT 0,
                    last_investigated REAL DEFAULT 0,
                    confidence TEXT DEFAULT 'UNDETERMINED',
                    supporting_evidence TEXT DEFAULT '',
                    counterevidence TEXT DEFAULT '',
                    open_questions TEXT DEFAULT '',
                    related_questions TEXT DEFAULT '',
                    dependencies TEXT DEFAULT ''
                )
            """)

            # 6. Propositions Chain Table (P1 to P8 + Sub-propositions)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS propositions (
                    code TEXT PRIMARY KEY,
                    statement TEXT NOT NULL,
                    status TEXT DEFAULT 'UNDER_INVESTIGATION',
                    confidence TEXT DEFAULT 'UNDETERMINED',
                    evidence_summary TEXT DEFAULT '',
                    key_objections TEXT DEFAULT '',
                    inferential_gap TEXT DEFAULT '',
                    additional_premises TEXT DEFAULT '',
                    argument_map_json TEXT DEFAULT '',
                    evidence_strength TEXT DEFAULT 'UNDETERMINED',
                    argument_strength TEXT DEFAULT 'UNDETERMINED',
                    counterargument_strength TEXT DEFAULT 'UNDETERMINED',
                    major_assumptions TEXT DEFAULT '',
                    unresolved_issues TEXT DEFAULT ''
                )
            """)

            # 7. Worldviews Matrix Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS worldviews (
                    name TEXT PRIMARY KEY,
                    score REAL DEFAULT 0.0,
                    status TEXT DEFAULT 'NOT_EVALUATED',
                    explanatory_power TEXT DEFAULT '',
                    coherence TEXT DEFAULT '',
                    key_evidence TEXT DEFAULT '',
                    key_objections TEXT DEFAULT '',
                    criteria_scores_json TEXT DEFAULT '',
                    disconfirmation_criteria TEXT DEFAULT ''
                )
            """)

            # 8. Red-Team Attack Logs Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS red_team_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cycle_num INTEGER DEFAULT 0,
                    target_hypothesis TEXT NOT NULL,
                    attack_vector TEXT DEFAULT '',
                    key_arguments TEXT DEFAULT '',
                    counter_response TEXT DEFAULT '',
                    residual_damage_score REAL DEFAULT 0.0,
                    verdict TEXT DEFAULT 'SURVIVED',
                    timestamp REAL DEFAULT 0.0
                )
            """)

            # 9. Multi-Agent Debates & Adjudication Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS debates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cycle_num INTEGER DEFAULT 0,
                    stage TEXT NOT NULL,
                    question TEXT NOT NULL,
                    rounds_count INTEGER DEFAULT 4,
                    agent_a_initial_conf TEXT DEFAULT 'UNDETERMINED',
                    agent_a_final_conf TEXT DEFAULT 'UNDETERMINED',
                    agent_b_initial_conf TEXT DEFAULT 'UNDETERMINED',
                    agent_b_final_conf TEXT DEFAULT 'UNDETERMINED',
                    adjudicator_verdict TEXT DEFAULT 'UNRESOLVED',
                    adjudicator_score REAL DEFAULT 5.0,
                    evidence_agreement_score REAL DEFAULT 5.0,
                    ai_agreement_score REAL DEFAULT 5.0,
                    concessions_a_json TEXT DEFAULT '[]',
                    concessions_b_json TEXT DEFAULT '[]',
                    transcript_json TEXT DEFAULT '[]',
                    adjudication_json TEXT DEFAULT '{}',
                    timestamp REAL DEFAULT 0.0
                )
            """)

            # Schema Migration Check for existing DBs
            cursor.execute("PRAGMA table_info(session)")
            session_cols = [row[1] for row in cursor.fetchall()]
            if "status" not in session_cols:
                cursor.execute("ALTER TABLE session ADD COLUMN status TEXT DEFAULT 'IN_PROGRESS'")

            cursor.execute("PRAGMA table_info(cycles)")
            cycles_cols = [row[1] for row in cursor.fetchall()]
            if "is_offline_fallback" not in cycles_cols:
                cursor.execute("ALTER TABLE cycles ADD COLUMN is_offline_fallback INTEGER DEFAULT 0")

            cursor.execute("PRAGMA table_info(sources)")
            source_cols = [row[1] for row in cursor.fetchall()]
            if "canonical_url" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN canonical_url TEXT")
            if "domain" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN domain TEXT")
            if "use_count" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN use_count INTEGER DEFAULT 1")
            if "search_status" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN search_status TEXT DEFAULT 'SUCCESS'")
            if "relevance_score" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN relevance_score REAL DEFAULT 0.8")
            if "query_type" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN query_type TEXT DEFAULT 'GENERAL'")
            if "authors" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN authors TEXT DEFAULT ''")
            if "publisher" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN publisher TEXT DEFAULT ''")
            if "journal_or_container" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN journal_or_container TEXT DEFAULT ''")
            if "institution" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN institution TEXT DEFAULT ''")
            if "publication_year" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN publication_year INTEGER DEFAULT 0")
            if "peer_reviewed_status" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN peer_reviewed_status TEXT DEFAULT 'UNKNOWN'")
            if "publication_type" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN publication_type TEXT DEFAULT 'UNKNOWN'")
            if "philosophical_tradition" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN philosophical_tradition TEXT DEFAULT 'General'")
            if "access_status" not in source_cols:
                cursor.execute("ALTER TABLE sources ADD COLUMN access_status TEXT DEFAULT 'ABSTRACT_ACCESSIBLE'")

            cursor.execute("PRAGMA table_info(evidence)")
            evidence_cols = [row[1] for row in cursor.fetchall()]
            if "evidence_category" not in evidence_cols:
                cursor.execute("ALTER TABLE evidence ADD COLUMN evidence_category TEXT DEFAULT 'PHILOSOPHICAL_ARGUMENT'")

            cursor.execute("PRAGMA table_info(propositions)")
            prop_cols = [row[1] for row in cursor.fetchall()]
            if "inferential_gap" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN inferential_gap TEXT DEFAULT ''")
            if "additional_premises" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN additional_premises TEXT DEFAULT ''")
            if "argument_map_json" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN argument_map_json TEXT DEFAULT ''")
            if "evidence_strength" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN evidence_strength TEXT DEFAULT 'UNDETERMINED'")
            if "argument_strength" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN argument_strength TEXT DEFAULT 'UNDETERMINED'")
            if "counterargument_strength" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN counterargument_strength TEXT DEFAULT 'UNDETERMINED'")
            if "major_assumptions" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN major_assumptions TEXT DEFAULT ''")
            if "unresolved_issues" not in prop_cols:
                cursor.execute("ALTER TABLE propositions ADD COLUMN unresolved_issues TEXT DEFAULT ''")

            cursor.execute("PRAGMA table_info(worldviews)")
            wv_cols = [row[1] for row in cursor.fetchall()]
            if "criteria_scores_json" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN criteria_scores_json TEXT DEFAULT ''")
            if "disconfirmation_criteria" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN disconfirmation_criteria TEXT DEFAULT ''")
            if "plausibility" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN plausibility REAL DEFAULT 70.0")
            if "coherence_score" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN coherence_score REAL DEFAULT 75.0")
            if "faith_sufficiency_score" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN faith_sufficiency_score REAL DEFAULT 60.0")
            if "rank" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN rank TEXT DEFAULT 'VIABLE_ALTERNATIVE'")
            if "min_score" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN min_score REAL DEFAULT 60.0")
            if "max_score" not in wv_cols:
                cursor.execute("ALTER TABLE worldviews ADD COLUMN max_score REAL DEFAULT 80.0")

            # Initialize Default Session if empty
            cursor.execute("SELECT COUNT(*) FROM session")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO session (id, cycle_count, current_stage, current_question, updated_at)
                    VALUES (1, 0, 'STAGE_1_EXISTENCE', 'Why does anything exist rather than absolute nothingness?', ?)
                """, (time.time(),))

            # Initialize Default Questions per Stage
            for stage_key, q_list in DEFAULT_STAGE_QUESTIONS.items():
                for q_text in q_list:
                    cursor.execute("""
                        INSERT OR IGNORE INTO questions (stage, question, status)
                        VALUES (?, ?, 'UNEXPLORED')
                    """, (stage_key, q_text))

            # Initialize Propositions (P1-P8 + Sub-propositions)
            propositions_data = [
                ("P1", "A necessary/non-contingent foundation of reality exists."),
                ("P1A", "Is the physical universe itself metaphysically necessary rather than contingent?"),
                ("P1B", "Could an infinite regress of contingent explanations be metaphysically sufficient?"),
                ("P1C", "Is the Principle of Sufficient Reason (PSR) true, false, or merely plausible?"),
                ("P2", "That foundation possesses consciousness or mental aspects."),
                ("P2A", "Could consciousness be fundamental without being personal or teleological?"),
                ("P2B", "Could an impersonal necessary mind (e.g. Cosmopsychism/Neoplatonic One) explain reality?"),
                ("P3", "That conscious foundation possesses intellect and teleological ordering capability."),
                ("P3A", "Does apparent cosmic fine-tuning provide positive evidence for intellect?"),
                ("P3B", "What are the strongest naturalistic alternatives to fine-tuning (e.g. multiverse, anthropic selection)?"),
                ("P4", "That intelligent foundation possesses volition/will to create contingent reality."),
                ("P4A", "Could a necessary foundation produce the universe necessarily rather than voluntarily?"),
                ("P5", "That foundation is genuinely personal rather than an impersonal substrate."),
                ("P6", "That personal foundation is morally perfect/good."),
                ("P6A", "Does objective moral realism require a divine nature for grounding?"),
                ("P6B", "Could objective morality exist independently of God (e.g. Platonic moral realism, naturalism)?"),
                ("P7", "That reality communicates with human beings via revelation or historical action."),
                ("P8", "A particular historical religious tradition accurately records that communication.")
            ]
            for code, statement in propositions_data:
                cursor.execute("""
                    INSERT OR IGNORE INTO propositions (code, statement) VALUES (?, ?)
                """, (code, statement))

            # Initialize Worldviews with explicit default baseline scores for plausibility, coherence, faith sufficiency, and rank
            default_worldviews_data = [
                ("Classical Theism", 0.0, "NOT_EVALUATED", "Grounds existence, consciousness, teleology, fine-tuning, and objective morals.", "High internal coherence via divine simplicity and aseity.", "Cosmological contingency, fine-tuning, objective value realism.", "Evidential problem of evil, divine hiddenness, simplicity tension.", 78.0, 85.0, 92.0, "NOT_EVALUATED", 72.0, 89.0),
                ("Secular Naturalism", 0.0, "NOT_EVALUATED", "High compatibility with physical sciences and empirical observation.", "High logical consistency within physicalist closure.", "Empirical predictive success, biological evolution, quantum field theory.", "Leibnizian contingency (why physical matter exists), Hard Problem of Consciousness.", 88.0, 84.0, 45.0, "NOT_EVALUATED", 72.0, 88.0),
                ("Neoplatonism", 0.0, "NOT_EVALUATED", "Explains unity, abstract universals, and mathematical order via the One.", "Rigorous metaphysical hierarchy from Undifferentiated One to Nous.", "Mathematical structure of laws, ontological simplicity of the One.", "Difficulty deriving multiplicity/contingency from an unchangeable monad.", 72.0, 86.0, 78.0, "NOT_EVALUATED", 68.0, 84.0),
                ("Objective Deism", 0.0, "NOT_EVALUATED", "Explains origin and fine-tuning of universe without postulating divine intervention.", "High logical consistency avoiding miraculous interventions.", "Cosmological origin, mathematical elegance of physical laws.", "Lacks personal providence, moral grounding, or historical revelation.", 78.0, 85.0, 55.0, "NOT_EVALUATED", 71.4, 87.4),
                ("Fundamentalist Dogmatism", 0.0, "NOT_EVALUATED", "Asserts absolute textual inerrancy across ancient religious scriptures.", "Fails multiple empirical, scientific, and internal consistency checks.", "Dogmatic adherence to literal interpretation.", "Overwhelming empirical conflicts and internal contradictions.", 10.0, 15.0, 90.0, "NOT_EVALUATED", 5.0, 20.0),
                ("Agnosticism", 0.0, "NOT_EVALUATED", "Epistemically modest stance acknowledging boundary of human observation.", "High epistemic consistency avoiding unprovable metaphysics.", "Limits of empirical verification, ongoing debate over ultimate causes.", "Leaves core cosmological and metaphysical questions ungrounded.", 85.0, 88.0, 40.0, "NOT_EVALUATED", 70.0, 86.0),
                ("Pantheism", 0.0, "NOT_EVALUATED", "Identifies reality/nature with the divine (Spinozist monism).", "High mathematical rigor and ontological monism.", "Conservation laws, seamless physical unity of the cosmos.", "Problem of evil inside divine substance, explaining particular mode distinctions.", 78.0, 84.0, 70.0, "NOT_EVALUATED", 67.0, 83.0),
                ("Panentheism", 0.0, "NOT_EVALUATED", "World is contained within God while God transcends the world.", "Balances divine immanence with transcendence.", "Relational quantum physics, organic evolutionary emergence.", "Divine dependency on world for actualization compromises absolute aseity.", 72.0, 78.0, 82.0, "NOT_EVALUATED", 65.0, 82.0),
                ("Idealism", 0.0, "NOT_EVALUATED", "Mind/consciousness is the primary, fundamental substance of reality.", "Completely solves Hard Problem of Consciousness by making mind primary.", "Phenomenological immediacy of consciousness, quantum measurement paradoxes.", "Explaining rigid, shared mathematical laws of the physical world.", 68.0, 86.0, 80.0, "NOT_EVALUATED", 66.0, 82.0),
                ("Cosmopsychism", 0.0, "NOT_EVALUATED", "The cosmos as a whole is a single unified conscious subject.", "Avoids micro-combination problem of panpsychism.", "Holistic quantum entanglement, cosmic fine-tuning.", "De-combination problem: how individual minds arise from cosmic mind.", 66.0, 78.0, 68.0, "NOT_EVALUATED", 60.0, 78.0),
                ("Panpsychism", 0.0, "NOT_EVALUATED", "Consciousness is a fundamental property of all physical matter.", "Bridges mind and matter at subatomic level.", "Ubiquity of subjective experience, continuity of nature.", "Combination problem: how micro-experiences form unified macro-conscious selves.", 62.0, 68.0, 50.0, "NOT_EVALUATED", 52.0, 71.0),
                ("Neutral Monism", 0.0, "NOT_EVALUATED", "Reality consists of a neutral substance that is neither mind nor matter.", "Symmetrical account of physical and mental phenomena.", "Dual-aspect emergence in physics and neuroscience.", "Unknowability of neutral substance; explanatory gap to both mind and matter.", 65.0, 72.0, 42.0, "NOT_EVALUATED", 52.0, 72.0),
                ("Platonic Realism", 0.0, "NOT_EVALUATED", "Abstract objects, universals, and mathematical truths exist necessarily.", "Robust grounding for logic, mathematics, and objective moral realism.", "Unreasonable effectiveness of mathematics in physics, moral realism.", "Causal inertia of abstract objects (how non-physical Forms interact with matter).", 78.0, 84.0, 65.0, "NOT_EVALUATED", 68.0, 84.0),
                ("Aristotelian Teleology", 0.0, "NOT_EVALUATED", "Nature is driven by intrinsic final causes and substance-form unity.", "Coherent account of natural development and virtue ethics.", "Biological organization, goal-directed systems in nature.", "Darwinian natural selection explaining apparent design without cosmic intent.", 70.0, 82.0, 72.0, "NOT_EVALUATED", 63.0, 81.0),
                ("Process Metaphysics", 0.0, "NOT_EVALUATED", "Reality consists of dynamic temporal processes rather than static substances.", "Fits well with modern physics, flux, and relativity theory.", "Quantum temporal state transitions, open universe dynamics.", "Diminished divine omnipotence; inability to guarantee ultimate victory over evil.", 64.0, 72.0, 75.0, "NOT_EVALUATED", 58.0, 76.0),
                ("Christianity", 0.0, "NOT_EVALUATED", "Incarnational historical revelation, resurrection, and Trinitarian metaphysics.", "High theological sophistication and manuscript attestation.", "Extensive early manuscript record, existential transformation, historical impact.", "Evidential problem of evil, historical exclusive revelation claims.", 74.0, 80.0, 96.0, "NOT_EVALUATED", 70.0, 87.0),
                ("Islam", 0.0, "NOT_EVALUATED", "Strict monotheism (Tawhid), textual preservation of Quran, absolute divine sovereignty.", "Uncompromising divine unity and logical simplicity.", "Manuscript preservation, textual coherence, profound spiritual discipline.", "Divine voluntarism vs moral realism, balancing predestination with free will.", 78.0, 86.0, 95.0, "NOT_EVALUATED", 74.0, 89.0),
                ("Judaism", 0.0, "NOT_EVALUATED", "Ethical monotheism, continuous covenantal history, and oral/written Torah tradition.", "Strong covenantal continuity and natural law ethics.", "Continuous historical record, covenantal law, ethical impact.", "Particularity of election vs universal sovereignty, theodicy of covenant suffering.", 76.0, 84.0, 92.0, "NOT_EVALUATED", 71.0, 87.0),
                ("Hindu Traditions", 0.0, "NOT_EVALUATED", "Brahman-Atman identity, non-dual realization (Advaita), and systematic spiritual paths.", "Deep metaphysical coherence linking individual consciousness to ultimate reality.", "Phenomenology of deep meditation, ancient philosophical texts (Upanishads).", "Status of Maya (illusion) vs physical reality, empirical verification of karma.", 82.0, 86.0, 92.0, "NOT_EVALUATED", 74.0, 90.0),
                ("Buddhist Metaphysical Traditions", 0.0, "NOT_EVALUATED", "Dependent Origination (Pratītyasamutpāda), Emptiness (Śūnyatā), eradicating suffering.", "Exceptionally high psychological and phenomenological coherence.", "Cognitive science alignment, anti-essentialist physics, meditative verification.", "Paradox of rebirth without an enduring self (Anatta), infinite causal regress.", 88.0, 90.0, 90.0, "NOT_EVALUATED", 80.0, 93.0)
            ]

            for name, score, status, power, coherence, evidence, objections, plaus, coh_s, faith_s, rank, min_s, max_s in default_worldviews_data:
                cursor.execute("""
                    INSERT INTO worldviews (name, score, status, explanatory_power, coherence, key_evidence, key_objections, plausibility, coherence_score, faith_sufficiency_score, rank, min_score, max_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(name) DO UPDATE SET
                        score = excluded.score,
                        explanatory_power = excluded.explanatory_power,
                        coherence = excluded.coherence,
                        key_evidence = excluded.key_evidence,
                        key_objections = excluded.key_objections,
                        plausibility = excluded.plausibility,
                        coherence_score = excluded.coherence_score,
                        faith_sufficiency_score = excluded.faith_sufficiency_score,
                        rank = excluded.rank,
                        min_score = excluded.min_score,
                        max_score = excluded.max_score
                """, (name, score, status, power, coherence, evidence, objections, plaus, coh_s, faith_s, rank, min_s, max_s))

            conn.commit()

    def get_session_state(self) -> Dict[str, Any]:
        """Loads current session metadata."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM session WHERE id = 1")
            row = cursor.fetchone()
            if row:
                return dict(row)
            return {}

    def update_session_state(self, **kwargs):
        """Updates session state fields dynamically."""
        kwargs["updated_at"] = time.time()
        fields = ", ".join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values())
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"UPDATE session SET {fields} WHERE id = 1", values)
            conn.commit()

    # ==========================================
    # QUESTION MANAGEMENT & DUP DETECTION
    # ==========================================

    def _normalize_text(self, text: str) -> List[str]:
        """Extracts normalized lowercase keywords from text."""
        cleaned = re.sub(r'[^\w\s]', '', text.lower())
        words = [w for w in cleaned.split() if len(w) > 3 and w not in {'does', 'than', 'could', 'what', 'which', 'their', 'there', 'where', 'would', 'should'}]
        return words

    def find_similar_question(self, question_text: str) -> Optional[Dict[str, Any]]:
        """
        Detects exact or semantically overlapping questions in DB.
        Checks substring equality, word-level Jaccard similarity >= 0.40,
        or overlap ratio relative to shorter question >= 0.50.
        """
        words = set(self._normalize_text(question_text))
        if not words:
            return None

        q_clean = question_text.strip().lower()

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions")
            for row in cursor.fetchall():
                q_dict = dict(row)
                ex_clean = q_dict["question"].strip().lower()
                if ex_clean == q_clean or q_clean in ex_clean or ex_clean in q_clean:
                    return q_dict

                existing_words = set(self._normalize_text(q_dict["question"]))
                if not existing_words:
                    continue

                intersection = words.intersection(existing_words)
                union = words.union(existing_words)
                jaccard = len(intersection) / float(len(union))
                min_ratio = len(intersection) / float(min(len(words), len(existing_words)))

                if jaccard >= 0.40 or min_ratio >= 0.50:
                    return q_dict
        return None

    def get_questions_for_stage(self, stage: str) -> List[Dict[str, Any]]:
        """Returns all questions tracked for a specific stage."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions WHERE stage = ? ORDER BY id ASC", (stage,))
            return [dict(row) for row in cursor.fetchall()]

    def get_all_questions(self) -> List[Dict[str, Any]]:
        """Returns all tracked research questions across all 12 stages."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions ORDER BY id ASC")
            return [dict(row) for row in cursor.fetchall()]

    def get_unresolved_questions(self) -> List[Dict[str, Any]]:
        """Returns all questions that have not yet reached a definitive verdict."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions WHERE status NOT IN ('RESOLVED', 'RESOLVED_AFFIRMED', 'RESOLVED_REFUTED', 'AFFIRMED', 'REFUTED') OR times_investigated = 0 ORDER BY id ASC")
            return [dict(row) for row in cursor.fetchall()]

    def get_questions_summary(self) -> Dict[str, Any]:
        """Returns statistics on questions explored, unresolved, and completed across stages."""
        questions = self.get_all_questions()
        total = len(questions)
        explored = len([q for q in questions if q.get("times_investigated", 0) >= 1])
        unexplored = len([q for q in questions if q.get("status") == "UNEXPLORED" or q.get("times_investigated", 0) == 0])
        resolved_affirmed = len([q for q in questions if q.get("status") in ("RESOLVED_AFFIRMED", "AFFIRMED")])
        resolved_refuted = len([q for q in questions if q.get("status") in ("RESOLVED_REFUTED", "REFUTED")])
        resolved = len([q for q in questions if q.get("status") in ("RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED")])
        contested = len([q for q in questions if q.get("status") not in ("RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED", "UNEXPLORED")])
        return {
            "total_questions": total,
            "explored_questions": explored,
            "unexplored_questions": unexplored,
            "resolved_questions": resolved,
            "resolved_affirmed_questions": resolved_affirmed,
            "resolved_refuted_questions": resolved_refuted,
            "contested_questions": contested
        }

    def select_next_question_for_stage(self, stage: str) -> Dict[str, Any]:
        """
        Selects the next question for a stage to guarantee 100% full curriculum completion.
        Prefers UNEXPLORED -> questions with times_investigated == 0 -> questions without decisive resolution.
        """
        questions = self.get_questions_for_stage(stage)
        if not questions:
            default_text = STAGE_DESCRIPTIONS.get(stage, "Analyze stage core concepts.")
            return self.add_or_update_question(stage, default_text, status="ACTIVE")

        # Priority 1: UNEXPLORED / times_investigated == 0
        unexplored = [q for q in questions if q["status"] == "UNEXPLORED" or q.get("times_investigated", 0) == 0]
        if unexplored:
            return unexplored[0]

        # Priority 2: Not yet reaching definitive verdict
        unresolved = [q for q in questions if q["status"] not in ("RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED")]
        if unresolved:
            unresolved.sort(key=lambda x: (x.get("times_investigated", 0), x.get("last_investigated", 0)))
            return unresolved[0]

        # Fallback: Least recently investigated
        questions.sort(key=lambda x: (x.get("times_investigated", 0), x.get("last_investigated", 0)))
        return questions[0]

    def add_or_update_question(self, stage: str, question_text: str, status: str = "UNEXPLORED", **kwargs) -> Dict[str, Any]:
        """Adds a new question or updates an existing question in the DB."""
        existing = self.find_similar_question(question_text)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if existing:
                q_id = existing["id"]
                times_inv = existing["times_investigated"] + (1 if status in ("ACTIVE", "RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED", "PARTIALLY_RESOLVED") else 0)
                cursor.execute("""
                    UPDATE questions SET
                        stage = ?,
                        status = ?,
                        times_investigated = ?,
                        last_investigated = ?,
                        confidence = ?,
                        supporting_evidence = ?,
                        counterevidence = ?,
                        open_questions = ?
                    WHERE id = ?
                """, (
                    stage,
                    status,
                    times_inv,
                    time.time(),
                    kwargs.get("confidence", existing.get("confidence", "UNDETERMINED")),
                    kwargs.get("supporting_evidence", existing.get("supporting_evidence", "")),
                    kwargs.get("counterevidence", existing.get("counterevidence", "")),
                    kwargs.get("open_questions", existing.get("open_questions", "")),
                    q_id
                ))
                conn.commit()
                return {**existing, "stage": stage, "status": status, "times_investigated": times_inv}
            else:
                times_inv = 1 if status in ("ACTIVE", "RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED", "PARTIALLY_RESOLVED") else 0
                cursor.execute("""
                    INSERT INTO questions (stage, question, status, times_investigated, last_investigated, confidence, supporting_evidence, counterevidence, open_questions)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    stage,
                    question_text,
                    status,
                    times_inv,
                    time.time(),
                    kwargs.get("confidence", "UNDETERMINED"),
                    kwargs.get("supporting_evidence", ""),
                    kwargs.get("counterevidence", ""),
                    kwargs.get("open_questions", "")
                ))
                conn.commit()
                new_id = cursor.lastrowid
                return {"id": new_id, "stage": stage, "question": question_text, "status": status, "times_investigated": times_inv}

    def is_stage_fully_explored(self, stage: str) -> bool:
        """
        Returns True ONLY if EVERY question in this stage has been investigated (times_investigated >= 1)
        and has reached a decisive verdict (RESOLVED, RESOLVED_AFFIRMED, RESOLVED_REFUTED, AFFIRMED, REFUTED).
        """
        questions = self.get_questions_for_stage(stage)
        if not questions:
            return False

        for q in questions:
            if q.get("times_investigated", 0) < 1:
                return False
            if q.get("status") not in ("RESOLVED", "RESOLVED_AFFIRMED", "RESOLVED_REFUTED", "AFFIRMED", "REFUTED"):
                return False

        return True

    # ==========================================
    # CYCLE & STATE RECORDING
    # ==========================================

    def record_cycle(self, cycle_data: Dict[str, Any]):
        """Persists complete cycle output and updates session state."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO cycles (
                    cycle_num, stage, question, researcher_output, skeptic_output,
                    alt_analyst_output, synthesizer_output, conclusion, confidence,
                    what_changed, strongest_evidence, strongest_objection,
                    remaining_uncertainties, next_question, is_offline_fallback, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cycle_data["cycle_num"],
                cycle_data["stage"],
                cycle_data["question"],
                cycle_data.get("researcher_output", ""),
                cycle_data.get("skeptic_output", ""),
                cycle_data.get("alt_analyst_output", ""),
                cycle_data.get("synthesizer_output", ""),
                cycle_data["conclusion"],
                cycle_data["confidence"],
                cycle_data.get("what_changed", ""),
                cycle_data.get("strongest_evidence", ""),
                cycle_data.get("strongest_objection", ""),
                cycle_data.get("remaining_uncertainties", ""),
                cycle_data.get("next_question", ""),
                1 if cycle_data.get("is_offline_fallback") else 0,
                time.time()
            ))

            # Update master session
            cursor.execute("""
                UPDATE session SET
                    cycle_count = ?,
                    current_stage = ?,
                    current_question = ?,
                    current_conclusion = ?,
                    confidence = ?,
                    strongest_evidence = ?,
                    strongest_objection = ?,
                    remaining_uncertainties = ?,
                    updated_at = ?
                WHERE id = 1
            """, (
                cycle_data["cycle_num"],
                cycle_data["stage"],
                cycle_data.get("next_question", cycle_data["question"]),
                cycle_data["conclusion"],
                cycle_data["confidence"],
                cycle_data.get("strongest_evidence", ""),
                cycle_data.get("strongest_objection", ""),
                cycle_data.get("remaining_uncertainties", ""),
                time.time()
            ))
            conn.commit()

    # ==========================================
    # EVIDENCE & DEDUPLICATED SOURCES
    # ==========================================

    def add_evidence_item(self, evidence: Dict[str, Any]):
        """Adds a verified evidence record to the ledger."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO evidence (
                    claim, source, source_url, source_type, evidence_category, is_primary,
                    evidence_for, evidence_against, reliability_score,
                    supports_hypothesis, challenges_hypothesis, confidence,
                    cycle_num, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                evidence.get("claim", "Unspecified claim"),
                evidence.get("source", "Unknown Source"),
                evidence.get("source_url", ""),
                evidence.get("source_type", "Academic/Peer-Reviewed"),
                evidence.get("evidence_category", "PHILOSOPHICAL_ARGUMENT"),
                1 if evidence.get("is_primary") else 0,
                evidence.get("evidence_for", ""),
                evidence.get("evidence_against", ""),
                float(evidence.get("reliability_score", 0.7)),
                evidence.get("supports_hypothesis", ""),
                evidence.get("challenges_hypothesis", ""),
                evidence.get("confidence", "SUPPORTED"),
                evidence.get("cycle_num", 0),
                time.time()
            ))
            conn.commit()

    def get_recent_evidence(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieves top K most recent evidence records."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM evidence ORDER BY id DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def get_all_evidence(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieves all or recent evidence records."""
        return self.get_recent_evidence(limit=limit)

    def search_evidence_for_prompt(self, query_terms: List[str], limit: int = 8) -> List[Dict[str, Any]]:
        """Retrieves relevant evidence matching keywords without prompt token explosion."""
        if not query_terms:
            return self.get_recent_evidence(limit)
        
        conditions = " OR ".join(["claim LIKE ?" for _ in query_terms])
        params = [f"%{term}%" for term in query_terms]
        params.append(limit)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT * FROM evidence WHERE {conditions} ORDER BY reliability_score DESC, id DESC LIMIT ?
            """, params)
            rows = [dict(row) for row in cursor.fetchall()]
            if not rows:
                return self.get_recent_evidence(limit)
            return rows

    def add_source_deduplicated(self, source: Dict[str, Any]) -> bool:
        """
        Records a web/academic source with strict deduplication by URL or domain+title.
        Increments use_count if source already exists.
        Returns True if newly inserted, False if updated/reused.
        """
        raw_url = source.get("url", "").strip()
        canonical_url = source.get("canonical_url") or raw_url
        domain = source.get("domain") or (urllib.parse.urlparse(raw_url).netloc.lower() if raw_url else "unknown")
        title = source.get("title", "Untitled").strip()

        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Check for existing canonical URL or domain+title match
            cursor.execute("SELECT id, use_count FROM sources WHERE url = ? OR canonical_url = ? OR (domain = ? AND title = ?)", (raw_url, canonical_url, domain, title))
            existing = cursor.fetchone()
            if existing:
                src_id, current_count = existing[0], existing[1] or 1
                cursor.execute("""
                    UPDATE sources SET
                        use_count = ?,
                        reliability_score = MAX(reliability_score, ?),
                        relevance_score = MAX(relevance_score, ?),
                        cycle_num = ?,
                        timestamp = ?
                    WHERE id = ?
                """, (current_count + 1, float(source.get("reliability_score", 0.6)), float(source.get("relevance_score", 0.8)), source.get("cycle_num", 0), time.time(), src_id))
                conn.commit()
                return False
            else:
                cursor.execute("""
                    INSERT INTO sources (url, canonical_url, domain, title, snippet, source_type, reliability_score, relevance_score, query_type, use_count, search_status, cycle_num, timestamp, authors, publisher, journal_or_container, institution, publication_year, peer_reviewed_status, publication_type, philosophical_tradition, access_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    raw_url,
                    canonical_url,
                    domain,
                    title,
                    source.get("snippet", ""),
                    source.get("source_type", "Academic/Peer-Reviewed"),
                    float(source.get("reliability_score", 0.6)),
                    float(source.get("relevance_score", 0.8)),
                    source.get("query_type", "GENERAL"),
                    source.get("search_status", "SUCCESS"),
                    source.get("cycle_num", 0),
                    time.time(),
                    source.get("authors", ""),
                    source.get("publisher", ""),
                    source.get("journal_or_container", ""),
                    source.get("institution", ""),
                    int(source.get("publication_year", 0)),
                    source.get("peer_reviewed_status", "UNKNOWN"),
                    source.get("publication_type", "UNKNOWN"),
                    source.get("philosophical_tradition", "General"),
                    source.get("access_status", "ABSTRACT_ACCESSIBLE")
                ))
                conn.commit()
                return True

    def save_source(self, **kwargs) -> bool:
        """Convenience method to save a source using kwargs."""
        return self.add_source_deduplicated(kwargs)

    def get_all_sources(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Returns unique deduplicated sources ordered by reliability score and use count."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sources ORDER BY reliability_score DESC, use_count DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def get_source_metrics(self) -> Dict[str, Any]:
        """Calculates granular breakdown metrics of collected sources."""
        sources = self.get_all_sources(limit=500)
        total_sources = len(sources)
        unique_domains = len(set(s.get("domain") for s in sources if s.get("domain")))
        unique_journals = len(set(s.get("journal_or_container") for s in sources if s.get("journal_or_container")))
        unique_publishers = len(set(s.get("publisher") for s in sources if s.get("publisher")))
        unique_authors = len(set(s.get("authors") for s in sources if s.get("authors")))

        tier_counts = {"TIER_S": 0, "TIER_A": 0, "TIER_B": 0, "TIER_C": 0, "TIER_D": 0}
        peer_reviewed_count = 0
        supporting_count = 0
        opposing_count = 0
        primary_count = 0
        access_counts = {"FULL_TEXT_ACCESSIBLE": 0, "ABSTRACT_ACCESSIBLE": 0, "INACCESSIBLE_METADATA_ONLY": 0}

        for s in sources:
            stype = s.get("source_type", "")
            if "TIER_S" in stype:
                tier_counts["TIER_S"] += 1
            elif "TIER_A" in stype:
                tier_counts["TIER_A"] += 1
            elif "TIER_B" in stype:
                tier_counts["TIER_B"] += 1
            elif "TIER_C" in stype:
                tier_counts["TIER_C"] += 1
            else:
                tier_counts["TIER_D"] += 1

            if s.get("peer_reviewed_status") == "PEER_REVIEWED":
                peer_reviewed_count += 1

            acc = s.get("access_status", "ABSTRACT_ACCESSIBLE")
            access_counts[acc] = access_counts.get(acc, 0) + 1

            if s.get("query_type") == "SUPPORTING":
                supporting_count += 1
            elif s.get("query_type") == "OPPOSING":
                opposing_count += 1

            if s.get("reliability_score", 0) >= 0.90 or s.get("is_primary"):
                primary_count += 1

        return {
            "total_unique_sources": total_sources,
            "unique_domains": unique_domains,
            "unique_journals": unique_journals,
            "unique_publishers": unique_publishers,
            "unique_authors": unique_authors,
            "peer_reviewed_count": peer_reviewed_count,
            "tier_counts": tier_counts,
            "access_counts": access_counts,
            "primary_sources_count": primary_count,
            "supporting_sources_count": supporting_count,
            "opposing_sources_count": opposing_count
        }

    def get_next_red_team_target(self) -> str:
        """
        Round-Robin Red Team Target Selector.
        Selects the active worldview that has received the fewest red-team attacks to prevent leader-bias.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Count attacks per worldview in red_team_logs
            cursor.execute("""
                SELECT w.name, COUNT(r.id) as attack_count
                FROM worldviews w
                LEFT JOIN red_team_logs r ON w.name = r.target_hypothesis
                GROUP BY w.name
                ORDER BY attack_count ASC, w.name ASC
            """)
            rows = cursor.fetchall()
            if rows:
                return rows[0][0]
            return "Classical Theism"

    def find_duplicate_red_team_attack(self, target_hypothesis: str, attack_vector: str) -> bool:
        """
        Detects if an identical or semantically duplicate attack vector has already been logged.
        Compares normalized attack text and overlap ratios.
        """
        words = set(self._normalize_text(attack_vector))
        if not words:
            return False

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT attack_vector FROM red_team_logs WHERE target_hypothesis = ?", (target_hypothesis,))
            for row in cursor.fetchall():
                ex_text = row[0]
                if not ex_text:
                    continue
                if attack_vector.strip().lower() in ex_text.strip().lower() or ex_text.strip().lower() in attack_vector.strip().lower():
                    return True
                ex_words = set(self._normalize_text(ex_text))
                if ex_words:
                    intersection = words.intersection(ex_words)
                    min_ratio = len(intersection) / float(min(len(words), len(ex_words)))
                    if min_ratio >= 0.50:
                        return True
        return False

    def get_all_cycles(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Returns research cycle history."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cycles ORDER BY cycle_num DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def get_propositions(self) -> List[Dict[str, Any]]:
        """Returns status of P1-P8 chain."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM propositions ORDER BY code ASC")
            return [dict(row) for row in cursor.fetchall()]

    def update_proposition(self, code: str, status: str, confidence: str, summary: str, objections: str, inferential_gap: str = "", additional_premises: str = "", argument_map_json: str = ""):
        """Updates evaluation of a proposition step."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE propositions SET
                    status = ?,
                    confidence = ?,
                    evidence_summary = ?,
                    key_objections = ?,
                    inferential_gap = ?,
                    additional_premises = ?,
                    argument_map_json = ?
                WHERE code = ?
            """, (status, confidence, summary, objections, inferential_gap, additional_premises, argument_map_json, code))
            conn.commit()

    def get_worldviews(self) -> List[Dict[str, Any]]:
        """Returns leaderboard of worldviews."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM worldviews ORDER BY score DESC")
            return [dict(row) for row in cursor.fetchall()]

    def update_worldview(self, name: str, score: float, status: str, power: str, coherence: str, evidence: str, objections: str, criteria_scores: str = "", disconfirmation: str = "", plausibility: float = 70.0, coherence_score: float = 75.0, faith_sufficiency_score: float = 60.0, rank: str = "VIABLE_ALTERNATIVE", min_score: float = 60.0, max_score: float = 80.0):
        """Updates or inserts evaluation metrics for a specific worldview."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO worldviews (name, score, status, explanatory_power, coherence, key_evidence, key_objections, criteria_scores_json, disconfirmation_criteria, plausibility, coherence_score, faith_sufficiency_score, rank, min_score, max_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    score = excluded.score,
                    status = excluded.status,
                    explanatory_power = excluded.explanatory_power,
                    coherence = excluded.coherence,
                    key_evidence = excluded.key_evidence,
                    key_objections = excluded.key_objections,
                    criteria_scores_json = excluded.criteria_scores_json,
                    disconfirmation_criteria = excluded.disconfirmation_criteria,
                    plausibility = excluded.plausibility,
                    coherence_score = excluded.coherence_score,
                    faith_sufficiency_score = excluded.faith_sufficiency_score,
                    rank = excluded.rank,
                    min_score = excluded.min_score,
                    max_score = excluded.max_score
            """, (name, score, status, power, coherence, evidence, objections, criteria_scores, disconfirmation, float(plausibility), float(coherence_score), float(faith_sufficiency_score), rank, float(min_score), float(max_score)))
            conn.commit()

    def record_red_team_attack(self, cycle_num: int, target_hypothesis: str, attack_vector: str, key_arguments: str, counter_response: str, residual_damage_score: float, verdict: str):
        """Records an adversarial Red-Team attack against the current leading hypothesis."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO red_team_logs (cycle_num, target_hypothesis, attack_vector, key_arguments, counter_response, residual_damage_score, verdict, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (cycle_num, target_hypothesis, attack_vector, key_arguments, counter_response, float(residual_damage_score), verdict, time.time()))
            conn.commit()

    def get_red_team_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Returns history of Red-Team adversarial attacks."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM red_team_logs ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def update_proposition_extended(self, code: str, status: str, confidence: str, summary: str, objections: str, inferential_gap: str = "", additional_premises: str = "", argument_map_json: str = "", evidence_strength: str = "UNDETERMINED", argument_strength: str = "UNDETERMINED", counterargument_strength: str = "UNDETERMINED", major_assumptions: str = "", unresolved_issues: str = ""):
        """Updates evaluation of a proposition step with granular confidence metrics."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE propositions SET
                    status = ?,
                    confidence = ?,
                    evidence_summary = ?,
                    key_objections = ?,
                    inferential_gap = ?,
                    additional_premises = ?,
                    argument_map_json = ?,
                    evidence_strength = ?,
                    argument_strength = ?,
                    counterargument_strength = ?,
                    major_assumptions = ?,
                    unresolved_issues = ?
                WHERE code = ?
            """, (status, confidence, summary, objections, inferential_gap, additional_premises, argument_map_json, evidence_strength, argument_strength, counterargument_strength, major_assumptions, unresolved_issues, code))
            conn.commit()

    def record_debate(self,
                      cycle_num: int,
                      stage: str,
                      question: str,
                      rounds_count: int,
                      agent_a_initial_conf: str,
                      agent_a_final_conf: str,
                      agent_b_initial_conf: str,
                      agent_b_final_conf: str,
                      adjudicator_verdict: str,
                      adjudicator_score: float,
                      evidence_agreement_score: float,
                      ai_agreement_score: float,
                      concessions_a: List[str],
                      concessions_b: List[str],
                      transcript: List[Dict[str, Any]],
                      adjudication: Dict[str, Any]) -> int:
        """Records a multi-agent debate session and final adjudication to SQLite."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO debates (
                    cycle_num, stage, question, rounds_count,
                    agent_a_initial_conf, agent_a_final_conf,
                    agent_b_initial_conf, agent_b_final_conf,
                    adjudicator_verdict, adjudicator_score,
                    evidence_agreement_score, ai_agreement_score,
                    concessions_a_json, concessions_b_json,
                    transcript_json, adjudication_json, timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                cycle_num,
                stage,
                question,
                rounds_count,
                agent_a_initial_conf,
                agent_a_final_conf,
                agent_b_initial_conf,
                agent_b_final_conf,
                adjudicator_verdict,
                float(adjudicator_score),
                float(evidence_agreement_score),
                float(ai_agreement_score),
                json.dumps(concessions_a),
                json.dumps(concessions_b),
                json.dumps(transcript),
                json.dumps(adjudication),
                time.time()
            ))
            conn.commit()
            return cursor.lastrowid

    def get_debates(self, limit: int = 30) -> List[Dict[str, Any]]:
        """Returns recent debate records with parsed JSON fields."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM debates ORDER BY cycle_num DESC, id DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            debates = []
            for r in rows:
                d = dict(r)
                try:
                    d["concessions_a"] = json.loads(d.get("concessions_a_json", "[]"))
                except Exception:
                    d["concessions_a"] = []
                try:
                    d["concessions_b"] = json.loads(d.get("concessions_b_json", "[]"))
                except Exception:
                    d["concessions_b"] = []
                try:
                    d["transcript"] = json.loads(d.get("transcript_json", "[]"))
                except Exception:
                    d["transcript"] = []
                try:
                    d["adjudication"] = json.loads(d.get("adjudication_json", "{}"))
                except Exception:
                    d["adjudication"] = {}
                debates.append(d)
            return debates

    def get_debate_by_cycle(self, cycle_num: int) -> Optional[Dict[str, Any]]:
        """Returns specific debate record by cycle number."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM debates WHERE cycle_num = ? ORDER BY id DESC LIMIT 1", (cycle_num,))
            row = cursor.fetchone()
            if not row:
                return None
            d = dict(row)
            try:
                d["concessions_a"] = json.loads(d.get("concessions_a_json", "[]"))
            except Exception:
                d["concessions_a"] = []
            try:
                d["concessions_b"] = json.loads(d.get("concessions_b_json", "[]"))
            except Exception:
                d["concessions_b"] = []
            try:
                d["transcript"] = json.loads(d.get("transcript_json", "[]"))
            except Exception:
                d["transcript"] = []
            try:
                d["adjudication"] = json.loads(d.get("adjudication_json", "{}"))
            except Exception:
                d["adjudication"] = {}
            return d

    def get_debate_metrics(self) -> Dict[str, Any]:
        """Calculates aggregated debate metrics across all recorded sessions."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), AVG(rounds_count), AVG(evidence_agreement_score), AVG(ai_agreement_score) FROM debates")
            row = cursor.fetchone()
            total_debates = row[0] or 0
            avg_rounds = round(row[1] or 0.0, 1)
            avg_evidence_agree = round(row[2] or 0.0, 1)
            avg_ai_agree = round(row[3] or 0.0, 1)
            return {
                "total_debates": total_debates,
                "avg_rounds": avg_rounds,
                "avg_evidence_agreement": avg_evidence_agree,
                "avg_ai_agreement": avg_ai_agree
            }

