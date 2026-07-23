import React from 'react';
import { Bot, User as UserIcon, BookOpen, Image as ImageIcon } from 'lucide-react';
import type { ChatMessage as ChatMessageType } from '../../api/chat';
import { SourceCitationCard } from './SourceCitationCard';

interface ChatMessageProps {
  message: ChatMessageType;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isAssistant = message.role === 'assistant';

  return (
    <div className={`flex space-x-3 mb-6 ${isAssistant ? 'justify-start' : 'justify-end'}`}>
      {isAssistant && (
        <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 flex items-center justify-center text-white shrink-0 shadow-md shadow-indigo-500/20 mt-1">
          <Bot className="w-4 h-4" />
        </div>
      )}

      <div className={`max-w-2xl rounded-2xl p-4 shadow-xl ${
        isAssistant
          ? 'glass-card border border-white/10 text-gray-100'
          : 'bg-indigo-600 text-white rounded-br-none shadow-indigo-500/20'
      }`}>
        {/* Multimodal Image Attachment Preview */}
        {message.image_path && (
          <div className="mb-3 rounded-xl overflow-hidden border border-white/10 bg-black/40 p-2 flex items-center space-x-2">
            <ImageIcon className="w-4 h-4 text-indigo-400 shrink-0" />
            <span className="text-xs font-mono truncate text-gray-300">
              Attached Vision Image: {message.image_path.split('/').pop()}
            </span>
          </div>
        )}

        {/* Message Content */}
        <div className="text-sm leading-relaxed whitespace-pre-wrap font-sans">
          {message.content}
        </div>

        {/* Grounded Source Citations */}
        {isAssistant && message.sources && message.sources.length > 0 && (
          <div className="mt-4 pt-3 border-t border-white/10">
            <div className="flex items-center space-x-1.5 text-xs text-indigo-300 font-semibold mb-2">
              <BookOpen className="w-3.5 h-3.5" />
              <span>Grounded Source Citations ({message.sources.length})</span>
            </div>

            <div className="space-y-2">
              {message.sources.map((src, idx) => (
                <SourceCitationCard key={`${src.document_id}-${idx}`} source={src} />
              ))}
            </div>
          </div>
        )}

        <div className={`text-[10px] mt-2 text-right ${isAssistant ? 'text-gray-500' : 'text-indigo-200'}`}>
          {new Date(message.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>

      {!isAssistant && (
        <div className="w-8 h-8 rounded-xl bg-slate-800 border border-white/10 flex items-center justify-center text-gray-300 shrink-0 mt-1">
          <UserIcon className="w-4 h-4" />
        </div>
      )}
    </div>
  );
};
