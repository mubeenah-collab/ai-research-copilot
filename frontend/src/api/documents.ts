import { apiClient } from './client';

export interface DocumentItem {
  id: string;
  user_id: string;
  filename: string;
  original_name: string;
  document_type: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  size_bytes: number;
  size_mb: number;
  chunk_count: number;
  error_message?: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  documents: DocumentItem[];
  total: number;
  skip: number;
  limit: number;
}

export const documentsApi = {
  async upload(file: File): Promise<DocumentItem> {
    const formData = new FormData();
    formData.append('file', file);

    const res = await apiClient.post<DocumentItem>('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },

  async list(skip = 0, limit = 50): Promise<DocumentListResponse> {
    const res = await apiClient.get<DocumentListResponse>('/documents', {
      params: { skip, limit },
    });
    return res.data;
  },

  async delete(documentId: string): Promise<void> {
    await apiClient.delete(`/documents/${documentId}`);
  },
};
