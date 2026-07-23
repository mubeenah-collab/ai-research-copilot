import React, { useState, useEffect, useRef } from 'react';
import { Bot, Sparkles, Loader2, Trash2 } from 'lucide-react';
import { chatApi, type ChatMessage as ChatMessageType } from '../../api/chat';
import { documentsApi, type DocumentItem } from '../../api/documents';
import { ChatMessage } from './ChatMessage';
import { ChatInput } from './ChatInput';

export const ChatContainer: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isSending, setIsSending] = useState<boolean>(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load available documents for scoping
  useEffect(() => {
    documentsApi.list(0, 100).then((res) => setDocuments(res.documents)).catch(() => {});
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isSending]);

  const handleSendMessage = async (question: string, documentId?: string, imageFile?: File | null) => {
    setIsSending(true);

    let uploadedImagePath: string | undefined = undefined;

    try {
      if (imageFile) {
        const uploadRes = await chatApi.uploadImage(imageFile);
        uploadedImagePath = uploadRes.image_path;
      }

      // Optimistic User Message
      const tempUserMsg: ChatMessageType = {
        id: `temp-${Date.now()}`,
        role: 'user',
        content: question,
        image_path: imageFile ? imageFile.name : undefined,
        sources: [],
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, tempUserMsg]);

      const res = await chatApi.sendMessage(question, conversationId, documentId, uploadedImagePath);

      if (!conversationId) {
        setConversationId(res.conversation_id);
      }

      // Replace optimistic message and append assistant message
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUserMsg.id),
        res.user_message,
        res.assistant_message,
      ]);
    } catch (err: any) {
      console.error('Failed to send chat message', err);
      const errorAssistantMsg: ChatMessageType = {
        id: `err-${Date.now()}`,
        role: 'assistant',
        content: `Error: ${err.response?.data?.detail || err.message || 'Failed to process request.'}`,
        sources: [],
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorAssistantMsg]);
    } finally {
      setIsSending(false);
    }
  };

  const handleClearChat = () => {
    setMessages([]);
    setConversationId(undefined);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-140px)] max-w-5xl mx-auto">
      {/* Top Controls Bar */}
      <div className="flex items-center justify-between py-2 px-4 mb-2">
        <div className="flex items-center space-x-2 text-xs text-gray-400">
          <Sparkles className="w-4 h-4 text-indigo-400" />
          <span>Multimodal Hybrid Orchestrator Active</span>
          {conversationId && (
            <span className="font-mono bg-white/5 px-2 py-0.5 rounded text-[10px]">
              ID: {conversationId.slice(0, 8)}...
            </span>
          )}
        </div>

        {messages.length > 0 && (
          <button
            onClick={handleClearChat}
            className="flex items-center space-x-1 text-xs text-gray-400 hover:text-rose-400 px-2 py-1 rounded hover:bg-white/5 transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Session</span>
          </button>
        )}
      </div>

      {/* Chat Messages Area */}
      <div className="flex-1 overflow-y-auto pr-2 mb-4 space-y-4">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-8">
            <div className="w-16 h-16 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 mb-4 shadow-xl">
              <Bot className="w-8 h-8 animate-bounce" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">How can I assist your research today?</h3>
            <p className="text-xs text-gray-400 max-w-md mb-6">
              Ask questions grounded across your uploaded documents or upload visual diagrams for VLM multimodal analysis.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-xl text-left">
              <div
                onClick={() => handleSendMessage('Summarize key findings from the context documents.')}
                className="glass-card p-3 rounded-xl cursor-pointer text-xs text-gray-300 hover:text-white"
              >
                💡 "Summarize key findings from the context documents."
              </div>
              <div
                onClick={() => handleSendMessage('What evidence or data supports the conclusion?')}
                className="glass-card p-3 rounded-xl cursor-pointer text-xs text-gray-300 hover:text-white"
              >
                🔍 "What evidence or data supports the conclusion?"
              </div>
            </div>
          </div>
        ) : (
          messages.map((msg) => <ChatMessage key={msg.id} message={msg} />)
        )}

        {isSending && (
          <div className="flex items-center space-x-3 text-indigo-400 text-xs py-2 pl-4">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Copilot is retrieving vector chunks & synthesizing response...</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <ChatInput
        onSendMessage={handleSendMessage}
        documents={documents}
        disabled={isSending}
      />
    </div>
  );
};
