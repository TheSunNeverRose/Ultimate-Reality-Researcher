import React, { useState } from "react";
import { QuestionItem, QuestionsSummary } from "../types";
import { CheckCircle, Clock, AlertTriangle, HelpCircle, Layers, ArrowRight, ShieldCheck, Flame } from "lucide-react";

interface QuestionsCurriculumProps {
  stages: Array<{ id: string; name: string; desc: string }>;
  questions: QuestionItem[];
  summary?: QuestionsSummary;
  currentStage: string;
  currentQuestion: string;
  onRunStage: () => void;
  onRunAll: () => void;
  isLoadingStage: boolean;
  isLoadingAll: boolean;
  isAutoRunning: boolean;
}

export const QuestionsCurriculum: React.FC<QuestionsCurriculumProps> = ({
  stages,
  questions,
  summary,
  currentStage,
  currentQuestion,
  onRunStage,
  onRunAll,
  isLoadingStage,
  isLoadingAll,
  isAutoRunning,
}) => {
  const [selectedStageFilter, setSelectedStageFilter] = useState<string>("ALL");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");

  const totalQ = summary?.total_questions || questions.length || 48;
  const exploredQ = summary?.explored_questions || questions.filter(q => q.times_investigated > 0).length || 0;
  const progressPercent = Math.min(100, Math.round((exploredQ / totalQ) * 100));

  const filteredQuestions = questions.filter(q => {
    const stageMatch = selectedStageFilter === "ALL" || q.stage === selectedStageFilter;
    const statusMatch = statusFilter === "ALL" || q.status === statusFilter;
    return stageMatch && statusMatch;
  });

  const getStatusBadge = (status: string, times: number) => {
    switch (status) {
      case "RESOLVED":
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-[#10b98122] text-[#10b981] border border-[#10b98144]">
            <CheckCircle className="w-3 h-3" /> RESOLVED ({times}x)
          </span>
        );
      case "PARTIALLY_RESOLVED":
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-[#3b82f622] text-[#3b82f6] border border-[#3b82f644]">
            <ShieldCheck className="w-3 h-3" /> PARTIAL ({times}x)
          </span>
        );
      case "CONTESTED":
      case "INSUFFICIENT_EVIDENCE":
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-[#ef444422] text-[#ef4444] border border-[#ef444444]">
            <Flame className="w-3 h-3" /> CONTESTED ({times}x)
          </span>
        );
      case "ACTIVE":
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-[#f59e0b22] text-[#f59e0b] border border-[#f59e0b44] animate-pulse">
            <Clock className="w-3 h-3" /> IN DEBATE ({times}x)
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-[#222] text-[#777] border border-[#333]">
            <HelpCircle className="w-3 h-3" /> UNEXPLORED
          </span>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Overview Metric Banner */}
      <div className="bg-[#0c0c0c] border border-[#222] rounded-xl p-5 shadow-lg">
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <Layers className="w-5 h-5 text-[#f59e0b]" />
              <h3 className="text-base font-bold uppercase tracking-wider text-[#eee] font-mono">
                12-Stage Investigation Curriculum & Question Matrix
              </h3>
            </div>
            <p className="text-xs text-[#888] font-mono mt-1">
              Complete dialectical traversal of 48+ foundation questions across all metaphysical domains.
            </p>
          </div>

          {/* Quick Action Triggers */}
          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={onRunStage}
              disabled={isLoadingStage || isLoadingAll || isAutoRunning}
              className="px-3.5 py-2 rounded bg-[#1e293b] hover:bg-[#334155] border border-[#38bdf844] text-[#38bdf8] font-mono text-xs font-bold transition-all disabled:opacity-50"
            >
              {isLoadingStage ? "RUNNING STAGE..." : "RUN ACTIVE STAGE QUESTIONS"}
            </button>
            <button
              onClick={onRunAll}
              disabled={isLoadingStage || isLoadingAll || isAutoRunning}
              className="px-4 py-2 rounded bg-gradient-to-r from-[#f59e0b] to-[#d97706] text-black font-mono text-xs font-bold shadow-[0_0_15px_rgba(245,158,11,0.3)] hover:brightness-110 transition-all disabled:opacity-50 flex items-center gap-2"
            >
              <Flame className="w-4 h-4 text-black" />
              {isLoadingAll ? "EXECUTING ALL STAGES..." : "RUN ALL 12 STAGES TO DECISION"}
            </button>
          </div>
        </div>

        {/* Global Progress Bar */}
        <div className="mt-5 space-y-2">
          <div className="flex justify-between text-xs font-mono text-[#aaa]">
            <span>
              Curriculum Progress: <strong className="text-[#f59e0b]">{exploredQ}</strong> / {totalQ} Questions Investigated
            </span>
            <span className="text-[#f59e0b] font-bold">{progressPercent}% COMPLETE</span>
          </div>
          <div className="w-full h-2 bg-[#1a1a1a] rounded-full overflow-hidden border border-[#262626]">
            <div
              className="h-full bg-gradient-to-r from-[#f59e0b] via-[#3b82f6] to-[#10b981] transition-all duration-500 rounded-full"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        {/* Summary Chips */}
        <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-3 pt-3 border-t border-[#1a1a1a] text-center font-mono">
          <div className="bg-[#111] p-2.5 rounded border border-[#222]">
            <div className="text-[10px] text-[#666] uppercase">Total Stages</div>
            <div className="text-sm font-bold text-[#eee]">12 Stages</div>
          </div>
          <div className="bg-[#111] p-2.5 rounded border border-[#222]">
            <div className="text-[10px] text-[#666] uppercase">Explored Questions</div>
            <div className="text-sm font-bold text-[#10b981]">{exploredQ} / {totalQ}</div>
          </div>
          <div className="bg-[#111] p-2.5 rounded border border-[#222]">
            <div className="text-[10px] text-[#666] uppercase">Contested Tensions</div>
            <div className="text-sm font-bold text-[#ef4444]">{summary?.contested_questions || 0}</div>
          </div>
          <div className="bg-[#111] p-2.5 rounded border border-[#222]">
            <div className="text-[10px] text-[#666] uppercase">Active Stage</div>
            <div className="text-sm font-bold text-[#f59e0b] truncate">{currentStage.replace("STAGE_", "")}</div>
          </div>
        </div>
      </div>

      {/* Filter Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-[#0a0a0a] p-3 rounded-lg border border-[#1f1f1f]">
        <div className="flex items-center gap-2 overflow-x-auto max-w-full pb-1">
          <span className="text-xs font-mono text-[#666] uppercase font-bold mr-1">Stage:</span>
          <button
            onClick={() => setSelectedStageFilter("ALL")}
            className={`px-2.5 py-1 rounded text-xs font-mono transition-colors ${
              selectedStageFilter === "ALL" ? "bg-[#f59e0b] text-black font-bold" : "bg-[#161616] text-[#888] hover:text-[#ccc]"
            }`}
          >
            ALL (12)
          </button>
          {stages.map(s => {
            const isSelected = selectedStageFilter === s.id;
            const isCurrent = currentStage === s.id;
            return (
              <button
                key={s.id}
                onClick={() => setSelectedStageFilter(s.id)}
                className={`px-2.5 py-1 rounded text-xs font-mono whitespace-nowrap transition-colors ${
                  isSelected
                    ? "bg-[#3b82f6] text-white font-bold"
                    : isCurrent
                    ? "bg-[#f59e0b22] text-[#f59e0b] border border-[#f59e0b44]"
                    : "bg-[#161616] text-[#888] hover:text-[#ccc]"
                }`}
              >
                {s.name.split(".")[0]}. {s.name.split(". ")[1]?.split(" ")[0] || s.id}
              </button>
            );
          })}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-mono text-[#666] uppercase font-bold">Status:</span>
          <select
            value={statusFilter}
            onChange={e => setStatusFilter(e.target.value)}
            className="bg-[#141414] border border-[#2a2a2a] text-[#ccc] text-xs font-mono rounded px-2.5 py-1 focus:outline-none focus:border-[#f59e0b]"
          >
            <option value="ALL">All Statuses</option>
            <option value="UNEXPLORED">Unexplored</option>
            <option value="ACTIVE">In Debate / Active</option>
            <option value="PARTIALLY_RESOLVED">Partially Resolved</option>
            <option value="RESOLVED">Resolved</option>
            <option value="CONTESTED">Contested</option>
          </select>
        </div>
      </div>

      {/* Questions List grouped by Stage */}
      <div className="space-y-4">
        {stages
          .filter(s => selectedStageFilter === "ALL" || s.id === selectedStageFilter)
          .map(stage => {
            const stageQuestions = questions.filter(q => q.stage === stage.id);
            const isCurrentStage = currentStage === stage.id;
            const stageExploredCount = stageQuestions.filter(q => q.times_investigated > 0).length;

            return (
              <div
                key={stage.id}
                className={`border rounded-xl p-4 transition-all ${
                  isCurrentStage
                    ? "bg-[#0d0f14] border-[#3b82f666] shadow-[0_0_20px_rgba(59,130,246,0.15)]"
                    : "bg-[#0a0a0a] border-[#1f1f1f]"
                }`}
              >
                {/* Stage Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-[#1c1c1c]">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-mono font-bold px-2 py-0.5 rounded ${isCurrentStage ? "bg-[#3b82f6] text-white" : "bg-[#1a1a1a] text-[#888]"}`}>
                        {stage.name.split(".")[0]}
                      </span>
                      <h4 className="text-sm font-mono font-bold text-[#eee]">
                        {stage.name.split(". ")[1] || stage.name}
                      </h4>
                      {isCurrentStage && (
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#f59e0b22] text-[#f59e0b] border border-[#f59e0b44] font-bold">
                          ACTIVE STAGE
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-[#777] font-mono mt-1">{stage.desc}</p>
                  </div>

                  <div className="text-right font-mono text-xs text-[#888]">
                    <span className="text-[#f59e0b] font-bold">{stageExploredCount}</span> / {stageQuestions.length} Explored
                  </div>
                </div>

                {/* Questions for this stage */}
                <div className="mt-3 space-y-2.5">
                  {stageQuestions.length === 0 ? (
                    <div className="text-xs font-mono text-[#555] italic py-2">
                      Stage questions initializing...
                    </div>
                  ) : (
                    stageQuestions
                      .filter(q => statusFilter === "ALL" || q.status === statusFilter)
                      .map((q, qIdx) => {
                        const isCurrentActiveQ = currentQuestion === q.question;
                        return (
                          <div
                            key={q.id || qIdx}
                            className={`p-3 rounded-lg border font-mono transition-all ${
                              isCurrentActiveQ
                                ? "bg-[#141824] border-[#3b82f6] shadow-[0_0_12px_rgba(59,130,246,0.2)]"
                                : "bg-[#0e0e0e] border-[#1a1a1a] hover:border-[#2a2a2a]"
                            }`}
                          >
                            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-2">
                              <div className="flex items-start gap-2.5">
                                <span className="text-xs font-bold text-[#555] mt-0.5">
                                  Q{qIdx + 1}.
                                </span>
                                <div>
                                  <div className="text-xs font-bold text-[#e5e5e5] leading-relaxed">
                                    {q.question}
                                  </div>
                                  {isCurrentActiveQ && (
                                    <div className="text-[10px] text-[#38bdf8] font-bold mt-1 flex items-center gap-1">
                                      <ArrowRight className="w-3 h-3" /> Currently in active multi-agent debate cycle
                                    </div>
                                  )}
                                </div>
                              </div>
                              <div className="flex items-center gap-2 self-start sm:self-auto">
                                {getStatusBadge(q.status, q.times_investigated)}
                                {q.confidence && q.confidence !== "UNDETERMINED" && (
                                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-[#181818] text-[#aaa] border border-[#282828]">
                                    {q.confidence}
                                  </span>
                                )}
                              </div>
                            </div>

                            {/* Supporting / Counter Evidence previews */}
                            {(q.supporting_evidence || q.counterevidence) && (
                              <div className="mt-2.5 pt-2 border-t border-[#181818] grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px]">
                                {q.supporting_evidence && (
                                  <div className="text-[#10b981] bg-[#10b9810a] p-2 rounded border border-[#10b98122]">
                                    <strong className="text-[10px] uppercase text-[#10b981]">Affirmed Point:</strong> {q.supporting_evidence}
                                  </div>
                                )}
                                {q.counterevidence && (
                                  <div className="text-[#ef4444] bg-[#ef44440a] p-2 rounded border border-[#ef444422]">
                                    <strong className="text-[10px] uppercase text-[#ef4444]">Counter Defeater:</strong> {q.counterevidence}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        );
                      })
                  )}
                </div>
              </div>
            );
          })}
      </div>
    </div>
  );
};
