import React from "react";
import { Worldview } from "../types";
import { Compass } from "lucide-react";

interface WorldviewLeaderboardProps {
  worldviews: Worldview[];
}

export const WorldviewLeaderboard: React.FC<WorldviewLeaderboardProps> = ({ worldviews }) => {
  const assessedCount = worldviews.filter((w) => w.status === "ASSESSED").length;
  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="pb-4 border-b border-[#222] mb-5 flex flex-col md:flex-row md:items-center justify-between gap-2">
        <div>
          <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase flex items-center gap-2">
            <Compass className="w-4 h-4 text-[#f59e0b]" /> COMPETING WORLDVIEWS & TRADITIONS MATRIX ({worldviews.length})
          </h3>
          <p className="text-[10px] font-mono text-[#666] mt-0.5">
            {assessedCount} of {worldviews.length} candidates have complete criteria and rationale recorded. Candidate order is not a ranking of truth.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {worldviews.map((w) => {
          const evaluated = w.status === "ASSESSED" && Boolean(w.criteria_scores_json);

          return (
            <div key={w.name} className="bg-[#050505] border border-[#1f1f1f] rounded-xl p-4 flex flex-col justify-between hover:border-[#333] transition-colors relative group">
              <div>
                {/* Header Title & Rank Badge */}
                <div className="flex items-start justify-between gap-2 mb-2">
                  <div>
                    <span className="text-[10px] font-mono text-[#f59e0b] font-bold block">
                      {evaluated ? "ASSESSED" : "NOT ASSESSED"}
                    </span>
                    <h4 className="text-xs font-mono font-bold text-white flex items-center gap-2 mt-0.5">
                      {w.name}
                    </h4>
                  </div>
                  {evaluated && <span className="font-mono text-xs px-2 py-1 rounded bg-[#111] text-[#f59e0b] border border-[#f59e0b44] font-bold whitespace-nowrap">Score {w.score.toFixed(1)}</span>}
                </div>

                <p className="text-[10px] font-mono text-[#777] mb-3">{evaluated ? "Scores are heuristic summaries, not probabilities or measurements of truth." : "No sourced criteria-based assessment recorded."}</p>

                <div className="space-y-2 text-xs font-mono text-[#aaa]">
                  <div>
                    <span className="text-[#666] block text-[10px] uppercase font-mono">Explanatory Power</span>
                    <p className="text-[#d1d1d1] line-clamp-2">{w.explanatory_power || "No assessment recorded."}</p>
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
                {evaluated && <span>Recorded score: <strong className="text-white">{w.score.toFixed(1)}</strong></span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

