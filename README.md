# Ultimate Reality Researcher

**A fully autonomous philosophical research agent that systematically investigates, from first principles, the most rationally justified account of ultimate reality.**

---

## 📖 Overview

The **Ultimate Reality Researcher** is a multi-agent AI system designed to investigate foundational metaphysical questions through adversarial debate, evidence tracking, and transparent scoring. It operates on a strict **$0 budget**, using only free-tier APIs and local processing.

The system runs **12 structured research stages**, from "Why does anything exist?" to "Which worldview is most justified?" — all while maintaining strict epistemic neutrality and proposition-by-proposition dependency tracking.

---

## 🎯 What It Does

| Feature | Description |
|:---|:---|
| **Multi-Agent Debate** | Four AI agents (Researcher, Skeptic, Alternative Analyst, Synthesizer) argue and refine conclusions |
| **12-Stage Curriculum** | Progresses from contingency/cosmology to comparative religion and final synthesis |
| **Proposition Chain Separation** | Never conflates $P_1$ (Necessary Reality) with $P_2$ (Consciousness) with $P_3$ (Intelligence), etc. |
| **14-Dimension Scoring** | Evaluates 20 worldviews across coherence, explanatory power, empirical compatibility, and more |
| **Inerrancy Defeater** | Applies automatic penalties to traditions claiming absolute textual perfection when flaws are found |
| **Full Transparency** | Generates comprehensive 25+ section Markdown reports with all arguments, scores, and transcripts |

---

## 🏗️ Architecture

```text
Ultimate Reality Researcher
│
├── main.py             # CLI entry point
├── config.py           # System configuration & stage definitions
├── memory.py           # SQLite persistence engine
├── sources.py          # Free web search (DuckDuckGo, Wikipedia)
├── evidence.py         # Evidence ledger & reliability scoring
├── hypotheses.py       # Proposition chain (P1-P8) & worldview evaluators
├── prompts.py          # Structured templates for 4 adversarial roles
├── researcher.py       # Multi-agent runner & rate-limit handler
├── report.py           # 25+ section Markdown report compiler
├── server.ts           # Express backend (port 3000)
├── src/                # React dashboard UI
├── data/               # SQLite database storage
├── reports/            # Generated Markdown reports
└── requirements.txt    # Python dependencies
```

---

## 🚀 Getting Started

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/ultimate-reality-researcher
cd ultimate-reality-researcher
pip install -r requirements.txt
```

### 2. Run the Research Agent

To run the full autonomous research loop:

```bash
python main.py
```

This will execute all 12 research stages, running adversarial debates and storing results in the SQLite database.

### 3. Generate the Final Report

After research completes, generate the comprehensive Markdown report:

```bash
python main.py --report
```

The report will be saved to the `reports/` directory with a timestamp in the filename.

### 4. Run a Single Cycle (Development)

To run just one research cycle:

```bash
python main.py --once
```

### 5. Launch the Web Dashboard

```bash
npm run dev
```

Then open `http://localhost:3000` in your browser to view the interactive dashboard.

---

## 🔒 Free-Tier & Rate Limit Defense

The system is designed to operate **entirely on free-tier services**:

- **LLM**: Google GenAI free tier (`gemini-3.6-flash`)
- **Search**: DuckDuckGo (no API key required) + Wikipedia REST API
- **Database**: Local SQLite (no cloud costs)

When rate limits or context errors occur, the agent automatically:

| Protection | Behavior |
|:---|:---|
| **HTTP 429** | Exponential backoff: 5s → 10s → 20s → 40s → 80s |
| **HTTP 413** | Automatic prompt compression (40% size reduction) |
| **Memory Explosion** | SQLite disk persistence prevents in-memory bloat |
| **API Failure** | Graceful degradation with state preservation |

---

## 📊 What the Report Contains

The final report is a comprehensive, 25+ section Markdown document including:

