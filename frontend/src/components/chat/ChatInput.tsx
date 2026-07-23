import React, { useState, useRef } from 'react';
import { Send, Image as ImageIcon, FileText, X } from 'lucide-react';
import type { DocumentItem } from '../../api/documents';

interface ChatInputProps {
  onSendMessage: (question: string, documentId?: string, imagePath?: string) => void;
  documents: DocumentItem[];
  disabled?: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSendMessage, documents, disabled }) => {
  const [question, setQuestion] = useState<string>('');
  const [selectedDocId, setSelectedDocId] = useState<string>('');
  const [imagePath, setImagePath] = useState<string>('');
  const [imageName, setImageName] = useState<string>('');

  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim() || disabled) return;

    onSendMessage(question, selectedDocId || undefined, imagePath || undefined);
    setQuestion('');
    setImagePath('');
    setImageName('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setImageName(file.name);
      // For local demo/testing, pass filename as image_path
      setImagePath(file.name);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="glass-panel p-4 rounded-2xl border border-white/10 shadow-2xl">
      {/* Context Filters Row */}
      <div className="flex items-center space-x-3 mb-3">
        {/* Document Context Selector */}
        <div className="flex items-center space-x-1.5 bg-slate-900/60 px-3 py-1.5 rounded-xl border border-white/5 text-xs text-gray-300">
          <FileText className="w-3.5 h-3.5 text-indigo-400" />
          <span>Scope:</span>
          <select
            value={selectedDocId}
            onChange={(e) => setSelectedDocId(e.target.value)}
            className="bg-transparent text-white font-medium focus:outline-none cursor-pointer"
          >
            <option value="" className="bg-slate-900 text-white">All Indexed Documents</option>
            {documents
              .filter((d) => d.status === 'completed')
              .map((doc) => (
                <option key={doc.id} value={doc.id} className="bg-slate-900 text-white">
                  {doc.original_name}
                </option>
              ))}
          </select>
        </div>

        {/* Vision Image Attachment Badge */}
        {imageName ? (
          <div className="flex items-center space-x-1.5 bg-indigo-500/20 text-indigo-300 px-3 py-1 rounded-xl border border-indigo-500/30 text-xs">
            <ImageIcon className="w-3.5 h-3.5" />
            <span className="truncate max-w-[150px]">{imageName}</span>
            <button
              type="button"
              onClick={() => { setImageName(''); setImagePath(''); }}
              className="hover:text-white ml-1"
            >
              <X className="w-3 h-3" />
            </button>
          </div>
        ) : (
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-slate-900/60 border border-white/5 text-xs text-gray-400 hover:text-white hover:border-white/10 transition-colors"
          >
            <ImageIcon className="w-3.5 h-3.5 text-purple-400" />
            <span>Attach Image</span>
          </button>
        )}

        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={handleImageSelect}
        />
      </div>

      {/* Input Textarea & Send Button */}
      <div className="relative flex items-end space-x-2">
        <textarea
          rows={2}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question or analyze context documents (Press Enter to send, Shift+Enter for new line)..."
          disabled={disabled}
          className="w-full glass-input p-3 rounded-xl text-sm resize-none focus:outline-none disabled:opacity-50"
        />

        <button
          type="submit"
          disabled={!question.trim() || disabled}
          className="p-3.5 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/30 hover:from-indigo-500 hover:to-purple-500 transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed shrink-0"
        >
          <Send className="w-5 h-5" />
        </button>
      </div>
    </form>
  );
};
