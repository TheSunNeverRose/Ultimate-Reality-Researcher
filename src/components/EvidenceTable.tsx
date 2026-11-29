import React, { useState } from "react";
import { EvidenceItem } from "../types";
import { Database, Search, ExternalLink } from "lucide-react";

interface EvidenceTableProps {
  evidence: EvidenceItem[];
}

export const EvidenceTable: React.FC<EvidenceTableProps> = ({ evidence }) => {
  const [searchTerm, setSearchTerm] = useState("");

  const filtered = evidence.filter(
    (e) =>
      e.claim.toLowerCase().includes(searchTerm.toLowerCase()) ||
      e.source.toLowerCase().includes(searchTerm.toLowerCase()) ||
      e.source_type.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="bg-[#0a0a0a] border border-[#222] rounded-xl p-5 text-[#d1d1d1] shadow-[0_4px_20px_rgba(0,0,0,0.6)]">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-[#222] mb-5">
        <div>
          <h3 className="text-xs font-mono font-bold tracking-widest text-[#f59e0b] uppercase flex items-center gap-2">
            <Database className="w-4 h-4 text-[#f59e0b]" /> PERSISTENT EVIDENCE LEDGER
          </h3>
          <p className="text-[10px] font-mono text-[#666] mt-0.5">
            Claims and source metadata recorded by the project; entries are not independently verified.
          </p>
        </div>

        {/* Search */}
        <div className="relative w-full md:w-64">
          <Search className="w-3.5 h-3.5 text-[#666] absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search evidence..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-[#050505] border border-[#2a2a2a] rounded px-3 py-1.5 pl-8 text-xs font-mono text-[#d1d1d1] focus:outline-none focus:border-[#f59e0b]"
          />
        </div>
      </div>

      {filtered.length === 0 ? (
        <p className="text-xs font-mono text-[#666] text-center py-6">No evidence items match query.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono text-[#d1d1d1]">
            <thead className="bg-[#050505] text-[#666] text-[10px] uppercase border-b border-[#222]">
              <tr>
                <th className="p-3">Claim / Research Question</th>
                <th className="p-3">Source & Type</th>
                <th className="p-3">Supports</th>
                <th className="p-3">Challenges</th>
                <th className="p-3">Source signal*</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1a1a1a]">
              {filtered.map((item) => {
                return (
                  <tr
                    key={item.id}
                    className="hover:bg-[#111] transition-colors"
                  >
                    <td className="p-3 font-medium text-white max-w-xs leading-relaxed">
                      {item.claim}
                    </td>
                    <td className="p-3 max-w-xs">
                      <div className="flex items-center gap-1 font-bold text-[#3b82f6]">
                        {item.source}
                        {item.source_url && (
                          <a
                            href={item.source_url}
                            target="_blank"
                            rel="noreferrer"
                            className="text-[#666] hover:text-[#3b82f6]"
                          >
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        )}
                      </div>
                      <span className="text-[10px] text-[#666] block">{item.source_type}</span>
                    </td>
                    <td className="p-3 text-[#10b981] max-w-xs">
                      {item.supports_hypothesis || "General"}
                    </td>
                    <td className="p-3 text-[#ef4444] max-w-xs">
                      {item.challenges_hypothesis || "None"}
                    </td>
                    <td className="p-3">
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-[#050505] text-[#f59e0b] border border-[#f59e0b33] font-bold">
                        {(item.reliability_score * 100).toFixed(0)} / 100
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <p className="text-[10px] font-mono text-[#666] mt-3">* A heuristic metadata score, not a probability, peer-review certification, or verification of the claim.</p>
        </div>
      )}
    </div>
  );
};

