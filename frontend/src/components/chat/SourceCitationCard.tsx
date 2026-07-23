import React, { useState } from 'react';
import { ChevronDown, ChevronUp, FileText } from 'lucide-react';
import type { SourceCitation } from '../../api/chat';

interface SourceCitationCardProps {
  source: SourceCitation;
}

export const SourceCitationCard: React.FC<SourceCitationCardProps> = ({ source }) => {
  const [expanded, setExpanded] = useState<boolean>(false);
  const relevancePct = Math.round((source.relevance_score || 0) * 100);

  return (
    <div className="bg-slate-900/60 rounded-xl border border-white/10 overflow-hidden text-xs transition-all duration-200">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between p-2.5 hover:bg-white/5 text-left transition-colors"
      >
        <div className="flex items-center space-x-2 truncate mr-2">
          <FileText className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
          <span className="font-medium text-gray-200 truncate">{source.document_name}</span>
          {source.page_number && (
            <span className="text-[10px] text-gray-500 bg-white/5 px-1.5 py-0.5 rounded font-mono">
              p. {source.page_number}
            </span>
          )}
        </div>

        <div className="flex items-center space-x-3 shrink-0">
          <div className="flex items-center space-x-1.5">
            <div className="w-12 bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div
                className="bg-indigo-500 h-full rounded-full"
                style={{ width: `${Math.min(100, Math.max(10, relevancePct))}%` }}
              />
            </div>
            <span className="text-[10px] text-indigo-300 font-mono">{relevancePct}%</span>
          </div>

          {expanded ? (
            <ChevronUp className="w-3.5 h-3.5 text-gray-400" />
          ) : (
            <ChevronDown className="w-3.5 h-3.5 text-gray-400" />
          )}
        </div>
      </button>

      {expanded && (
        <div className="p-3 bg-black/30 border-t border-white/5 text-gray-300 font-mono text-[11px] leading-relaxed">
          <p className="whitespace-pre-wrap">{source.chunk_content}</p>
        </div>
      )}
    </div>
  );
};
