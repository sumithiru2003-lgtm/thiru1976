import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { formatDateTime } from '../../lib/utils';
import { StageTimeline } from './StageTimeline';

interface StageInfo {
  stage_name: string;
  entered_at: string;
  completed_at: string | null;
  status: string;
}

interface RunSummary {
  run_id: string;
  status: string;
  received_count: number;
  valid_count: number;
  invalid_count: number | null;
  enriched_count: number | null;
  partial_enrichment_count: number | null;
  exception_count: number;
  output_ready_count: number;
  threshold_trigger_total: number | null;
  rule_trigger_total: number | null;
  created_at: string;
}

interface RunDetail {
  run_id: string;
  rerun_of_run_id: string | null;
  source_identifier: string;
  status: string;
  stages: StageInfo[];
  metrics: RunSummary;
}

export function RunDetail() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();
  const [runDetail, setRunDetail] = useState<RunDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (runId) {
      loadRunDetail();
    }
  }, [runId]);

  async function loadRunDetail() {
    try {
      setLoading(true);
      setError(null);

      const data = await apiClient.get<RunDetail>(`/runs/${runId}`);
      setRunDetail(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load run detail');
    } finally {
      setLoading(false);
    }
  }

  function getStatusBadgeClasses(status: string): string {
    const statusLower = status.toLowerCase();
    switch (statusLower) {
      case 'completed':
        return 'bg-[#d1fae5] text-[#065f46]';
      case 'running':
      case 'validating':
      case 'enriching':
      case 'evaluating':
      case 'classifying':
      case 'publishing':
        return 'bg-[#dbeafe] text-[#1e40af]';
      case 'failed':
        return 'bg-[#fee2e2] text-[#991b1b]';
      default:
        return 'bg-[#f1f5f9] text-[#475569]';
    }
  }

  function getStatusDotColor(status: string): string {
    const statusLower = status.toLowerCase();
    switch (statusLower) {
      case 'completed':
        return 'bg-[#10b981]';
      case 'running':
      case 'validating':
      case 'enriching':
      case 'evaluating':
      case 'classifying':
      case 'publishing':
        return 'bg-[#3b82f6]';
      case 'failed':
        return 'bg-[#ef4444]';
      default:
        return 'bg-[#94a3b8]';
    }
  }

  function calculateDuration(startTime: string, endTime: string | null): string {
    if (!endTime) {
      return 'In Progress';
    }
    const start = new Date(startTime).getTime();
    const end = new Date(endTime).getTime();
    const diffMs = end - start;
    const diffMinutes = Math.floor(diffMs / 60000);
    const diffSeconds = Math.floor((diffMs % 60000) / 1000);
    
    if (diffMinutes > 0) {
      return `${diffMinutes}m ${diffSeconds}s`;
    }
    return `${diffSeconds}s`;
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="inline-block w-8 h-8 border-4 border-[#2563eb] border-t-transparent rounded-full animate-spin"></div>
          <p className="mt-4 text-[#64748b] text-14">Loading run detail...</p>
        </div>
      </div>
    );
  }

  if (error || !runDetail) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center max-w-md">
          <div className="text-[#ef4444] text-48 mb-4">⚠️</div>
          <p className="text-[#0f172a] text-18 font-semibold mb-2">Failed to Load Run Detail</p>
          <p className="text-[#64748b] text-14 mb-4">{error || 'Run not found'}</p>
          <div className="flex gap-3 justify-center">
            <button
              onClick={() => navigate('/dashboard')}
              className="px-4 py-2 bg-[#f1f5f9] text-[#475569] text-14 font-semibold rounded-md hover:bg-[#e2e8f0] transition-colors"
            >
              Back to Dashboard
            </button>
            <button
              onClick={loadRunDetail}
              className="px-4 py-2 bg-[#2563eb] text-white text-14 font-semibold rounded-md hover:bg-[#1e40af] transition-colors"
            >
              Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  const startTime = runDetail.stages.find(s => s.entered_at)?.entered_at || runDetail.metrics.created_at;
  const endTime = runDetail.stages.find(s => s.stage_name === 'publishing')?.completed_at || null;
  const duration = calculateDuration(startTime, endTime || new Date().toISOString());

  return (
    <div className="p-8 max-w-[1600px] mx-auto">
      <div className="text-14 text-[#64748b] mb-6">
        <button 
          onClick={() => navigate('/dashboard')}
          className="text-[#2563eb] hover:underline"
        >
          Dashboard
        </button>
        {' > Run Detail'}
      </div>

      {/* Run Header */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm mb-6">
        <div className="flex items-center justify-between mb-5">
          <h1 className="text-24 font-bold text-[#0f172a]">{runDetail.run_id}</h1>
          <span className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-14 font-semibold ${getStatusBadgeClasses(runDetail.status)}`}>
            <span className={`w-2 h-2 rounded-full ${getStatusDotColor(runDetail.status)}`}></span>
            {runDetail.status.charAt(0).toUpperCase() + runDetail.status.slice(1)}
          </span>
        </div>
        <div className="grid grid-cols-4 gap-6">
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Source</div>
            <div className="text-16 font-semibold text-[#0f172a]">{runDetail.source_identifier}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Received</div>
            <div className="text-16 font-semibold text-[#0f172a]">{runDetail.metrics.received_count.toLocaleString()}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Valid</div>
            <div className="text-16 font-semibold text-[#0f172a]">{runDetail.metrics.valid_count.toLocaleString()}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Exceptions</div>
            <div className="text-16 font-semibold text-[#0f172a]">{runDetail.metrics.exception_count.toLocaleString()}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Start Time</div>
            <div className="text-16 font-semibold text-[#0f172a]">{formatDateTime(startTime)}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">End Time</div>
            <div className="text-16 font-semibold text-[#0f172a]">{endTime ? formatDateTime(endTime) : '—'}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Duration</div>
            <div className="text-16 font-semibold text-[#0f172a]">{duration}</div>
          </div>
          <div className="flex flex-col gap-1.5">
            <div className="text-12 font-semibold text-[#64748b] uppercase tracking-wide">Total Records</div>
            <div className="text-16 font-semibold text-[#0f172a]">{runDetail.metrics.received_count.toLocaleString()}</div>
          </div>
        </div>
      </div>

      {/* Stage Timeline */}
      <StageTimeline stages={runDetail.stages} />

      {/* Exception Summary */}
      <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm">
        <div className="px-6 py-5 border-b border-[#e2e8f0]">
          <h2 className="text-18 font-bold text-[#0f172a]">Run Summary</h2>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-2 gap-4">
            <div className="flex items-center justify-between p-3 bg-[#f8fafc] rounded-lg">
              <div className="text-14 font-semibold text-[#475569]">Output Ready</div>
              <div className="text-18 font-bold text-[#0f172a]">{runDetail.metrics.output_ready_count.toLocaleString()}</div>
            </div>
            <div className="flex items-center justify-between p-3 bg-[#f8fafc] rounded-lg">
              <div className="text-14 font-semibold text-[#475569]">Exceptions</div>
              <div className="text-18 font-bold text-[#0f172a]">{runDetail.metrics.exception_count.toLocaleString()}</div>
            </div>
            <div className="flex items-center justify-between p-3 bg-[#fef3c7] rounded-lg">
              <div className="text-14 font-semibold text-[#92400e]">Threshold Triggers</div>
              <div className="text-16 font-bold text-[#92400e]">{(runDetail.metrics.threshold_trigger_total || 0).toLocaleString()}</div>
            </div>
            <div className="flex items-center justify-between p-3 bg-[#fef3c7] rounded-lg">
              <div className="text-14 font-semibold text-[#92400e]">Rule Triggers</div>
              <div className="text-16 font-bold text-[#92400e]">{(runDetail.metrics.rule_trigger_total || 0).toLocaleString()}</div>
            </div>
          </div>
          <button
            onClick={() => navigate(`/exceptions?run_id=${runDetail.run_id}`)}
            className="w-full mt-4 px-6 py-3 bg-gradient-to-br from-[#2563eb] to-[#1e40af] text-white text-14 font-semibold rounded-lg hover:shadow-lg transition-all"
          >
            View All Exceptions
          </button>
        </div>
      </div>
    </div>
  );
}
