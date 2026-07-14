import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { formatDateTime } from '../../lib/utils';
import { AuditEvents } from './AuditEvents';

interface AuditEvent {
  event_type: string;
  stage_name: string | null;
  trace_id: string | null;
  timestamp: string;
  payload: Record<string, unknown>;
}

interface MetadataPublication {
  trace_id: string;
  source_identifier: string;
  reference_key: string | null;
  output_file_name: string | null;
  change_type: string;
  rerun_flag: boolean;
  effective_from: string | null;
  effective_to: string | null;
}

interface AccessEvent {
  user_id: number | null;
  event_type: string;
  timestamp: string;
  payload: Record<string, unknown>;
}

interface AuditRunDetail {
  run_id: string;
  audit_events: AuditEvent[];
  metadata_publications: MetadataPublication[];
  access_events: AccessEvent[];
}

export function AuditLineage() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();

  const [audit, setAudit] = useState<AuditRunDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (runId) {
      loadAuditData();
    }
  }, [runId]);

  async function loadAuditData() {
    try {
      setLoading(true);
      setError(null);

      const response = await apiClient.get<AuditRunDetail>(
        `/audit/${runId}`
      );

      setAudit(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load audit data');
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-[#64748b]">Loading audit trail...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-64 gap-4">
        <div className="text-[#991b1b]">{error}</div>
        <button
          onClick={loadAuditData}
          className="px-4 py-2 bg-[#2563eb] text-white rounded-lg font-semibold text-sm hover:bg-[#1e40af]"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!audit) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-[#64748b]">Audit data not found</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-[#64748b]">
        <button
          onClick={() => navigate('/dashboard')}
          className="text-[#2563eb] hover:underline"
        >
          Dashboard
        </button>
        <span className="text-[#cbd5e1]">›</span>
        <button
          onClick={() => navigate(`/runs/${runId}`)}
          className="text-[#2563eb] hover:underline"
        >
          Run Detail
        </button>
        <span className="text-[#cbd5e1]">›</span>
        <span>Audit & Lineage Trace</span>
      </div>

      {/* Page Header */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <h1 className="text-2xl font-bold text-[#0f172a] mb-4">Audit Trail & Lineage Trace</h1>
        <div className="flex gap-6 text-sm text-[#64748b]">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-[#475569]">Run ID:</span>
            <button
              onClick={() => navigate(`/runs/${audit.run_id}`)}
              className="font-mono text-[#2563eb] hover:underline"
            >
              {audit.run_id}
            </button>
          </div>
        </div>
      </div>

      {/* Data Lineage Flow */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
          <h2 className="text-base font-bold text-[#0f172a]">Data Lineage Flow</h2>
          <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
            AGT-05 Published
          </span>
        </div>
        
        {/* Lineage Flow Diagram */}
        <div className="flex items-center gap-4 p-5 bg-[#f8fafc] rounded-lg mb-4">
          {/* Source Node */}
          <div className="flex-1 flex flex-col items-center gap-2">
            <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#8b5cf6] to-[#7c3aed] flex items-center justify-center text-white text-xl font-bold">
              📥
            </div>
            <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
              Source Input
            </div>
            <div className="text-xs font-mono text-[#1e293b]">137-byte</div>
          </div>

          {/* Arrow */}
          <div className="text-2xl text-[#cbd5e1]">→</div>

          {/* Reference Node */}
          <div className="flex-1 flex flex-col items-center gap-2">
            <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#06b6d4] to-[#0891b2] flex items-center justify-center text-white text-xl font-bold">
              🔍
            </div>
            <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
              Reference Data
            </div>
            <div className="text-xs font-mono text-[#1e293b]">111-byte</div>
          </div>

          {/* Arrow */}
          <div className="text-2xl text-[#cbd5e1]">→</div>

          {/* Output Node */}
          <div className="flex-1 flex flex-col items-center gap-2">
            <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#10b981] to-[#059669] flex items-center justify-center text-white text-xl font-bold">
              📤
            </div>
            <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
              Output File
            </div>
            <div className="text-xs font-mono text-[#1e293b]">187-byte</div>
          </div>
        </div>

        {/* Summary Data */}
        {audit.metadata_publications.length > 0 && (
          <div className="space-y-3">
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Source File</span>
              <span className="text-sm font-mono text-[#1e293b]">
                {audit.metadata_publications[0].source_identifier}
              </span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Reference Lookup Key</span>
              <span className="text-sm font-mono text-[#1e293b]">
                {audit.metadata_publications[0].reference_key || 'N/A'}
              </span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
              <span className="text-sm font-semibold text-[#475569]">Output File</span>
              <span className="text-sm font-mono text-[#1e293b]">
                {audit.metadata_publications[0].output_file_name || 'Pending'}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Audit Event Timeline */}
      <AuditEvents events={audit.audit_events} />

      {/* Metadata Publications */}
      {audit.metadata_publications.length > 0 && (
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Metadata Publications</h2>
            <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
              SCD Type 2
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full border-collapse">
              <thead>
                <tr className="bg-[#f8fafc]">
                  <th className="py-3 px-4 text-left text-xs font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
                    Trace ID
                  </th>
                  <th className="py-3 px-4 text-left text-xs font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
                    Change Type
                  </th>
                  <th className="py-3 px-4 text-left text-xs font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
                    Rerun
                  </th>
                  <th className="py-3 px-4 text-left text-xs font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
                    Effective From
                  </th>
                  <th className="py-3 px-4 text-left text-xs font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
                    Effective To
                  </th>
                </tr>
              </thead>
              <tbody>
                {audit.metadata_publications.map((pub, idx) => (
                  <tr key={idx} className="hover:bg-[#f8fafc]">
                    <td className="py-3 px-4 text-xs font-mono text-[#1e293b] border-b border-[#f1f5f9]">
                      <button
                        onClick={() => navigate(`/records/${pub.trace_id}`)}
                        className="text-[#2563eb] hover:underline"
                      >
                        {pub.trace_id}
                      </button>
                    </td>
                    <td className="py-3 px-4 text-xs text-[#1e293b] border-b border-[#f1f5f9]">
                      {pub.change_type}
                    </td>
                    <td className="py-3 px-4 text-xs text-[#1e293b] border-b border-[#f1f5f9]">
                      {pub.rerun_flag ? 'Yes' : 'No'}
                    </td>
                    <td className="py-3 px-4 text-xs font-mono text-[#64748b] border-b border-[#f1f5f9]">
                      {pub.effective_from ? formatDateTime(pub.effective_from) : 'N/A'}
                    </td>
                    <td className="py-3 px-4 text-xs font-mono text-[#64748b] border-b border-[#f1f5f9]">
                      {pub.effective_to ? formatDateTime(pub.effective_to) : 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Access Events */}
      {audit.access_events.length > 0 && (
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Access Events</h2>
            <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#fef2f2] text-[#991b1b]">
              {audit.access_events.length} Events
            </span>
          </div>
          <div className="space-y-3">
            {audit.access_events.map((event, idx) => (
              <div key={idx} className="p-4 bg-[#f8fafc] rounded-lg border-l-4 border-[#ef4444]">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <span className="text-xs font-bold text-[#475569] uppercase tracking-wider">
                      {event.event_type}
                    </span>
                    <span className="text-xs font-mono text-[#64748b]">
                      {formatDateTime(event.timestamp)}
                    </span>
                  </div>
                  {event.user_id && (
                    <span className="text-xs text-[#64748b]">
                      User ID: {event.user_id}
                    </span>
                  )}
                </div>
                {Object.keys(event.payload).length > 0 && (
                  <div className="text-xs text-[#475569] mt-2">
                    {Object.entries(event.payload).map(([key, value]) => (
                      <div key={key}>
                        {key}: {String(value)}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          onClick={() => navigate(`/runs/${runId}`)}
          className="px-6 py-3 bg-white text-[#475569] border border-[#e2e8f0] rounded-lg font-semibold text-sm hover:bg-[#f8fafc]"
        >
          ← Back to Run Detail
        </button>
        <button
          onClick={() => navigate('/dashboard')}
          className="px-6 py-3 bg-white text-[#475569] border border-[#e2e8f0] rounded-lg font-semibold text-sm hover:bg-[#f8fafc]"
        >
          Dashboard
        </button>
      </div>
    </div>
  );
}
