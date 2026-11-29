# Ultimate Reality Researcher

**An open-source, adversarial AI research system for investigating foundational questions about reality, consciousness, metaphysics, morality, and religion.**

## Methods-first research safeguards

The first research run performs a preliminary literature search about methods for metaphysics, philosophy of religion, comparative philosophy and religious studies, historical claims, and empirical science. It records the retrieved sources and a structured methods assessment in a database-keyed JSON file under `data/`; the next run begins substantive research. Use `python main.py --methods` to refresh that review. Retrieval can fail or be incomplete, and an AI-generated methods review is not itself evidence of scholarly consensus.

Research methods are matched to the kind of claim: empirical science for empirically testable questions, historical and textual criticism for historical claims, and explicit argument reconstruction for philosophical claims. Comparative work should describe positions in their own context before comparing them, note internal diversity and translation limits, and explain where a comparison may be imperfect. Systematic-review language is reserved for work with documented search and selection procedures.

The worldview list is a research inventory, not a ranking. It includes diverse theistic, non-theistic, philosophical, religious, and Indigenous traditions. Tradition names refer to internally diverse families; they are not single doctrines. No tradition receives a preset score or identity-based penalty. A numeric summary requires all listed criteria and a source-based rationale for each; scores are heuristic summaries rather than probabilities or measurements of truth. The proposition dependency cascade is limited to its stated theistic argument path and does not determine the assessment of traditions with different concepts or claims. Insufficient evidence and unresolved disagreement are valid conclusions.

### Method guidance consulted

