import React from "react";
import { Proposition } from "../types";
import { GitCommit } from "lucide-react";

interface PropositionMatrixProps {
  propositions: Proposition[];
}

export const PropositionMatrix: React.FC<PropositionMatrixProps> = ({ propositions }) => {
  const getStatusBadge = (status: string) => {
    switch (status) {
      case "HIGHLY_PLAUSIBLE":
      case "SUPPORTED":
        return <span className="px-2 py-0.5 rounded bg-[#10b98115] text-[#10b981] border border-[#10b98140] text-[10px] font-mono font-bold">SUPPORTED</span>;
      case "CHALLENGED":
      case "PROBABLY_FALSE":
        return <span className="px-2 py-0.5 rounded bg-[#ef444415] text-[#ef4444] border border-[#ef444440] text-[10px] font-mono font-bold">CHALLENGED</span>;
      default:
        return <span className="px-2 py-0.5 rounded bg-[#f59e0b15] text-[#f59e0b] border border-[#f59e0b40] text-[10px] font-mono font-bold">UNDER EVALUATION</span>;
    }
  };

  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="pb-4 border-b border-[#222] mb-5">
        <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase flex items-center gap-2">
          <GitCommit className="w-4 h-4 text-[#f59e0b]" /> PROPOSITION CHAIN EVALUATION MATRIX (P1 TO P8)
        </h3>
        <p className="text-[10px] font-mono text-[#666] mt-0.5">
          Strict conceptual separation: Proving a necessary foundation ($P_1$) does NOT automatically prove a personal God ($P_5$) or a religion ($P_8$).
        </p>
      </div>

      <div className="space-y-3">
        {propositions.map((p) => (
          <div key={p.code} className="bg-[#050505] border border-[#1f1f1f] rounded-lg p-4 hover:border-[#2a2a2a] transition-colors">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-2">
              <div className="flex items-center gap-3">
                <span className="w-8 h-8 rounded bg-[#111] border border-[#f59e0b44] text-[#f59e0b] font-mono text-xs font-bold flex items-center justify-center">
                  {p.code}
                </span>
                <h4 className="text-xs font-mono font-bold text-white">{p.statement}</h4>
              </div>
              <div>{getStatusBadge(p.status)}</div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs font-mono text-[#aaa] mt-3 pt-3 border-t border-[#1a1a1a]">
              <div>
                <span className="text-[#3b82f6] font-bold block mb-0.5 uppercase text-[10px]">Evidence Summary:</span>
                <p className="text-[#d1d1d1] leading-relaxed">{p.evidence_summary || "Under first-principles evaluation."}</p>
              </div>
              <div>
                <span className="text-[#ef4444] font-bold block mb-0.5 uppercase text-[10px]">Key Objections:</span>
                <p className="text-[#d1d1d1] leading-relaxed">{p.key_objections || "None recorded yet."}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

