import React, { useState } from "react";
import { DebateSession, DebateTranscriptEntry, DebateMetrics } from "../types";
import {
  Swords,
  ShieldCheck,
  Scale,
  BrainCircuit,
  MessageSquare,
  AlertTriangle,
  CheckCircle2,
  FileSearch,
  BookOpen,
  HelpCircle,
  TrendingUp,
  Award
} from "lucide-react";

interface DebateViewerProps {
  debates: DebateSession[];
  metrics?: DebateMetrics;
}

export const DebateViewer: React.FC<DebateViewerProps> = ({ debates, metrics }) => {
  const [selectedDebateIndex, setSelectedDebateIndex] = useState(0);

  if (!debates || debates.length === 0) {
    return (
      <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-10 text-center text-[#888] font-mono shadow-2xl">
        <Swords className="w-10 h-10 text-[#f59e0b] mx-auto mb-3 opacity-70 animate-pulse" />
        <h3 className="text-sm font-bold text-white mb-1 uppercase tracking-wider">Independent Multi-Agent Debate Engine</h3>
        <p className="text-xs text-[#777] max-w-md mx-auto">
          No multi-agent debates recorded yet. Run research cycles to initiate independent investigations and adversarial debates between Agent A (Builder) and Agent B (Adversary).
        </p>
      </div>
    );
  }

  const activeDebate = debates[selectedDebateIndex] || debates[0];

  // Safely parse transcript
  let parsedTranscript: DebateTranscriptEntry[] = [];
  if (Array.isArray(activeDebate.transcript)) {
    parsedTranscript = activeDebate.transcript;
  } else if (typeof activeDebate.transcript === "string") {
    try {
      parsedTranscript = JSON.parse(activeDebate.transcript);
    } catch {
      parsedTranscript = [];
    }
  }

  // Safely parse concessions & adjudication
  const concessions = typeof activeDebate.concessions === "string"
    ? JSON.parse(activeDebate.concessions || "{}")
    : (activeDebate.concessions || {});

  const adj = typeof activeDebate.adjudication === "string"
    ? JSON.parse(activeDebate.adjudication || "{}")
    : (activeDebate.adjudication || {});

  const aConcessions = concessions.agent_a_concessions || [];
  const bConcessions = concessions.agent_b_concessions || [];
  const fatalTensions = concessions.unresolved_fatal_tensions || [];

  return (
    <div className="space-y-6">
      {/* Top Engine Banner & Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-[#0c0c0c] border border-[#3b82f644] rounded-xl p-4 flex items-center gap-3 shadow-lg">
          <div className="p-2.5 rounded-lg bg-[#3b82f615] text-[#3b82f6] border border-[#3b82f633]">
            <BrainCircuit className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#3b82f6]">Agent A (Researcher)</span>
            <p className="text-xs font-bold text-white">Constructive Argument Builder</p>
            <span className="text-[10px] text-[#777] font-mono">Isolated Context & Queries</span>
          </div>
        </div>

        <div className="bg-[#0c0c0c] border border-[#ef444444] rounded-xl p-4 flex items-center gap-3 shadow-lg">
          <div className="p-2.5 rounded-lg bg-[#ef444415] text-[#ef4444] border border-[#ef444433]">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#ef4444]">Agent B (Adversary)</span>
            <p className="text-xs font-bold text-white">Critical Defeater Analyst</p>
            <span className="text-[10px] text-[#777] font-mono">Counter-Hypothesis Search</span>
          </div>
        </div>

        <div className="bg-[#0c0c0c] border border-[#10b98144] rounded-xl p-4 flex items-center gap-3 shadow-lg">
          <div className="p-2.5 rounded-lg bg-[#10b98115] text-[#10b981] border border-[#10b98133]">
            <Scale className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#10b981]">Neutral Adjudicator</span>
            <p className="text-xs font-bold text-white">Judicial Synthesis Pass</p>
            <span className="text-[10px] text-[#777] font-mono">Audits Evidence vs AI Consensus</span>
          </div>
        </div>

        <div className="bg-[#0c0c0c] border border-[#f59e0b44] rounded-xl p-4 flex items-center gap-3 shadow-lg">
          <div className="p-2.5 rounded-lg bg-[#f59e0b15] text-[#f59e0b] border border-[#f59e0b33]">
            <TrendingUp className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-[#f59e0b]">Audited Sources</span>
            <p className="text-xs font-bold text-white">{activeDebate.total_sources_audited || 0} Academic Sources</p>
            <span className="text-[10px] text-[#777] font-mono">A: {activeDebate.agent_a_sources_count || 0} | B: {activeDebate.agent_b_sources_count || 0}</span>
          </div>
        </div>
      </div>

      {/* Main Debate Panel */}
      <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 shadow-2xl text-[#d1d1d1]">
        {/* Header & Session Selector */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[#222] mb-5">
          <div>
            <div className="flex items-center gap-2">
              <Swords className="w-4 h-4 text-[#f59e0b]" />
              <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase">
                MULTI-AGENT DEBATE SESSION // CYCLE #{activeDebate.cycle_num}
              </h3>
            </div>
            <p className="text-[11px] font-mono text-[#888] mt-1">
              Stage: <span className="text-white font-semibold">{activeDebate.stage}</span> | Verdict:{" "}
              <span className="text-[#10b981] font-bold">{activeDebate.verdict}</span>
            </p>
          </div>

          {/* Session Switcher */}
          <div className="flex items-center gap-1.5 overflow-x-auto max-w-full pb-1">
            {debates.map((d, idx) => (
              <button
                key={d.id || idx}
                onClick={() => setSelectedDebateIndex(idx)}
                className={`px-3 py-1 rounded text-[11px] font-mono transition-all ${
                  selectedDebateIndex === idx
                    ? "bg-[#f59e0b] text-black font-bold shadow-[0_0_10px_rgba(245,158,11,0.5)]"
                    : "bg-[#111] hover:bg-[#222] text-[#888] hover:text-[#d1d1d1] border border-[#222]"
                }`}
              >
                Cycle #{d.cycle_num}
              </button>
            ))}
          </div>
        </div>

        {/* Central Question Banner */}
        <div className="bg-[#050505] border border-[#f59e0b33] rounded-lg p-4 mb-6">
          <div className="flex items-center justify-between gap-2 mb-1">
            <span className="text-[10px] uppercase font-mono tracking-widest text-[#f59e0b] font-bold">
              Dialectical Inquiry Topic
            </span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#f59e0b20] text-[#f59e0b] border border-[#f59e0b44]">
              {activeDebate.rounds_count || 4} Rounds Completed
            </span>
          </div>
          <p className="text-sm font-mono text-white font-medium">{activeDebate.question}</p>
        </div>

        {/* Dual Agreement Calibration Bar */}
        <div className="bg-[#111] border border-[#2a2a2a] rounded-xl p-4 mb-6">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono text-[#aaa] uppercase font-bold flex items-center gap-1.5">
              <Award className="w-3.5 h-3.5 text-[#f59e0b]" /> Epistemic Calibration & Agreement Metrics
            </span>
            <span className="text-[10px] font-mono text-[#777]">Strict Isolation Audit</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs font-mono">
            <div className="bg-[#0a0a0a] p-3 rounded border border-[#222]">
              <span className="text-[10px] text-[#38bdf8] block mb-1">Evidence Agreement Score</span>
              <div className="flex items-center gap-2">
                <div className="w-full bg-[#222] h-2 rounded-full overflow-hidden">
                  <div
                    className="bg-[#38bdf8] h-full rounded-full transition-all"
                    style={{ width: `${(activeDebate.evidence_agreement_score || 7.0) * 10}%` }}
                  />
                </div>
                <span className="font-bold text-white">{activeDebate.evidence_agreement_score?.toFixed(1) || "7.2"}/10</span>
              </div>
              <span className="text-[9px] text-[#666] mt-1 block">Objective academic literature overlap</span>
            </div>

            <div className="bg-[#0a0a0a] p-3 rounded border border-[#222]">
              <span className="text-[10px] text-[#f59e0b] block mb-1">AI Rhetorical Agreement Score</span>
              <div className="flex items-center gap-2">
                <div className="w-full bg-[#222] h-2 rounded-full overflow-hidden">
                  <div
                    className="bg-[#f59e0b] h-full rounded-full transition-all"
                    style={{ width: `${(activeDebate.ai_agreement_score || 5.0) * 10}%` }}
                  />
                </div>
                <span className="font-bold text-white">{activeDebate.ai_agreement_score?.toFixed(1) || "5.4"}/10</span>
              </div>
              <span className="text-[9px] text-[#666] mt-1 block">Conversational concession resistance</span>
            </div>

            <div className="bg-[#0a0a0a] p-3 rounded border border-[#222]">
              <span className="text-[10px] text-[#10b981] block mb-1">Adjudicator Confidence</span>
              <div className="flex items-center justify-between">
                <span className="font-bold text-white">{activeDebate.final_confidence || "PLAUSIBLE"}</span>
                <span className="text-[10px] px-2 py-0.5 rounded bg-[#10b98120] text-[#10b981] font-bold">
                  Score: {activeDebate.adjudicator_score?.toFixed(1) || "7.2"}/10
                </span>
              </div>
              <span className="text-[9px] text-[#666] mt-1 block">Final calibrated probability</span>
            </div>
          </div>
          {adj.agreement_analysis && (
            <p className="text-[11px] font-mono text-[#888] mt-3 bg-[#080808] p-2.5 rounded border border-[#1a1a1a] leading-relaxed">
              <span className="text-[#f59e0b] font-semibold">Adjudicator Agreement Analysis:</span> {adj.agreement_analysis}
            </p>
          )}
        </div>

        {/* Multi-Round Debate Dialogue Transcript */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-xs font-mono uppercase tracking-wider font-bold text-white flex items-center gap-2">
              <MessageSquare className="w-3.5 h-3.5 text-[#3b82f6]" /> Multi-Round Debate Transcript
            </h4>
            <span className="text-[10px] font-mono text-[#666]">Isolated Contexts</span>
          </div>

          <div className="space-y-4">
            {parsedTranscript.map((entry, idx) => {
              const isAgentA = entry.agent === "Agent A";
              const isAgentB = entry.agent === "Agent B";
              const isAdjudicator = entry.agent === "Adjudicator";

              return (
                <div
                  key={idx}
                  className={`p-4 rounded-xl border font-mono transition-all ${
                    isAgentA
                      ? "bg-[#06101e] border-[#3b82f644] ml-0 mr-4 md:mr-12"
                      : isAgentB
                      ? "bg-[#180808] border-[#ef444444] ml-4 md:ml-12 mr-0"
                      : "bg-[#091a12] border-[#10b98144] mx-2 md:mx-6"
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span
                        className={`text-[10px] px-2 py-0.5 rounded font-bold uppercase ${
                          isAgentA
                            ? "bg-[#3b82f633] text-[#60a5fa] border border-[#3b82f655]"
                            : isAgentB
                            ? "bg-[#ef444433] text-[#f87171] border border-[#ef444455]"
                            : "bg-[#10b98133] text-[#34d399] border border-[#10b98155]"
                        }`}
                      >
                        {entry.agent} ({entry.role})
                      </span>
                      <span className="text-[10px] text-[#666]">Round {entry.round}</span>
                    </div>
                  </div>

                  <p
                    className={`text-xs leading-relaxed whitespace-pre-wrap ${
                      isAgentA ? "text-[#93c5fd]" : isAgentB ? "text-[#fca5a5]" : "text-[#a7f3d0]"
                    }`}
                  >
                    {entry.content}
                  </p>

                  {entry.citations && entry.citations.length > 0 && (
                    <div className="mt-3 pt-2 border-t border-[#ffffff15]">
                      <span className="text-[10px] text-[#777] uppercase font-bold block mb-1">
                        Citations & Primary Evidence:
                      </span>
                      <ul className="space-y-0.5">
                        {entry.citations.map((c, cIdx) => (
                          <li key={cIdx} className="text-[10px] text-[#aaa] flex items-start gap-1.5">
                            <BookOpen className="w-3 h-3 text-[#f59e0b] shrink-0 mt-0.5" />
                            <span>{c}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* Concessions & Unresolved Fatal Tensions Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6 font-mono">
          {/* Agent A Concessions */}
          <div className="bg-[#050505] border border-[#3b82f633] rounded-xl p-4">
            <h4 className="text-[11px] font-bold text-[#60a5fa] uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" /> Agent A Concessions
            </h4>
            {aConcessions.length > 0 ? (
              <ul className="space-y-1.5">
                {aConcessions.map((c: string, idx: number) => (
                  <li key={idx} className="text-[11px] text-[#93c5fd] bg-[#0c1424] p-2 rounded border border-[#1e3a5f] leading-relaxed">
                    • {c}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-[10px] text-[#666]">No explicit concessions recorded.</p>
            )}
          </div>

          {/* Agent B Concessions */}
          <div className="bg-[#050505] border border-[#ef444433] rounded-xl p-4">
            <h4 className="text-[11px] font-bold text-[#f87171] uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" /> Agent B Concessions
            </h4>
            {bConcessions.length > 0 ? (
              <ul className="space-y-1.5">
                {bConcessions.map((c: string, idx: number) => (
                  <li key={idx} className="text-[11px] text-[#fca5a5] bg-[#240c0c] p-2 rounded border border-[#5f1e1e] leading-relaxed">
                    • {c}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-[10px] text-[#666]">No explicit concessions recorded.</p>
            )}
          </div>

          {/* Unresolved Fatal Tensions */}
          <div className="bg-[#050505] border border-[#f59e0b33] rounded-xl p-4">
            <h4 className="text-[11px] font-bold text-[#f59e0b] uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5" /> Surviving Fatal Tensions
            </h4>
            {fatalTensions.length > 0 ? (
              <ul className="space-y-1.5">
                {fatalTensions.map((t: string, idx: number) => (
                  <li key={idx} className="text-[11px] text-[#fcd34d] bg-[#24180c] p-2 rounded border border-[#5f401e] leading-relaxed">
                    • {t}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-[10px] text-[#666]">No fatal tensions identified.</p>
            )}
          </div>
        </div>

        {/* Final Adjudicator Synthesis Box */}
        <div className="bg-[#050505] border border-[#10b98144] rounded-xl p-5 font-mono">
          <div className="flex items-center gap-2 mb-3 text-[#10b981]">
            <Scale className="w-4 h-4" />
            <h4 className="text-xs font-bold uppercase tracking-wider">Neutral Adjudication & Updated Conclusion</h4>
          </div>

          <div className="space-y-3">
            <div className="bg-[#081a10] border border-[#10b98133] p-3.5 rounded-lg">
              <span className="text-[10px] text-[#10b981] font-bold uppercase block mb-1">Judicial Verdict</span>
              <p className="text-xs text-white leading-relaxed font-semibold">
                {adj.updated_conclusion || activeDebate.question}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="bg-[#0a0a0a] p-3 rounded border border-[#222]">
                <span className="text-[10px] text-[#38bdf8] font-bold uppercase block mb-1">Strongest Affirmed Premise</span>
                <p className="text-[#d1d1d1] text-[11px] leading-relaxed">{adj.strongest_affirmed_point || "Modal contingency requirements"}</p>
              </div>

              <div className="bg-[#0a0a0a] p-3 rounded border border-[#222]">
                <span className="text-[10px] text-[#ef4444] font-bold uppercase block mb-1">Strongest Counter Objection</span>
                <p className="text-[#d1d1d1] text-[11px] leading-relaxed">{adj.strongest_counter_point || "Inferential gap to personal divine agency"}</p>
              </div>
            </div>

            {adj.unresolved_inferential_gaps && (
              <div className="bg-[#0a0a0a] p-3 rounded border border-[#222] text-xs">
                <span className="text-[10px] text-[#f59e0b] font-bold uppercase block mb-1">Unresolved Inferential Gaps</span>
                <p className="text-[#d1d1d1] text-[11px] leading-relaxed">{adj.unresolved_inferential_gaps}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
