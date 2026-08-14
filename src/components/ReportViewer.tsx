import React from "react";
import { FileText, Download, Copy, Check } from "lucide-react";

interface ReportViewerProps {
  reportMd: string;
  onGenerate: () => void;
  isLoading: boolean;
}

export const ReportViewer: React.FC<ReportViewerProps> = ({ reportMd, onGenerate, isLoading }) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(reportMd);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([reportMd], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "Ultimate_Reality_Research_Report.md";
    a.click();
  };

  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[#222] mb-5">
        <div>
          <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase flex items-center gap-2">
            <FileText className="w-4 h-4 text-[#f59e0b]" /> COMPREHENSIVE FINAL RESEARCH REPORT
          </h3>
          <p className="text-[10px] font-mono text-[#666] mt-0.5">
            Full 25+ section academic markdown analysis synthesizing all research cycles.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={onGenerate}
            disabled={isLoading}
            className="px-3 py-1.5 rounded bg-[#f59e0b] hover:bg-[#d97706] disabled:bg-[#222] text-black font-mono font-bold text-xs transition-colors shadow-[0_0_8px_rgba(245,158,11,0.3)]"
          >
            {isLoading ? "COMPILING..." : "RECOMPILE REPORT"}
          </button>
          {reportMd && (
            <>
              <button
                onClick={handleCopy}
                className="p-1.5 rounded bg-[#111] hover:bg-[#1a1a1a] border border-[#222] text-[#888] hover:text-[#f59e0b] transition-colors"
                title="Copy Markdown"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-[#10b981]" /> : <Copy className="w-3.5 h-3.5" />}
              </button>
              <button
                onClick={handleDownload}
                className="p-1.5 rounded bg-[#111] hover:bg-[#1a1a1a] border border-[#222] text-[#888] hover:text-[#f59e0b] transition-colors"
                title="Download Markdown"
              >
                <Download className="w-3.5 h-3.5" />
              </button>
            </>
          )}
        </div>
      </div>

      {!reportMd ? (
        <div className="text-center py-10 text-[#666] font-mono">
          <p className="text-xs">No report generated yet. Click "RECOMPILE REPORT" to synthesize stored evidence.</p>
        </div>
      ) : (
        <div className="bg-[#050505] border border-[#1f1f1f] rounded-lg p-6 max-h-[600px] overflow-y-auto text-xs text-[#d1d1d1] font-mono leading-relaxed whitespace-pre-wrap">
          {reportMd}
        </div>
      )}
    </div>
  );
};

