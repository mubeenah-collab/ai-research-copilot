import { apiClient } from './client';

export interface ReportItem {
  id: string;
  user_id: string;
  title: string;
  content: string;
  summary?: string | null;
  document_ids: string[];
  word_count: number;
  created_at: string;
}

export const reportsApi = {
  async generateReport(title: string, documentIds: string[]): Promise<ReportItem> {
    const res = await apiClient.post<ReportItem>('/reports/generate', {
      title,
      document_ids: documentIds,
    });
    return res.data;
  },

  async getReport(reportId: string): Promise<ReportItem> {
    const res = await apiClient.get<ReportItem>(`/reports/${reportId}`);
    return res.data;
  },
};
