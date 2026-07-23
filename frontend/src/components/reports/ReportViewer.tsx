import React, { useState } from 'react';
import { Copy, Check, Download, BookOpen } from 'lucide-react';
import type { ReportItem } from '../../api/reports';

interface ReportViewerProps {
  report: ReportItem | null;
}

export const ReportViewer: React.FC<ReportViewerProps> = ({ report }) => {
  const [copied, setCopied] = useState<boolean>(false);

  if (!report) {
    return (
      <div className="glass-panel p-12 rounded-2xl border border-white/10 text-center shadow-xl">
        <BookOpen className="w-12 h-12 text-gray-600 mx-auto mb-3" />
        <h4 className="text-base font-bold text-gray-300">No Report Selected</h4>
        <p className="text-xs text-gray-500 mt-1">
          Use the form above to generate a new research report using CrewAI agents.
        </p>
      </div>
    );
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(`# ${report.title}\n\n${report.content}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([`# ${report.title}\n\n${report.content}`], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${report.title.toLowerCase().replace(/\s+/g, '_')}_report.md`;
    a.click();
  };

  return (
    <div className="glass-panel p-8 rounded-2xl border border-white/10 shadow-2xl">
      {/* Header Controls */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 pb-4 mb-6">
        <div>
          <span className="text-[10px] uppercase font-mono tracking-wider text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
            Synthesized Research Report
          </span>
          <h2 className="text-2xl font-bold text-white mt-1">{report.title}</h2>
          <div className="flex items-center space-x-4 text-xs text-gray-400 mt-1">
            <span>Word Count: {report.word_count} words</span>
            <span>•</span>
            <span>Generated: {new Date(report.created_at).toLocaleString()}</span>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={handleCopy}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-xl bg-slate-900/60 border border-white/10 text-xs text-gray-300 hover:text-white hover:bg-white/5 transition-colors"
          >
            {copied ? <Check className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
            <span>{copied ? 'Copied!' : 'Copy Markdown'}</span>
          </button>

          <button
            onClick={handleDownload}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-500 transition-colors shadow-lg shadow-indigo-500/20"
          >
            <Download className="w-4 h-4" />
            <span>Download .MD</span>
          </button>
        </div>
      </div>

      {/* Report Content Body */}
      <div className="prose prose-invert max-w-none text-sm leading-relaxed font-sans whitespace-pre-wrap text-gray-200">
        {report.content}
      </div>
    </div>
  );
};
