import React, { useState, useEffect } from 'react';
import { Sparkles, FileText, CheckSquare, Square, Loader2, AlertCircle } from 'lucide-react';
import { documentsApi, type DocumentItem } from '../../api/documents';
import { reportsApi, type ReportItem } from '../../api/reports';

interface ReportGeneratorProps {
  onReportGenerated: (report: ReportItem) => void;
}

export const ReportGenerator: React.FC<ReportGeneratorProps> = ({ onReportGenerated }) => {
  const [title, setTitle] = useState<string>('');
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<string[]>([]);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    documentsApi.list(0, 100).then((res) => {
      const readyDocs = res.documents.filter((d) => d.status === 'completed');
      setDocuments(readyDocs);
      if (readyDocs.length > 0) {
        setSelectedDocIds(readyDocs.map((d) => d.id));
      }
    }).catch(() => {});
  }, []);

  const toggleDocument = (id: string) => {
    if (selectedDocIds.includes(id)) {
      setSelectedDocIds(selectedDocIds.filter((d) => d !== id));
    } else {
      setSelectedDocIds([...selectedDocIds, id]);
    }
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || selectedDocIds.length === 0) return;

    setError(null);
    setIsGenerating(true);

    try {
      const report = await reportsApi.generateReport(title, selectedDocIds);
      onReportGenerated(report);
    } catch (err: any) {
      const msg = err.response?.data?.detail || err.message || 'Failed to synthesize report.';
      setError(msg);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="glass-panel p-6 rounded-2xl border border-white/10 shadow-xl mb-8">
      <div className="flex items-center space-x-2 mb-2">
        <div className="w-8 h-8 rounded-xl bg-purple-600/20 border border-purple-500/30 flex items-center justify-center text-purple-400">
          <Sparkles className="w-4 h-4" />
        </div>
        <h3 className="text-lg font-bold text-white">Synthesize Multi-Agent Research Report</h3>
      </div>
      <p className="text-xs text-gray-400 mb-6">
        Select source documents to execute CrewAI Research, Vision & Synthesis Agents for structured document aggregation.
      </p>

      <form onSubmit={handleGenerate} className="space-y-6">
        <div>
          <label className="block text-xs font-medium text-gray-300 mb-1.5">Report Title / Goal</label>
          <input
            type="text"
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Comprehensive Analysis of Deep Learning Architectures"
            className="w-full glass-input p-3 rounded-xl text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-gray-300 mb-2">
            Select Context Documents ({selectedDocIds.length} of {documents.length} selected)
          </label>

          {documents.length === 0 ? (
            <p className="text-xs text-amber-400 bg-amber-500/10 p-3 rounded-xl border border-amber-500/20">
              No completed documents available. Please upload files in Document Vault first.
            </p>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-h-48 overflow-y-auto pr-2">
              {documents.map((doc) => {
                const isSelected = selectedDocIds.includes(doc.id);
                return (
                  <div
                    key={doc.id}
                    onClick={() => toggleDocument(doc.id)}
                    className={`flex items-center space-x-3 p-3 rounded-xl border cursor-pointer transition-all duration-200 ${
                      isSelected
                        ? 'bg-indigo-600/20 border-indigo-500/40 text-white'
                        : 'bg-slate-900/40 border-white/5 text-gray-400 hover:border-white/10'
                    }`}
                  >
                    {isSelected ? (
                      <CheckSquare className="w-4 h-4 text-indigo-400 shrink-0" />
                    ) : (
                      <Square className="w-4 h-4 text-gray-500 shrink-0" />
                    )}
                    <FileText className="w-4 h-4 text-indigo-300 shrink-0" />
                    <span className="text-xs font-medium truncate">{doc.original_name}</span>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 flex items-center space-x-2 text-rose-400 text-xs">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <button
          type="submit"
          disabled={isGenerating || !title.trim() || selectedDocIds.length === 0}
          className="w-full flex items-center justify-center space-x-2 py-3.5 rounded-xl font-semibold text-sm bg-gradient-to-r from-purple-600 via-indigo-600 to-pink-600 text-white shadow-xl shadow-purple-500/25 hover:from-purple-500 hover:to-pink-500 transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          {isGenerating ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>CrewAI Multi-Agent Team Synthesizing Report...</span>
            </>
          ) : (
            <>
              <Sparkles className="w-4 h-4" />
              <span>Generate Research Report</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
};
