import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from '@/lib/auth-context';
import { LoginPage } from '@/components/auth/LoginPage';
import { RequireAuth } from '@/components/auth/RequireAuth';
import { Layout } from '@/components/layout/Layout';
import { Dashboard } from '@/components/dashboard/Dashboard';
import { RunDetail } from '@/components/runs/RunDetail';
import { ExceptionQueue } from '@/components/exceptions/ExceptionQueue';
import { RecordTrace } from '@/components/records/RecordTrace';
import { AuditLineage } from '@/components/audit/AuditLineage';
import { StewardshipSummary } from '@/components/stewardship/StewardshipSummary';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public route */}
          <Route path="/login" element={<LoginPage />} />
          
          {/* Protected routes with Layout */}
          <Route
            path="/dashboard"
            element={
              <RequireAuth>
                <Layout>
                  <Dashboard />
                </Layout>
              </RequireAuth>
            }
          />

          <Route
            path="/runs/:runId"
            element={
              <RequireAuth>
                <Layout>
                  <RunDetail />
                </Layout>
              </RequireAuth>
            }
          />

          <Route
            path="/exceptions"
            element={
              <RequireAuth>
                <Layout>
                  <ExceptionQueue />
                </Layout>
              </RequireAuth>
            }
          />

          <Route
            path="/records/:traceId"
            element={
              <RequireAuth>
                <Layout>
                  <RecordTrace />
                </Layout>
              </RequireAuth>
            }
          />

          <Route
            path="/audit/:runId"
            element={
              <RequireAuth>
                <Layout>
                  <AuditLineage />
                </Layout>
              </RequireAuth>
            }
          />

          <Route
            path="/stewardship"
            element={
              <RequireAuth>
                <Layout>
                  <StewardshipSummary />
                </Layout>
              </RequireAuth>
            }
          />
          
          {/* Default redirect */}
          <Route path="/" element={<Navigate to="/login" replace />} />
          
          {/* Catch-all redirect */}
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
