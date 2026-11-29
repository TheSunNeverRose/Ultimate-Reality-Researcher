import React, { useState, useEffect } from "react";
import { Header } from "./components/Header";
import { ControlPanel } from "./components/ControlPanel";
import { QuestionsCurriculum } from "./components/QuestionsCurriculum";
import { CycleFeed } from "./components/CycleFeed";
import { DebateViewer } from "./components/DebateViewer";
import { EvidenceTable } from "./components/EvidenceTable";
import { PropositionMatrix } from "./components/PropositionMatrix";
import { WorldviewLeaderboard } from "./components/WorldviewLeaderboard";
import { ReportViewer } from "./components/ReportViewer";
import { SessionState, ResearchCycle, EvidenceItem, Proposition, Worldview, DebateSession, DebateMetrics, QuestionItem, QuestionsSummary } from "./types";
import { Sparkles, Database, GitCommit, Compass, FileText, CheckCircle2, Swords, Layers } from "lucide-react";

export const RESEARCH_STAGES = [
  { id: "STAGE_1_EXISTENCE", name: "1. EXISTENCE & METAPHYSICS", desc: "Why does anything exist rather than absolute nothingness?" },
  { id: "STAGE_2_COSMOLOGY", name: "2. COSMOLOGY & FINITUDE", desc: "Did the physical universe have an actual beginning or past-eternity?" },
  { id: "STAGE_3_NECESSITY_CONTINGENCY", name: "3. NECESSITY & CONTINGENCY", desc: "Contingent vs necessary existence, PSR, infinite regress." },
  { id: "STAGE_4_NECESSARY_REALITY", name: "4. NECESSARY REALITY", desc: "Deducing properties of fundamental necessary foundation." },
  { id: "STAGE_5_MIND", name: "5. MIND & CONSCIOUSNESS", desc: "Physicalism, dualism, idealism, panpsychism, origin of mind." },
  { id: "STAGE_6_PERSONAL_GOD", name: "6. PERSONAL GOD & AGENCY", desc: "Fine-tuning, teleology, intentional agent vs impersonal substrate." },
  { id: "STAGE_7_DIVINE_ATTRIBUTES", name: "7. DIVINE ATTRIBUTES", desc: "Logical consistency of omnipotence, omniscience, simplicity." },
  { id: "STAGE_8_MORALITY", name: "8. OBJECTIVE MORALITY", desc: "Moral realism, objective duties, Platonic vs Divine nature." },
  { id: "STAGE_9_EVIL", name: "9. PROBLEM OF EVIL", desc: "Logical & evidential problems of evil, suffering, theodicies." },
  { id: "STAGE_10_REVELATION", name: "10. REVELATION & CLAIMS", desc: "Epistemic conditions of divine revelation, historical-critical tests." },
  { id: "STAGE_11_COMPARATIVE_RELIGION", name: "11. COMPARATIVE TRADITIONS", desc: "Compare diverse religious, Indigenous, philosophical, and nonreligious accounts while preserving internal diversity and their own concepts." },
  { id: "STAGE_12_FINAL_COMPARISON", name: "12. HOLISTIC COMPARISON", desc: "Compare the recorded arguments, evidence, uncertainties, and unresolved differences." },
];