- David Wong, [“Comparative Philosophy: Chinese and Western”](https://plato.stanford.edu/entries/comparphil-chiwes/), *Stanford Encyclopedia of Philosophy*, revised September 5, 2024. It discusses comparison, commensurability, context, and common risks such as oversimplification and illicit assimilation.
- Stephen C. Angle, [“Methodologies and Communities in Comparative Philosophy”](https://doi.org/10.1111/meta.12698), *Metaphilosophy* 55(3), 2024. It describes multiple approaches and argues that method choice depends on the inquiry and communities involved.
- Joanna E. Devaney et al., [“How to Do a Systematic Review”](https://doi.org/10.1146/annurev-psych-010418-102803), *Annual Review of Psychology* 70, 2019. The paper describes transparent searching, integration, and appraisal of evidence; this project does not claim its bounded automated searches are exhaustive systematic reviews.
- The [American Academy of Religion Guidelines for Teaching About Religion](https://aarweb.org/resource/aar-guidelines-for-teaching-about-religion-in-k-12-public-schools-in-the-united-states/) informed the distinction between devotional claims and academic description. These guidelines concern K–12 public education in the United States and are not treated as a universal research standard.

Offline fallback responses are explicitly marked as unavailable for substantive research. They must not fabricate citations, findings, verdicts, or worldview scores.

Ultimate Reality Researcher is designed for questions where the answer cannot simply be looked up.

Instead of asking one AI for an opinion, the system decomposes a large philosophical question into smaller propositions, researches those propositions independently, subjects them to adversarial criticism, tracks their dependencies, compares competing explanations, and produces a transparent research report.

> **The goal is not to make the AI "declare the truth." The goal is to make its reasoning, evidence, assumptions, uncertainty, and disagreements inspectable.**

---

## What makes it different?

Most AI research agents are designed around a simple pattern:

```text
Question → Search → Summarize → Answer
```

Ultimate Reality Researcher uses a different approach:

```text
                         RESEARCH QUESTION
                                │
                                ▼
                    ┌─────────────────────┐
                    │ Proposition Engine  │
                    └──────────┬──────────┘
                               │
                               ▼
                     DEPENDENCY ANALYSIS
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
         Researcher         Skeptic        Alternative
              │                │                │
              └────────────────┼────────────────┘
                               ▼
                         SYNTHESIZER
                               │
                               ▼
                       EPISTEMIC AUDIT
                               │
                               ▼
                      NEXT PROPOSITION
                               │
                               ▼
                         FINAL REPORT
```

The central idea is **dependency-aware reasoning**.

For example, a system investigating the existence of God should not automatically jump from:

> "A necessary reality exists"

to:

> "Therefore a personal God exists."

Instead, the system can investigate the intermediate propositions separately:

```text
Necessary Reality
       │
       ▼
Conscious?
       │
       ▼
Intelligent?
       │
       ▼
Agent?
       │
       ▼
Personal?
       │
       ▼
Morally Perfect?
       │
       ▼
Capable of Revelation?
       │
       ▼
Specific Religious Claim?
```

If an upstream proposition remains unresolved, dependent conclusions inherit that uncertainty rather than being silently treated as established.

---

# Core Features

### 🔬 Multi-Agent Adversarial Research

Different AI roles approach the same question from different directions:

* **Researcher** - searches for arguments, evidence, and relevant sources.
* **Skeptic** - actively attempts to find weaknesses, counterarguments, and unsupported assumptions.
* **Alternative Analyst** - investigates competing explanations and interpretations.
* **Synthesizer** - integrates the competing analyses while preserving unresolved disagreements.

The goal is not simply to make multiple agents agree.

The goal is to make them **challenge one another**.

---

### 🧩 Proposition Dependency Tracking

Large philosophical questions are decomposed into smaller claims.

Each proposition can have:

* supporting evidence
* opposing evidence
* arguments
* counterarguments
* confidence
* dependencies
* unresolved objections
* source references
* epistemic status

A proposition can therefore be evaluated independently while remaining connected to the propositions it depends upon.

This prevents conclusions from silently outrunning their premises.

---

### ⚔️ Adversarial Examination

Research is not considered complete simply because an agent finds supporting evidence.

The system deliberately searches for:

* counterexamples
* contradictory evidence
* alternative interpretations
* logical weaknesses
* questionable assumptions
* competing philosophical arguments
* source-quality problems

A conclusion that survives serious criticism is treated differently from one that has only been supported by a single line of reasoning.

---

### 📚 Source and Evidence Tracking

Research sources are recorded rather than disappearing into a final AI response.

The system tracks evidence and bibliography information so that claims can be inspected and independently verified.

The objective is to make the research process **auditable**, rather than producing an opaque answer.

---

### 📊 Comparative Worldview Analysis

The system can compare competing philosophical and religious worldviews across multiple dimensions.

The project has a **14-dimension comparison rubric** available for structured assessments. A dimension should remain unscored when sources or comparable coverage are missing.

Importantly, numerical scores are treated as outputs of the project's methodology rather than objective measurements of truth.

---

### 🧠 Epistemic Dependency Handling

One of the central safeguards of the system is dependency-aware uncertainty.

If:

```text
P1 → P2 → P3 → P4
```

and P1 remains unresolved, the system should not treat P4 as independently established simply because an agent produced a convincing argument for it.

Dependent propositions can instead be marked as unresolved or affected by an **ungrounded dependency**.

This makes the distinction between:

> "This argument exists"

and:

> "This argument has actually been established"

explicit.

---

### 📝 Automated Research Reports

A completed research cycle can produce a structured report containing information such as:

* research question
* proposition hierarchy
* proposition status
* evidence
* counterevidence
* agent analyses
* adversarial criticism
* alternative explanations
* source bibliography
* worldview comparisons
* unresolved questions
* final synthesis

The system preserves the research process instead of reducing everything to one final paragraph.

---

# Research Philosophy

Ultimate Reality Researcher is built around a simple principle:

> **A conclusion should not receive more certainty than its premises justify.**

The system therefore attempts to distinguish between several different things:

### Evidence

What sources or arguments support a proposition?

### Argument

What reasoning connects the evidence to the proposition?

### Objection

What reasons exist against that argument?

### Dependency

What other propositions must be established before this proposition can be meaningfully supported?

### Status

How strongly does the available research justify the proposition under the project's methodology?

This distinction is especially important for philosophical questions because many disagreements are not actually about the final conclusion. They are about **earlier assumptions in the reasoning chain**.

---

# Example Research Structure

A hypothetical investigation might begin with:

> **Does ultimate reality contain a necessary foundation?**

The system could then investigate:

```text
P1 - Is a necessary reality metaphysically possible?
        │
        ▼
P2 - Is a necessary reality required?
        │
        ▼
P3 - Would such a reality be conscious?
        │
        ▼
P4 - Would consciousness imply intelligence?
        │
        ▼
P5 - Would intelligence imply agency?
        │
        ▼
P6 - Would agency imply personhood?
        │
        ▼
P7 - Would a personal ultimate reality possess moral properties?
        │
        ▼
P8 - Could such a reality communicate with humans?
        │
        ▼
P9 - Can any historical revelation be justified?
```

The exact structure depends on the research question.

The important point is that **each step is investigated rather than assumed**.

---

# Research Pipeline

A typical research cycle follows a staged process:

```text
1. Define the question
        ↓
2. Generate propositions
        ↓
3. Establish dependencies
        ↓
4. Gather evidence
        ↓
5. Analyze arguments
        ↓
6. Run adversarial criticism
        ↓
7. Search for alternatives
        ↓
8. Evaluate source quality
        ↓
9. Reassess proposition status
        ↓
10. Compare competing explanations
        ↓
11. Audit epistemic dependencies
        ↓
12. Generate final synthesis
```

The system can preserve state between research cycles using local storage.

---

# Technology

The project is designed to operate using freely available resources where possible.

Current components include:

* **Python** - research and orchestration backend
* **Google Gemini API** - AI reasoning and agent roles
* **DuckDuckGo / Wikipedia** - research retrieval
* **SQLite** - local research persistence
* **React / TypeScript** - dashboard and interface components

The project is designed around **free-tier usage**, although API availability and provider limits can change over time.

---

# Installation

Reports already present in `reports/` predate these safeguards. They are preserved as historical project files and should not be treated as current, verified research. New reports are generated from recorded research data and retrieved sources.

Clone the repository:

```bash
git clone -b codex/rigorous-research-overhaul https://github.com/TheSunNeverRose/Ultimate-Reality-Researcher.git
cd Ultimate-Reality-Researcher
```

Create a virtual environment. The Python research engine uses the standard library, so installing requirements is quick. On Windows PowerShell, call the virtual environment's Python directly; activation is optional and can be blocked by local script policy:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Set the Gemini and NVIDIA API keys in the current PowerShell window (obtain keys from their provider sites; never commit them to the repository). At each prompt, paste the key after PowerShell asks for it, then press Enter:

```powershell
$env:GEMINI_API_KEY = Read-Host "Paste Gemini API key"
$env:NVIDIA_API_KEY = Read-Host "Paste NVIDIA API key"
```

Gemini is tried first. If it is unavailable, the app calls NVIDIA NIM's OpenAI-compatible chat completions endpoint. The NVIDIA fallback model defaults to `nvidia/nemotron-3.5-super-vl-120b-a12b`; set `$env:NVIDIA_MODEL` to a model enabled for your NVIDIA API key if needed. NVIDIA currently lists serverless endpoints as free for development, subject to provider access and limits. If both providers fail, the run is marked unavailable and stops rather than inventing a result.

Run the preliminary methods review, then one substantive research cycle:

```powershell
.\.venv\Scripts\python.exe main.py --methods
.\.venv\Scripts\python.exe main.py --once
```

Repeat `--once` to run additional cycles. Use `python main.py` to keep the research loop running, `python main.py --report` to export a report, or `python main.py --reset` to start over (this removes the local research database).

Then start a research cycle:

```bash
python main.py
```

For a single research cycle:

```bash
python main.py --once
```

To generate a report from the stored research:

```bash
python main.py --report
```

> **Note:** API providers may impose free-tier quotas, rate limits, or availability restrictions.

---

# Project Structure

```text
Ultimate-Reality-Researcher/
│
├── main.py
├── researcher.py
├── hypotheses.py
├── evidence.py
├── sources.py
├── report.py
│
├── tests/
│
├── reports/
│
├── dashboard/
│
├── examples/
│
├── requirements.txt
├── package.json
├── LICENSE
└── README.md
```

The exact structure may evolve as the project develops.

---

# Methodological Safeguards

The project is designed to make methodological assumptions visible rather than pretending they do not exist.

In particular:

* Agent agreement is **not** treated as proof.
* Numerical scores are **not** treated as objective measurements of truth.
* AI-generated claims require source and argument examination.
* Unresolved premises can propagate uncertainty to dependent propositions.
* Alternative explanations are explicitly investigated.
* Counterarguments are actively sought.
* Historical or religious claims are not accepted merely because they are asserted.
* Conclusions can remain unresolved when the evidence does not justify a stronger position.

The system therefore aims for **epistemic transparency**, not an impossible guarantee of perfect neutrality.

---

# Limitations

This project is an experimental AI research system.

It has important limitations.

### Large language models can be wrong

Agents may hallucinate sources, misunderstand arguments, misrepresent philosophical positions, or produce persuasive but invalid reasoning.

Research results should therefore be independently verified.

### Search coverage is incomplete

The system cannot guarantee that it has found every relevant argument, source, or scholarly position.

### Scoring involves methodological choices

The dimensions, weights, and scoring mechanisms are constructed by the project. They should not be interpreted as universally objective measurements.

### Philosophical questions are difficult to quantify

Some arguments resist numerical representation. Scores are intended as analytical tools, not mathematical proof.

### Agent consensus is not truth

If every AI agent reaches the same conclusion, they can still all be wrong.

### The system does not guarantee neutrality

The project attempts to reduce hidden assumptions and expose methodological choices, but no research framework is completely free of assumptions.

---

# Why This Project Exists

Questions about ultimate reality are unusually difficult to investigate.

They often combine:

* metaphysics
* logic
* epistemology
* philosophy of mind
* ethics
* cosmology
* history
* philosophy of religion

A single AI response can easily collapse all of these into a confident paragraph.

Ultimate Reality Researcher was created to experiment with a different approach:

> **Break the question apart. Investigate the pieces. Attack the conclusions. Track the dependencies. Preserve the uncertainty. Then see what remains.**

The system is not intended to replace philosophers, researchers, or independent judgment.

It is an experiment in whether AI can be used to make complex philosophical investigation **more structured, adversarial, transparent, and reproducible**.

---

# Contributing

Contributions are welcome, especially those that challenge the methodology.

Useful contributions include:

* identifying logical weaknesses
* improving source retrieval
* improving agent roles
* identifying bias
* proposing alternative proposition structures
* improving scoring methodology
* adding tests
* improving report generation
* improving the interface
* reproducing research results
* finding hallucinated or incorrectly represented sources

If you believe the system handles a philosophical argument incorrectly, **open an issue and explain why**.

Methodological criticism is particularly valuable to this project.

---

# Research Challenge

Have a difficult question?

Try giving the system one.

Examples:

* Is the universe metaphysically necessary?
* Can an infinite regress of causes exist?
* Does consciousness require something beyond physical processes?
* Can objective morality exist independently of God?
* Does a necessary reality have to be intelligent?
* Does intelligence imply agency?
* Can a personal God be established from metaphysics alone?
* Can revelation be rationally justified?
* Which competing worldview best explains the available evidence?

The interesting question is not whether the AI can produce an answer.

It is whether the answer **survives the investigation**.

---

# License

See [LICENSE](LICENSE) for the project's license.

---

## Status

**Experimental / active development**

The system is functional but remains an evolving research framework.

Expect changes to the architecture, methodology, scoring system, and research pipeline as the project is tested and criticized.

**If you find a flaw in the methodology, that's useful. Open an issue.**
