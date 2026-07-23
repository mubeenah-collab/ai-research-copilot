import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Header, type WorkspaceTab } from './components/layout/Header';
import { AuthModal } from './components/auth/AuthModal';
import { ChatContainer } from './components/chat/ChatContainer';
import { DocumentUpload } from './components/documents/DocumentUpload';
import { DocumentList } from './components/documents/DocumentList';
import { ReportGenerator } from './components/reports/ReportGenerator';
import { ReportViewer } from './components/reports/ReportViewer';
import type { ReportItem } from './api/reports';

const WorkspaceContent: React.FC = () => {
  const { isAuthenticated } = useAuth();
  const [activeTab, setActiveTab] = useState<WorkspaceTab>('chat');
  const [refreshDocTrigger, setRefreshDocTrigger] = useState<number>(0);
  const [currentReport, setCurrentReport] = useState<ReportItem | null>(null);

  if (!isAuthenticated) {
    return <AuthModal />;
  }

  const handleUploadSuccess = () => {
    setRefreshDocTrigger((prev) => prev + 1);
  };

  return (
    <div className="min-h-screen bg-[#090d16] text-gray-100 font-sans flex flex-col">
      <Header activeTab={activeTab} onTabChange={setActiveTab} />

      <main className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-6">
        {activeTab === 'chat' && <ChatContainer />}

        {activeTab === 'documents' && (
          <div className="max-w-5xl mx-auto">
            <DocumentUpload onUploadSuccess={handleUploadSuccess} />
            <DocumentList refreshTrigger={refreshDocTrigger} />
          </div>
        )}

        {activeTab === 'reports' && (
          <div className="max-w-5xl mx-auto">
            <ReportGenerator onReportGenerated={(rep) => setCurrentReport(rep)} />
            <ReportViewer report={currentReport} />
          </div>
        )}
      </main>
    </div>
  );
};

export default function App() {
  return (
    <AuthProvider>
      <WorkspaceContent />
    </AuthProvider>
  );
}