export default function App() {
  const [state, setState] = useState<SessionState>({
    cycle_count: 0,
    current_stage: "STAGE_1_EXISTENCE",
    current_question: "Why does anything exist rather than absolute nothingness?",
    current_conclusion: "System initialized. Ready for research curriculum.",
    confidence: "UNDETERMINED",
  });

  const [isAutoRunning, setIsAutoRunning] = useState(false);
  const [isLoadingStep, setIsLoadingStep] = useState(false);
  const [isLoadingStage, setIsLoadingStage] = useState(false);
  const [isLoadingAll, setIsLoadingAll] = useState(false);
  const [isLoadingReport, setIsLoadingReport] = useState(false);

  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [questionsSummary, setQuestionsSummary] = useState<QuestionsSummary | undefined>(undefined);
  const [cycles, setCycles] = useState<ResearchCycle[]>([]);
  const [debates, setDebates] = useState<DebateSession[]>([]);
  const [debateMetrics, setDebateMetrics] = useState<DebateMetrics | undefined>(undefined);
  const [evidence, setEvidence] = useState<EvidenceItem[]>([]);
  const [propositions, setPropositions] = useState<Proposition[]>([]);
  const [worldviews, setWorldviews] = useState<Worldview[]>([]);
  const [reportMd, setReportMd] = useState<string>("");

  const [activeTab, setActiveTab] = useState<"curriculum" | "debates" | "worldviews" | "propositions" | "feed" | "evidence" | "report">("curriculum");

  // Poll status and state data
  const fetchData = async () => {
    try {
      const resStatus = await fetch("/api/status");
      const dataStatus = await resStatus.json();
      if (dataStatus.success && dataStatus.state) {
        setState(dataStatus.state);
        if (dataStatus.summary) setQuestionsSummary(dataStatus.summary);
        setIsAutoRunning(!!dataStatus.isAutoRunning);
      }

      const resQuestions = await fetch("/api/questions");
      const dataQuestions = await resQuestions.json();
      if (dataQuestions.success) setQuestions(dataQuestions.questions || []);

      const resDebates = await fetch("/api/debates");
      const dataDebates = await resDebates.json();
      if (dataDebates.success) setDebates(dataDebates.debates || []);

      const resMetrics = await fetch("/api/debates/metrics");
      const dataMetrics = await resMetrics.json();
      if (dataMetrics.success) setDebateMetrics(dataMetrics.metrics);

      const resCycles = await fetch("/api/cycles");
      const dataCycles = await resCycles.json();
      if (dataCycles.success) setCycles(dataCycles.cycles || []);

      const resEvidence = await fetch("/api/evidence");
      const dataEvidence = await resEvidence.json();
      if (dataEvidence.success) setEvidence(dataEvidence.evidence || []);

      const resProps = await fetch("/api/propositions");
      const dataProps = await resProps.json();
      if (dataProps.success) setPropositions(dataProps.propositions || []);

      const resWv = await fetch("/api/worldviews");
      const dataWv = await resWv.json();
      if (dataWv.success) setWorldviews(dataWv.worldviews || []);
    } catch (err) {
      console.error("Fetch data error:", err);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3500);
    return () => clearInterval(interval);
  }, []);

  const handleRunStep = async () => {
    setIsLoadingStep(true);
    try {
      await fetch("/api/cycle/run", { method: "POST" });
      await fetchData();
    } catch (err) {
      console.error("Run step error:", err);
    } finally {
      setIsLoadingStep(false);
    }
  };

  const handleRunStage = async () => {
    setIsLoadingStage(true);
    try {
      await fetch("/api/stage/run", { method: "POST" });
      await fetchData();
    } catch (err) {
      console.error("Run stage error:", err);
    } finally {
      setIsLoadingStage(false);
    }
  };

  const handleRunAll = async () => {
    setIsLoadingAll(true);
    try {
      const res = await fetch("/api/cycle/auto", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "start", mode: "curriculum" }),
      });
      const data = await res.json();
      setIsAutoRunning(!!data.isAutoRunning);
      await fetchData();
    } catch (err) {
      console.error("Run all error:", err);
    } finally {
      setIsLoadingAll(false);
    }
  };

  const handleToggleAuto = async () => {
    const nextAction = isAutoRunning ? "stop" : "start";
    try {
      const res = await fetch("/api/cycle/auto", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: nextAction, mode: "continuous" }),
      });
      const data = await res.json();
      setIsAutoRunning(!!data.isAutoRunning);
      await fetchData();
    } catch (err) {
      console.error("Toggle auto error:", err);
    }
  };

  const handleReset = async () => {
    try {
      await fetch("/api/reset", { method: "POST" });
      await fetchData();
    } catch (err) {
      console.error("Reset error:", err);
    }
  };

  const handleGenerateReport = async () => {
    setIsLoadingReport(true);
    try {
      const res = await fetch("/api/report");
      const data = await res.json();
      if (data.success) {
        setReportMd(data.report);
        setActiveTab("report");
      }
    } catch (err) {
      console.error("Report generation error:", err);
    } finally {
      setIsLoadingReport(false);
    }
  };

  const currentStageIdx = RESEARCH_STAGES.findIndex(s => s.id === state.current_stage);
  const totalExploredQuestions = questions.filter(q => q.times_investigated > 0).length;

  return (
    <div className="min-h-screen bg-[#050505] text-[#d1d1d1] font-sans antialiased flex flex-col justify-between">
      {/* Top Cybernetic Header */}
      <Header state={state} isAutoRunning={isAutoRunning} onRefresh={fetchData} />

      {/* Main Container Layout */}
      <div className="flex-1 max-w-[1600px] w-full mx-auto flex flex-col lg:flex-row gap-6 p-4 md:p-6">
        {/* Left Sidebar - Stage Pipeline & System Status */}
        <aside className="w-full lg:w-80 flex-shrink-0 flex flex-col gap-4">
          {/* Investigation Pipeline */}
          <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-4 shadow-lg">
            <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase mb-3 flex items-center justify-between">
              <span>RESEARCH_STAGES // 12-STAGE</span>
              <span className="text-[10px] text-[#666]">
                {totalExploredQuestions}/48 QUESTIONS
              </span>
            </h3>

            <div className="space-y-1.5 font-mono text-[11px]">
              {RESEARCH_STAGES.map((s, idx) => {
                const isCurrent = s.id === state.current_stage || (currentStageIdx === -1 && idx === 0);
                const isCompleted = currentStageIdx > idx;

                if (isCompleted) {
                  return (
                    <div key={s.id} className="flex items-center justify-between p-2 rounded bg-[#070707] text-[#555] line-through">
                      <span className="truncate">{s.name}</span>
                      <CheckCircle2 className="w-3 h-3 text-[#10b981] flex-shrink-0" />
                    </div>
                  );
                } else if (isCurrent) {
                  return (
                    <div key={s.id} className="p-2 rounded bg-[#f59e0b11] text-[#f59e0b] border border-[#f59e0b44] shadow-[0_0_10px_rgba(245,158,11,0.1)]">
                      <div className="flex items-center justify-between font-bold">
                        <span className="truncate">{s.name}</span>
                        <span className="w-2 h-2 bg-[#f59e0b] rounded-full animate-pulse shadow-[0_0_6px_#f59e0b]"></span>
                      </div>
                      <p className="text-[9px] text-[#aaa] mt-0.5 normal-case font-sans">{s.desc}</p>
                    </div>
                  );
                } else {
                  return (
                    <div key={s.id} className="p-2 rounded bg-[#070707] text-[#666] border border-transparent">
                      <span className="truncate block">{s.name}</span>
                    </div>
                  );
                }
              })}
            </div>
          </div>

          {/* SQLite Stats Box */}
          <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-4 font-mono text-xs text-[#888]">
            <div className="flex items-center justify-between border-b border-[#222] pb-2 mb-2">
              <span className="text-[10px] uppercase text-[#666]">DATABASE_PERSISTENCE</span>
              <span className="text-[#10b981] font-bold">SQLITE SYNCED</span>
            </div>
            <div className="space-y-1 text-[11px]">
              <div className="flex justify-between">
                <span>Curriculum Questions:</span>
                <span className="text-white font-bold">{questions.length || 48} items</span>
              </div>
              <div className="flex justify-between">
                <span>Stored Evidence:</span>
                <span className="text-white font-bold">{evidence.length} claims</span>
              </div>
              <div className="flex justify-between">
                <span>Rival Worldviews:</span>
                <span className="text-white font-bold">{worldviews.length} models</span>
              </div>
              <div className="flex justify-between">
                <span>Logical Propositions:</span>
                <span className="text-white font-bold">{propositions.length} axioms</span>
              </div>
            </div>
          </div>
        </aside>

        {/* Right / Main Center Workspace */}
        <main className="flex-1 flex flex-col gap-6 min-w-0">
          {/* Current Master Conclusion Box */}
          <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 shadow-[0_4px_20px_rgba(0,0,0,0.6)] relative overflow-hidden">
            <div className="flex items-center justify-between gap-4 mb-2">
              <span className="text-xs font-mono font-bold uppercase tracking-widest text-[#f59e0b] flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-[#f59e0b]" /> CURRENT MASTER CONCLUSION
              </span>
              <span className="text-[10px] font-mono text-[#666]">
                CYCLE #{state.cycle_count || 0} COMPLETED
              </span>
            </div>

            <p className="text-sm md:text-base text-white font-mono leading-relaxed mb-4 italic">
              "{state.current_conclusion || "System initialized. Ready to execute first-principles research."}"
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-[#1a1a1a] text-xs font-mono">
              <div>
                <span className="text-[#10b981] font-bold block mb-0.5 uppercase text-[10px]">Primary Supporting Evidence:</span>
                <p className="text-[#aaa] leading-relaxed">{state.strongest_evidence || "Awaiting research cycle output."}</p>
              </div>
              <div>
                <span className="text-[#ef4444] font-bold block mb-0.5 uppercase text-[10px]">Obstructive Objection / Challenge:</span>
                <p className="text-[#aaa] leading-relaxed">{state.strongest_objection || "Awaiting skeptic falsification."}</p>
              </div>
            </div>
          </div>

          {/* Control Panel */}
          <ControlPanel
            isAutoRunning={isAutoRunning}
            isLoadingStep={isLoadingStep}
            isLoadingStage={isLoadingStage}
            isLoadingAll={isLoadingAll}
            onRunStep={handleRunStep}
            onRunStage={handleRunStage}
            onRunAll={handleRunAll}
            onToggleAuto={handleToggleAuto}
            onReset={handleReset}
            onGenerateReport={handleGenerateReport}
          />

          {/* Workspace Tabs */}
          <div className="flex border-b border-[#222] space-x-1 overflow-x-auto pb-0">
            <button
              onClick={() => setActiveTab("curriculum")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "curriculum"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <Layers className="w-3.5 h-3.5" /> CURRICULUM & QUESTIONS ({questions.length || 48})
            </button>

            <button
              onClick={() => setActiveTab("debates")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "debates"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <Swords className="w-3.5 h-3.5" /> DEBATES & ADJUDICATIONS ({debates.length})
            </button>

            <button
              onClick={() => setActiveTab("worldviews")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "worldviews"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <Compass className="w-3.5 h-3.5" /> WORLDVIEWS MATRIX ({worldviews.length})
            </button>

            <button
              onClick={() => setActiveTab("propositions")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "propositions"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <GitCommit className="w-3.5 h-3.5" /> PROPOSITIONS (P1-P8)
            </button>

            <button
              onClick={() => setActiveTab("feed")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "feed"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" /> ROLE FEED ({cycles.length})
            </button>

            <button
              onClick={() => setActiveTab("evidence")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "evidence"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <Database className="w-3.5 h-3.5" /> EVIDENCE LEDGER ({evidence.length})
            </button>

            <button
              onClick={() => setActiveTab("report")}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-mono font-bold transition-colors border-b-2 ${
                activeTab === "report"
                  ? "border-[#f59e0b] bg-[#111] text-[#f59e0b]"
                  : "border-transparent text-[#666] hover:text-[#d1d1d1] hover:bg-[#0a0a0a]"
              }`}
            >
              <FileText className="w-3.5 h-3.5" /> FINAL REPORT
            </button>
          </div>

          {/* Tab Views */}
          <div>
            {activeTab === "curriculum" && (
              <QuestionsCurriculum
                stages={RESEARCH_STAGES}
                questions={questions}
                summary={questionsSummary}
                currentStage={state.current_stage}
                currentQuestion={state.current_question}
                onRunStage={handleRunStage}
                onRunAll={handleRunAll}
                isLoadingStage={isLoadingStage}
                isLoadingAll={isLoadingAll}
                isAutoRunning={isAutoRunning}
              />
            )}
            {activeTab === "debates" && <DebateViewer debates={debates} metrics={debateMetrics} />}
            {activeTab === "worldviews" && <WorldviewLeaderboard worldviews={worldviews} />}
            {activeTab === "propositions" && <PropositionMatrix propositions={propositions} />}
            {activeTab === "feed" && <CycleFeed cycles={cycles} />}
            {activeTab === "evidence" && <EvidenceTable evidence={evidence} />}
            {activeTab === "report" && (
              <ReportViewer reportMd={reportMd} onGenerate={handleGenerateReport} isLoading={isLoadingReport} />
            )}
          </div>
        </main>
      </div>

      {/* Footer Status Bar */}
      <footer className="h-10 bg-[#0a0a0a] border-t border-[#2a2a2a] px-6 flex items-center justify-between text-[10px] font-mono text-[#555] mt-6">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5 text-[#10b981]">
            <span className="w-2 h-2 bg-[#10b981] rounded-full animate-pulse"></span>
            PERSISTENCE: ACTIVE
          </span>
          <span className="hidden sm:inline">SQLITE: SYNCED</span>
          <span className="hidden md:inline">SYSTEM_UPTIME: ONLINE</span>
        </div>
        <div>
          <span>ULTIMATE REALITY RESEARCH ENGINE // $0 FREE TIER</span>
        </div>
      </footer>
    </div>
  );
}
