import React from "react";
import { SessionState } from "../types";
import { RefreshCw, Award } from "lucide-react";

interface HeaderProps {
  state: SessionState;
  isAutoRunning: boolean;
  onRefresh: () => void;
}

export const Header: React.FC<HeaderProps> = ({ state, isAutoRunning, onRefresh }) => {
  const getConfidenceBadgeColor = (conf: string) => {
    switch (conf) {
      case "CERTAIN": return "bg-[#10b98115] text-[#10b981] border-[#10b98140]";
      case "VERY_LIKELY": return "bg-[#06b6d415] text-[#06b6d4] border-[#06b6d440]";
      case "PROBABLY": return "bg-[#3b82f615] text-[#3b82f6] border-[#3b82f640]";
      case "SLIGHTLY_MORE_PLAUSIBLE": return "bg-[#f59e0b15] text-[#f59e0b] border-[#f59e0b40]";
      case "UNDETERMINED": return "bg-[#f59e0b20] text-[#f59e0b] border-[#f59e0b50]";
      default: return "bg-[#2a2a2a] text-[#888] border-[#333]";
    }
  };

  return (
    <header className="flex flex-col md:flex-row justify-between items-start md:items-center px-6 py-4 border-b border-[#2a2a2a] bg-[#0a0a0a] shadow-[0_4px_20px_rgba(0,0,0,0.8)]">
      <div className="flex flex-col mb-3 md:mb-0">
        <h1 className="text-xl md:text-2xl font-bold tracking-widest text-[#f59e0b] flex items-center gap-3">
          <span className="w-3 h-3 bg-[#f59e0b] rounded-full animate-pulse shadow-[0_0_8px_#f59e0b]"></span>
          ULTIMATE REALITY RESEARCHER
        </h1>
        <p className="text-[10px] text-[#666] tracking-[0.2em] font-mono mt-0.5">
          AUTONOMOUS PHILOSOPHICAL ENGINE / VER 2.0.4
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        {/* System Mode */}
        <div className="flex flex-col items-end border-r border-[#2a2a2a] pr-4 hidden sm:flex">
          <span className="text-[10px] text-[#666] uppercase tracking-tighter font-mono">System Mode</span>
          <span className="text-xs font-mono text-[#10b981] font-bold uppercase">$0.00 / Free Tier</span>
        </div>

        {/* Provider */}
        <div className="flex flex-col items-end border-r border-[#2a2a2a] pr-4 hidden sm:flex">
          <span className="text-[10px] text-[#666] uppercase tracking-tighter font-mono">Provider</span>
          <span className="text-xs font-mono text-[#3b82f6] uppercase font-bold">Gemini-3.6-Flash</span>
        </div>

        {/* Active Stage */}
        <div className="flex flex-col items-end border-r border-[#2a2a2a] pr-4">
          <span className="text-[10px] text-[#666] uppercase tracking-tighter font-mono">Current Stage</span>
          <span className="text-xs font-mono text-[#f59e0b] font-bold uppercase">{state.current_stage || "STAGE_1_EXISTENCE"}</span>
        </div>

        {/* Cycles */}
        <div className="flex flex-col items-end border-r border-[#2a2a2a] pr-4">
          <span className="text-[10px] text-[#666] uppercase tracking-tighter font-mono">Cycles</span>
          <span className="text-xs font-mono text-white font-bold">{state.cycle_count || 0}</span>
        </div>

        {/* Confidence */}
        <div className={`px-2.5 py-1 rounded border text-xs ${getConfidenceBadgeColor(state.confidence)}`}>
          <span className="block text-[9px] uppercase font-mono text-[#888]">Confidence</span>
          <span className="font-mono font-bold flex items-center gap-1 text-xs">
            <Award className="w-3 h-3" /> {state.confidence || "UNDETERMINED"}
          </span>
        </div>

        {/* Refresh */}
        <button
          onClick={onRefresh}
          className="p-2 rounded bg-[#111] hover:bg-[#1f1f1f] border border-[#2a2a2a] text-[#888] hover:text-[#f59e0b] transition-colors"
          title="Refresh State"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isAutoRunning ? "animate-spin text-[#f59e0b]" : ""}`} />
        </button>
      </div>
    </header>
  );
};

