import React, { useState } from "react";
import { ResearchCycle } from "../types";
import { Search, ShieldAlert, GitBranch, Sparkles, ChevronRight, BookOpen } from "lucide-react";

interface CycleFeedProps {
  cycles: ResearchCycle[];
}

export const CycleFeed: React.FC<CycleFeedProps> = ({ cycles }) => {
  const [selectedCycleIndex, setSelectedCycleIndex] = useState(0);

  if (!cycles || cycles.length === 0) {
    return (
      <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-8 text-center text-[#666] font-mono">
        <BookOpen className="w-8 h-8 text-[#f59e0b] mx-auto mb-2 opacity-60" />
        <p className="text-xs">No research cycles recorded yet. Click "RUN SINGLE CYCLE" to begin investigation.</p>
      </div>
    );
  }

  const activeCycle = cycles[selectedCycleIndex] || cycles[0];

  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[#222] mb-5">
        <div>
          <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] flex items-center gap-2 uppercase">
            <Sparkles className="w-4 h-4 text-[#f59e0b]" /> LIVE_INSPECTION_FEED // CYCLE_{activeCycle.cycle_num}.LOG
          </h3>
          <p className="text-[10px] font-mono text-[#666] mt-0.5 flex items-center gap-2">
            <span>Stage: <span className="text-[#f59e0b]">{activeCycle.stage}</span></span>
            {activeCycle.is_offline_fallback === 1 ? (
              <span className="px-1.5 py-0.5 rounded bg-amber-950/80 text-amber-300 border border-amber-500/40 text-[9px] font-bold">
                ⚠️ DEGRADED OFFLINE FALLBACK
              </span>
            ) : (
              <span className="px-1.5 py-0.5 rounded bg-emerald-950/80 text-emerald-300 border border-emerald-500/40 text-[9px] font-bold">
                ⚡ LIVE GEMINI MULTI-AGENT
              </span>
            )}
          </p>
        </div>

        {/* Cycle Selector Buttons */}
        <div className="flex items-center gap-1.5 overflow-x-auto max-w-full pb-1">
          {cycles.slice(0, 10).map((c, idx) => (
            <button
              key={c.cycle_num}
              onClick={() => setSelectedCycleIndex(idx)}
              className={`px-2.5 py-1 rounded text-[11px] font-mono transition-colors ${
                selectedCycleIndex === idx
                  ? "bg-[#f59e0b] text-black font-bold shadow-[0_0_8px_rgba(245,158,11,0.4)]"
                  : "bg-[#111] hover:bg-[#1f1f1f] text-[#888] hover:text-[#d1d1d1] border border-[#222]"
              }`}
            >
              #{c.cycle_num}
            </button>
          ))}
        </div>
      </div>

      {/* Active Target Question */}
      <div className="bg-[#050505] border border-[#10b98133] rounded-lg p-3.5 mb-6">
        <span className="text-[10px] uppercase font-mono tracking-widest text-[#10b981] block mb-1">
          Target Research Question
        </span>
        <p className="text-xs font-mono text-white leading-relaxed">{activeCycle.question}</p>
      </div>

      {/* 4 Multi-Agent Roles Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        {/* 1. Researcher Role */}
        <div className="bg-[#050505] border border-[#3b82f633] rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2 text-[#3b82f6]">
            <Search className="w-4 h-4" />
            <h4 className="text-[11px] font-mono font-bold uppercase tracking-wider">1. Researcher Agent</h4>
          </div>
          <div className="text-[11px] text-[#38bdf8] font-mono whitespace-pre-wrap max-h-56 overflow-y-auto leading-relaxed bg-[#0a0a0a] p-3 rounded border border-[#1a1a1a]">
            {activeCycle.researcher_output || "Extracting primary evidence..."}
          </div>
        </div>

        {/* 2. Skeptic Role */}
        <div className="bg-[#050505] border border-[#ef444433] rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2 text-[#ef4444]">
            <ShieldAlert className="w-4 h-4" />
            <h4 className="text-[11px] font-mono font-bold uppercase tracking-wider">2. Skeptic Agent (Falsification)</h4>
          </div>
          <div className="text-[11px] text-[#f87171] font-mono whitespace-pre-wrap max-h-56 overflow-y-auto leading-relaxed bg-[#0a0a0a] p-3 rounded border border-[#1a1a1a]">
            {activeCycle.skeptic_output || "Evaluating obstructive hypotheses..."}
          </div>
        </div>

        {/* 3. Alternative Analyst Role */}
        <div className="bg-[#050505] border border-[#a855f733] rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2 text-[#a855f7]">
            <GitBranch className="w-4 h-4" />
            <h4 className="text-[11px] font-mono font-bold uppercase tracking-wider">3. Alternative Analyst</h4>
          </div>
          <div className="text-[11px] text-[#c084fc] font-mono whitespace-pre-wrap max-h-56 overflow-y-auto leading-relaxed bg-[#0a0a0a] p-3 rounded border border-[#1a1a1a]">
            {activeCycle.alt_analyst_output || "Evaluating rival worldviews..."}
          </div>
        </div>

        {/* 4. Synthesizer Role */}
        <div className="bg-[#050505] border border-[#10b98133] rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2 text-[#10b981]">
            <Sparkles className="w-4 h-4" />
            <h4 className="text-[11px] font-mono font-bold uppercase tracking-wider">4. Master Synthesizer</h4>
          </div>
          <div className="text-[11px] text-[#34d399] font-mono whitespace-pre-wrap max-h-56 overflow-y-auto leading-relaxed bg-[#0a0a0a] p-3 rounded border border-[#1a1a1a]">
            {activeCycle.synthesizer_output || "Synthesizing consensus..."}
          </div>
        </div>
      </div>

      {/* Cycle Conclusion Box */}
      <div className="bg-[#050505] border border-[#f59e0b44] rounded-xl p-4">
        <h4 className="text-[10px] font-mono font-bold text-[#f59e0b] uppercase tracking-widest mb-2 flex items-center gap-2">
          <ChevronRight className="w-3.5 h-3.5" /> CYCLE CONCLUSION SUMMARY
        </h4>
        <p className="text-xs text-white font-mono leading-relaxed mb-3 italic">
          "{activeCycle.conclusion}"
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[11px] font-mono text-[#aaa] border-t border-[#1f1f1f] pt-3">
          <div>
            <span className="text-[#10b981] font-bold block mb-0.5">Strongest Evidence:</span>
            <span>{activeCycle.strongest_evidence || "None recorded"}</span>
          </div>
          <div>
            <span className="text-[#ef4444] font-bold block mb-0.5">Strongest Objection:</span>
            <span>{activeCycle.strongest_objection || "None recorded"}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

