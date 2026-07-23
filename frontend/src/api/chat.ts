import { apiClient } from './client';

export interface SourceCitation {
  document_id: string;
  document_name: string;
  chunk_content: string;
  relevance_score: number;
  chunk_index: number;
  page_number?: number | null;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  image_path?: string | null;
  sources: SourceCitation[];
  created_at: string;
}

export interface ChatResponse {
  conversation_id: string;
  user_message: ChatMessage;
  assistant_message: ChatMessage;
}

export interface UploadImageResponse {
  image_path: string;
  filename: string;
}

export const chatApi = {
  async uploadImage(file: File): Promise<UploadImageResponse> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await apiClient.post<UploadImageResponse>('/chat/upload-image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },

  async sendMessage(
    question: string,
    conversationId?: string,
    documentId?: string,
    imagePath?: string
  ): Promise<ChatResponse> {
    const res = await apiClient.post<ChatResponse>('/chat', {
      question,
      conversation_id: conversationId || null,
      document_id: documentId || null,
      image_path: imagePath || null,
    });
    return res.data;
  },
};
