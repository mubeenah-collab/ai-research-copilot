import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  FileText, 
  Layers, 
  Cpu, 
  Database, 
  Search, 
  Sparkles, 
  CheckCircle2, 
  BookOpen,
  Zap,
  Activity,
  ShieldCheck
} from 'lucide-react';

interface PipelineNode {
  id: string;
  label: string;
  icon: React.ElementType;
  description: string;
}

const pipelineNodes: PipelineNode[] = [
  { id: 'upload', label: 'PDF Upload', icon: FileText, description: 'Multimodal document ingestion' },
  { id: 'chunking', label: 'Chunking', icon: Layers, description: 'Semantic window tokenization' },
  { id: 'embeddings', label: 'Embeddings', icon: Cpu, description: 'High-dimensional vectorization' },
  { id: 'chromadb', label: 'ChromaDB', icon: Database, description: 'HNSW vector store index' },
  { id: 'retriever', label: 'Retriever', icon: Search, description: 'Hybrid BM25 + Dense RAG' },
  { id: 'gemini', label: 'Gemini AI', icon: Sparkles, description: 'Multimodal synthesis engine' },
  { id: 'response', label: 'Grounded Response', icon: CheckCircle2, description: 'Zero-hallucination outputs' },
  { id: 'citations', label: 'Citations', icon: BookOpen, description: 'Page & line metadata tracing' },
];

const metricsData = [
  { label: 'Indexed Papers', value: '1,200+', detail: 'Peer-reviewed PDFs', icon: BookOpen, accent: 'from-purple-500 to-indigo-500' },
  { label: 'Retrieval Accuracy', value: '98.4%', detail: 'Relevance precision', icon: ShieldCheck, accent: 'from-fuchsia-500 to-purple-500' },
  { label: 'Search Latency', value: '320ms', detail: 'Sub-second RAG response', icon: Zap, accent: 'from-indigo-500 to-cyan-500' },
  { label: 'Embeddings Generated', value: '10M+', detail: 'Vector index size', icon: Activity, accent: 'from-purple-500 to-pink-500' },
];

const techStack = [
  'React 18', 'TypeScript', 'Vite', 'FastAPI', 'LangChain', 'ChromaDB', 'CrewAI', 'Google Gemini'
];

