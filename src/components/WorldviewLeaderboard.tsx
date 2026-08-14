import React from "react";
import { Worldview } from "../types";
import { Compass, ShieldCheck, Zap, HeartHandshake } from "lucide-react";

interface WorldviewLeaderboardProps {
  worldviews: Worldview[];
}

export const WorldviewLeaderboard: React.FC<WorldviewLeaderboardProps> = ({ worldviews }) => {
  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="pb-4 border-b border-[#222] mb-5 flex flex-col md:flex-row md:items-center justify-between gap-2">
        <div>
          <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase flex items-center gap-2">
            <Compass className="w-4 h-4 text-[#f59e0b]" /> COMPETING WORLDVIEWS & TRADITIONS MATRIX ({worldviews.length})
          </h3>
          <p className="text-[10px] font-mono text-[#666] mt-0.5">
            Evaluates Possibility/Plausibility, Logical Coherence, and Faith/Meaning Sufficiency across 19 metaphysical frameworks and historical traditions.
          </p>
        </div>
        <div className="flex gap-2 font-mono text-[10px]">
          <span className="px-2 py-0.5 rounded bg-[#10b98115] text-[#10b981] border border-[#10b98144]">TOP_TIER (75-100)</span>
          <span className="px-2 py-0.5 rounded bg-[#3b82f615] text-[#3b82f6] border border-[#3b82f644]">VIABLE (50-74)</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {worldviews.map((w, idx) => {
          const plaus = w.plausibility ?? 70.0;
          const coh = w.coherence_score ?? 75.0;
          const faith = w.faith_sufficiency_score ?? 60.0;
          const minS = w.min_score ?? Math.max(0, Math.round(w.score - 8));
          const maxS = w.max_score ?? Math.min(100, Math.round(w.score + 8));
          const rankTier = w.rank || (w.score >= 75 ? "TOP_TIER_COMPETITOR" : (w.score >= 50 ? "VIABLE_ALTERNATIVE" : "SPECULATIVE_MODEL"));

          return (
            <div key={w.name} className="bg-[#050505] border border-[#1f1f1f] rounded-xl p-4 flex flex-col justify-between hover:border-[#333] transition-colors relative group">
              <div>
                {/* Header Title & Rank Badge */}
                <div className="flex items-start justify-between gap-2 mb-2">
                  <div>
                    <span className="text-[10px] font-mono text-[#f59e0b] font-bold block">
                      #{idx + 1} • {rankTier.replace('_', ' ')}
                    </span>
                    <h4 className="text-xs font-mono font-bold text-white flex items-center gap-2 mt-0.5">
                      {w.name}
                    </h4>
                  </div>
                  <span className="font-mono text-xs px-2 py-1 rounded bg-[#111] text-[#f59e0b] border border-[#f59e0b44] font-bold whitespace-nowrap">
                    [{minS.toFixed(0)} - {maxS.toFixed(0)}]
                  </span>
                </div>

                {/* Overall Score Progress Bar */}
                <div className="w-full bg-[#111] rounded-full h-1.5 mb-3 border border-[#1f1f1f]">
                  <div
                    className="bg-[#f59e0b] h-1.5 rounded-full transition-all duration-500 shadow-[0_0_8px_#f59e0b]"
                    style={{ width: `${Math.min(Math.max(w.score, 5), 100)}%` }}
                  />
                </div>

                {/* Three Core Sub-Metrics requested by user */}
                <div className="grid grid-cols-3 gap-1.5 bg-[#0a0a0a] border border-[#1a1a1a] rounded-lg p-2 mb-3 text-[10px] font-mono">
                  <div className="text-center">
                    <span className="text-[#666] block text-[9px] uppercase flex items-center justify-center gap-1">
                      <Zap className="w-2.5 h-2.5 text-[#3b82f6]" /> Possibility
                    </span>
                    <span className="text-[#3b82f6] font-bold text-xs">{plaus.toFixed(0)}/100</span>
                  </div>

                  <div className="text-center border-x border-[#1f1f1f]">
                    <span className="text-[#666] block text-[9px] uppercase flex items-center justify-center gap-1">
                      <ShieldCheck className="w-2.5 h-2.5 text-[#10b981]" /> Coherence
                    </span>
                    <span className="text-[#10b981] font-bold text-xs">{coh.toFixed(0)}/100</span>
                  </div>

                  <div className="text-center">
                    <span className="text-[#666] block text-[9px] uppercase flex items-center justify-center gap-1">
                      <HeartHandshake className="w-2.5 h-2.5 text-[#f59e0b]" /> Faith
                    </span>
                    <span className="text-[#f59e0b] font-bold text-xs">{faith.toFixed(0)}/100</span>
                  </div>
                </div>

                <div className="space-y-2 text-xs font-mono text-[#aaa]">
                  <div>
                    <span className="text-[#666] block text-[10px] uppercase font-mono">Explanatory Power</span>
                    <p className="text-[#d1d1d1] line-clamp-2">{w.explanatory_power || "Evaluated under first-principles synthesis."}</p>
                  </div>
                  <div>
                    <span className="text-[#666] block text-[10px] uppercase font-mono">Key Supporting Evidence</span>
                    <p className="text-[#10b981] line-clamp-2">{w.key_evidence || "Pending."}</p>
                  </div>
                  <div>
                    <span className="text-[#666] block text-[10px] uppercase font-mono">Key Challenges / Objections</span>
                    <p className="text-[#ef4444] line-clamp-2">{w.key_objections || "Pending."}</p>
                  </div>
                </div>
              </div>

              <div className="mt-3 pt-2 border-t border-[#1a1a1a] flex justify-between items-center text-[10px] font-mono text-[#666]">
                <span>Status: <span className="text-[#f59e0b]">{w.status}</span></span>
                <span>Synthesized Score: <strong className="text-white">{w.score.toFixed(1)}</strong></span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

