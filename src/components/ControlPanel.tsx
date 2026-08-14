import React, { useState } from "react";
import { Play, Pause, StepForward, FileText, Sparkles, Layers, RotateCcw, Flame } from "lucide-react";

interface ControlPanelProps {
  isAutoRunning: boolean;
  isLoadingStep: boolean;
  isLoadingStage: boolean;
  isLoadingAll: boolean;
  onRunStep: () => void;
  onRunStage: () => void;
  onRunAll: () => void;
  onToggleAuto: () => void;
  onReset: () => void;
  onGenerateReport: () => void;
}

export const ControlPanel: React.FC<ControlPanelProps> = ({
  isAutoRunning,
  isLoadingStep,
  isLoadingStage,
  isLoadingAll,
  onRunStep,
  onRunStage,
  onRunAll,
  onToggleAuto,
  onReset,
  onGenerateReport,
}) => {
  const [showResetConfirm, setShowResetConfirm] = useState(false);

  const isBusy = isLoadingStep || isLoadingStage || isLoadingAll || isAutoRunning;

  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-4 md:p-5 mb-6 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="flex flex-col xl:flex-row items-start xl:items-center justify-between gap-4">
        <div>
          <h2 className="text-sm font-bold uppercase tracking-widest text-[#f59e0b] font-mono flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-[#f59e0b]" /> RESEARCH ORCHESTRATION & CURRICULUM CONTROL
          </h2>
          <p className="text-[11px] text-[#666] font-mono mt-0.5">
            Execute single 4-round debates, run all questions across the active stage, or run full 12-stage curriculum to final decision.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {/* Step Button */}
          <button
            onClick={onRunStep}
            disabled={isBusy}
            title="Execute 1 full 4-round adversarial debate on the current question"
            className="flex items-center gap-1.5 px-3 py-2 rounded bg-[#1e293b] hover:bg-[#334155] border border-[#38bdf844] disabled:bg-[#151515] disabled:text-[#444] disabled:border-[#222] text-[#38bdf8] font-mono font-bold text-xs transition-colors"
          >
            <StepForward className="w-3.5 h-3.5" />
            {isLoadingStep ? "DEBATING..." : "RUN SINGLE CYCLE"}
          </button>

          {/* Run Current Stage Button */}
          <button
            onClick={onRunStage}
            disabled={isBusy}
            title="Investigate all 4 questions in the active stage"
            className="flex items-center gap-1.5 px-3 py-2 rounded bg-[#1e293b] hover:bg-[#2563eb] border border-[#3b82f644] disabled:bg-[#151515] disabled:text-[#444] disabled:border-[#222] text-[#93c5fd] hover:text-white font-mono font-bold text-xs transition-colors"
          >
            <Layers className="w-3.5 h-3.5" />
            {isLoadingStage ? "RUNNING STAGE..." : "RUN CURRENT STAGE"}
          </button>

          {/* Run All 12 Stages & All Questions */}
          <button
            onClick={onRunAll}
            disabled={isBusy}
            title="Execute full autonomous curriculum across all 12 stages and 48 questions until comprehensive decision"
            className="flex items-center gap-1.5 px-3.5 py-2 rounded bg-gradient-to-r from-[#f59e0b] to-[#d97706] text-black hover:brightness-110 disabled:opacity-40 font-mono font-bold text-xs transition-all shadow-[0_0_15px_rgba(245,158,11,0.3)]"
          >
            <Flame className="w-3.5 h-3.5 text-black" />
            {isLoadingAll ? "RUNNING ALL STAGES..." : "RUN ALL 12 STAGES"}
          </button>

          {/* Continuous Loop Toggle */}
          <button
            onClick={onToggleAuto}
            className={`flex items-center gap-1.5 px-3 py-2 rounded font-mono font-bold text-xs transition-colors ${
              isAutoRunning
                ? "bg-[#f59e0b] hover:bg-[#d97706] text-black shadow-[0_0_12px_rgba(245,158,11,0.3)]"
                : "bg-[#10b981] hover:bg-[#059669] text-black shadow-[0_0_12px_rgba(16,185,129,0.3)]"
            }`}
          >
            {isAutoRunning ? (
              <>
                <Pause className="w-3.5 h-3.5" /> PAUSE AUTO
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5" /> AUTONOMOUS LOOP
              </>
            )}
          </button>

          {/* Generate Report Button */}
          <button
            onClick={onGenerateReport}
            className="flex items-center gap-1.5 px-3 py-2 rounded bg-[#111] hover:bg-[#1a1a1a] border border-[#f59e0b44] text-[#f59e0b] hover:text-white font-mono font-bold text-xs transition-colors"
          >
            <FileText className="w-3.5 h-3.5 text-[#f59e0b]" /> COMPILE REPORT
          </button>

          {/* Reset Confirmation / Action */}
          {showResetConfirm ? (
            <div className="flex items-center gap-1 bg-[#1a0f0f] border border-[#ef444466] p-1 rounded">
              <span className="text-[10px] font-mono text-[#ef4444] px-1 font-bold">Confirm Reset?</span>
              <button
                onClick={() => {
                  onReset();
                  setShowResetConfirm(false);
                }}
                className="px-2 py-1 rounded bg-[#ef4444] text-white text-[10px] font-mono font-bold hover:bg-[#dc2626]"
              >
                YES, RESET
              </button>
              <button
                onClick={() => setShowResetConfirm(false)}
                className="px-2 py-1 rounded bg-[#222] text-[#aaa] text-[10px] font-mono hover:bg-[#333]"
              >
                CANCEL
              </button>
            </div>
          ) : (
            <button
              onClick={() => setShowResetConfirm(true)}
              disabled={isBusy}
              title="Reset session and database back to stage 1"
              className="p-2 rounded bg-[#111] hover:bg-[#1a1111] border border-[#333] hover:border-[#ef444444] text-[#777] hover:text-[#ef4444] transition-colors disabled:opacity-40"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