export const BrandingPanel: React.FC = () => {
  const [activeNodeIndex, setActiveNodeIndex] = useState<number>(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setActiveNodeIndex((prev) => (prev + 1) % pipelineNodes.length);
    }, 2400);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="hidden lg:flex flex-col justify-between w-full max-w-[620px] xl:max-w-[680px] p-8 xl:p-12 relative z-10">
      {/* Upper Brand Intro */}
      <div className="space-y-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full glass-panel border border-[#A855F7]/30 text-xs font-semibold text-[#C084FC] shadow-lg shadow-purple-900/20"
        >
          <Sparkles className="w-3.5 h-3.5 text-[#C084FC] animate-pulse" />
          <span>Enterprise Multimodal RAG Engine</span>
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="text-4xl xl:text-5xl font-black tracking-tight text-white font-heading leading-tight"
        >
          Autonomous AI <br />
          <span className="bg-gradient-to-r from-[#C084FC] via-[#A855F7] to-[#E879F9] bg-clip-text text-transparent">
            Research & Synthesis
          </span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="text-slate-400 text-sm xl:text-base max-w-lg leading-relaxed font-normal"
        >
          Accelerate scientific discovery with grounded RAG pipelines, dynamic vector memory, 
          and multi-agent reasoning powered by Gemini 1.5 Pro & ChromaDB.
        </motion.p>
      </div>

      {/* Middle Animated RAG Workflow Node Graph */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.7, delay: 0.3 }}
        className="my-8 p-6 rounded-3xl glass-card-luxury relative border border-white/10 overflow-hidden"
      >
        <div className="flex items-center justify-between mb-4 border-b border-white/5 pb-3">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-2.5 rounded-full bg-[#A855F7] animate-ping" />
            <span className="text-xs font-bold text-slate-200 tracking-wider uppercase">
              Live Autonomous Pipeline Execution
            </span>
          </div>
          <span className="text-[11px] font-mono text-purple-300/80 bg-purple-950/60 px-2 py-0.5 rounded-md border border-purple-500/20">
            Node {activeNodeIndex + 1} / {pipelineNodes.length}
          </span>
        </div>

        {/* Node Pipeline Flow Grid */}
        <div className="grid grid-cols-4 gap-3 relative">
          {pipelineNodes.map((node, index) => {
            const NodeIcon = node.icon;
            const isActive = index === activeNodeIndex;
            const isPassed = index < activeNodeIndex;

            return (
              <motion.div
                key={node.id}
                animate={{
                  scale: isActive ? 1.05 : 1,
                  borderColor: isActive
                    ? 'rgba(192, 132, 252, 0.8)'
                    : isPassed
                    ? 'rgba(168, 85, 247, 0.4)'
                    : 'rgba(255, 255, 255, 0.08)',
                }}
                transition={{ duration: 0.3 }}
                className={`p-3 rounded-2xl border transition-all duration-300 flex flex-col justify-between ${
                  isActive
                    ? 'bg-gradient-to-br from-[#8B5CF6]/25 to-purple-950/40 shadow-lg shadow-purple-500/20'
                    : isPassed
                    ? 'bg-slate-900/60'
                    : 'bg-slate-950/40 opacity-60'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div
                    className={`w-7 h-7 rounded-xl flex items-center justify-center transition-colors ${
                      isActive
                        ? 'bg-[#A855F7] text-white shadow-md'
                        : isPassed
                        ? 'bg-purple-900/50 text-purple-300'
                        : 'bg-slate-800 text-slate-400'
                    }`}
                  >
                    <NodeIcon className="w-3.5 h-3.5" />
                  </div>
                  {isActive && (
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  )}
                </div>
                <div>
                  <h4 className={`text-xs font-bold ${isActive ? 'text-white' : 'text-slate-300'}`}>
                    {node.label}
                  </h4>
                  <p className="text-[10px] text-slate-400 truncate mt-0.5">
                    {node.description}
                  </p>
                </div>
              </motion.div>
            );
          })}
        </div>
      </motion.div>

      {/* Floating Metrics Cards */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
        className="grid grid-cols-2 xl:grid-cols-4 gap-3 mb-6"
      >
        {metricsData.map((m) => {
          const IconComp = m.icon;
          return (
            <div
              key={m.label}
              className="p-3.5 rounded-2xl glass-panel border border-white/5 hover:border-purple-500/30 transition-all duration-300"
            >
              <div className="flex items-center space-x-2 mb-1">
                <IconComp className="w-3.5 h-3.5 text-[#C084FC]" />
                <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider truncate">
                  {m.label}
                </span>
              </div>
              <div className="text-xl font-extrabold text-white tracking-tight font-heading">
                {m.value}
              </div>
              <div className="text-[10px] text-slate-400 truncate mt-0.5">
                {m.detail}
              </div>
            </div>
          );
        })}
      </motion.div>

      {/* Footer Tech Stack Badges */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.6, delay: 0.5 }}
        className="pt-4 border-t border-white/10 flex flex-wrap items-center gap-2"
      >
        <span className="text-[11px] font-semibold text-slate-400 mr-2">Built with:</span>
        {techStack.map((tech) => (
          <span
            key={tech}
            className="px-2.5 py-1 rounded-lg bg-slate-900/80 border border-white/10 text-[11px] font-medium text-slate-300 hover:text-white hover:border-[#8B5CF6]/50 transition-colors"
          >
            {tech}
          </span>
        ))}
      </motion.div>
    </div>
  );
};