| Section | Content |
|:---|:---|
| **Executive Summary** | Core findings and epistemic audit |
| **Epistemic Glossary** | Clear definitions of all confidence terms |
| **Scoring Methodology** | Full 14-dimension formula with weights |
| **Proposition Chain Analysis** | P1–P8 dependency tracking |
| **Worldview Rankings** | All 20 frameworks with scores (0–100) |
| **Score Evolution** | How scores changed across research stages |
| **Debate Transcripts** | Full round-by-round agent debates |
| **Red-Team Attacks** | Adversarial stress-test transcripts |
| **Inerrancy Penalties** | Documented textual/historical flaws |
| **Mapped Bibliography** | Sources tied to specific propositions |

---

## 🧠 How It Works

### The Proposition Chain ($P_1 	o P_8$)

The system enforces strict dependency tracking:

$$P_1 \text{ (Necessary Reality)} \implies P_2 \text{ (Consciousness)} \implies P_3 \text{ (Intelligence)} \implies P_4 \text{ (Agency)} \implies P_5 \text{ (Personhood)} \implies P_6 \text{ (Moral Perfection)} \implies P_7 \text{ (Communication)} \implies P_8 \text{ (Historical Tradition)}$$

If $P_1$ is `UNDETERMINED`, **all** downstream propositions are automatically marked `UNGROUNDED_DEPENDENCY`. No unwarranted inferences are made.

### The 14 Scoring Dimensions

| Dimension | Weight | Description |
|:---|:---:|:---|
| Metaphysical Coherence | 1.5 | Freedom from internal contradiction |
| Explanatory Scope | 1.5 | Breadth of phenomena accounted for |
| Internal Consistency | 1.2 | Lack of mutually incompatible doctrines |
| Parsimony / Simplicity | 1.2 | Occam's razor |
| Empirical Compatibility | 1.2 | Consistency with established science |
| Consciousness Explanation | 1.0 | Resolution of the Hard Problem |
| Cosmological Explanation | 1.0 | Account of cosmic boundary conditions |
| Moral Fact Grounding | 0.8 | Grounding for objective moral values |
| Fine-Tuning Account | 0.8 | Account for physical constant calibration |
| Problem of Evil Resolution | 0.8 | Solution to evidential suffering |
| Epistemic Modesty | 0.6 | Avoidance of dogmatic over-claiming |
| Historical / Textual Support | 0.6 | Manuscript reliability |
| Controversial Assumptions | -1.0 | Penalty for unverified axioms |
| Unresolved Core Problems | -1.0 | Penalty for fatal paradoxes |

### The Four Agent Roles

| Agent | Role |
|:---|:---|
| **RESEARCHER** | Extracts claims and primary evidence |
| **SKEPTIC** | Attacks assumptions and identifies flaws |
| **ALTERNATIVE ANALYST** | Evaluates parsimony across rival worldviews |
| **SYNTHESIZER** | Combines perspectives and updates conclusions |

---

## 📁 Generated Reports

Reports are saved to `reports/` with filenames like:

```text
report_2026-08-14_16-13-26.md
```

Each report includes a full methodological audit, making every conclusion transparent and reproducible.

---

## 🔧 Requirements

- Python 3.8+
- Node.js (for web dashboard)
- Google GenAI API key (free tier)
- Internet connection for DuckDuckGo/Wikipedia searches

---

## 🧪 Sample Output

**Top-Ranked Worldview:** Classical Theism (81.5/100)

**Key Finding:** While Classical Theism ranks highest on explanatory power and coherence, the foundational proposition $P_1$ (Necessary Reality) remains `UNDETERMINED`. All conclusions are philosophical, not empirical.

**Inerrancy Impact:** Traditions claiming absolute textual perfection dropped from ~80 to ~17 after documented flaws were identified (Genesis contradictions, Sana'a Palimpsest, Documentary Hypothesis).

---

## 🏷️ License

MIT — Use freely, modify, and distribute.

---

## 🙏 Acknowledgments

Built with:
- Google GenAI Gemini Flash (free tier)
- DuckDuckGo Search
- Wikipedia REST API
- SQLite
- React + Express for the dashboard

---

*Philosophical argument mapping. Adversarial testing. Transparent scoring. Zero budget.*

---

**Start exploring:**

```bash
git clone https://github.com/TheSunNeverRose/ultimate-reality-researcher
cd ultimate-reality-researcher
pip install -r requirements.txt
python main.py --report
```
