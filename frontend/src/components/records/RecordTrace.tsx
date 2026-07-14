import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { formatDateTime } from '../../lib/utils';
import { LineageFlow } from './LineageFlow';

interface SourceRecord {
  raw_137_record: string;
  source_attributes: Record<string, unknown>;
}

interface ValidationInfo {
  is_valid: boolean;
  failures: string[];
}

interface EnrichmentInfo {
  reference_key: string | null;
  enrichment_status: string;
  mapped_attributes: Record<string, unknown>;
  derived_attributes: Record<string, unknown>;
}

interface RuleOutcomeInfo {
  rule_id: string;
  outcome: string;
  evidence: string;
}

interface ThresholdOutcomeInfo {
  threshold_id: string;
  measured_value: number;
  state: string;
}

interface DispositionInfo {
  state: string;
  exclusion_reason: string | null;
  output_generated: boolean;
}

interface LineageInfo {
  source_identifier: string;
  output_file_name: string | null;
  change_type: string;
  rerun_flag: boolean;
}

interface RecordTraceDetail {
  trace_id: string;
  run_id: string;
  source_record: SourceRecord;
  validation: ValidationInfo;
  enrichment: EnrichmentInfo;
  rules: RuleOutcomeInfo[];
  thresholds: ThresholdOutcomeInfo[];
  disposition: DispositionInfo;
  lineage: LineageInfo;
}

export function RecordTrace() {
  const { traceId } = useParams<{ traceId: string }>();
  const navigate = useNavigate();

  const [record, setRecord] = useState<RecordTraceDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (traceId) {
      loadRecordTrace();
    }
  }, [traceId]);

  async function loadRecordTrace() {
    try {
      setLoading(true);
      setError(null);

      const response = await apiClient.get<RecordTraceDetail>(
        `/records/${traceId}`
      );

      setRecord(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load record trace');
    } finally {
      setLoading(false);
    }
  }

  function getDispositionBadgeClass(state: string): string {
    const stateLower = state.toLowerCase();
    if (stateLower === 'auto_complete') {
      return 'bg-[#d1fae5] text-[#065f46] border border-[#10b981]';
    }
    if (stateLower === 'review_required') {
      return 'bg-[#fef3c7] text-[#92400e] border border-[#f59e0b]';
    }
    if (stateLower === 'blocked') {
      return 'bg-[#fee2e2] text-[#991b1b] border border-[#ef4444]';
    }
    return 'bg-[#f1f5f9] text-[#64748b] border border-[#cbd5e1]';
  }

  function getOutcomeBadgeClass(outcome: string): string {
    const outcomeLower = outcome.toLowerCase();
    if (outcomeLower === 'pass') {
      return 'bg-[#d1fae5] text-[#065f46]';
    }
    if (outcomeLower === 'fail') {
      return 'bg-[#fee2e2] text-[#991b1b]';
    }
    if (outcomeLower === 'inconclusive') {
      return 'bg-[#fef3c7] text-[#92400e]';
    }
    return 'bg-[#f1f5f9] text-[#64748b]';
  }

  function getThresholdStateBadgeClass(state: string): string {
    const stateLower = state.toLowerCase();
    if (stateLower === 'pass') {
      return 'bg-[#d1fae5] text-[#065f46]';
    }
    if (stateLower === 'fail') {
      return 'bg-[#fee2e2] text-[#991b1b]';
    }
    if (stateLower === 'review') {
      return 'bg-[#fef3c7] text-[#92400e]';
    }
    return 'bg-[#f1f5f9] text-[#64748b]';
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-[#64748b]">Loading record trace...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-64 gap-4">
        <div className="text-[#991b1b]">{error}</div>
        <button
          onClick={loadRecordTrace}
          className="px-4 py-2 bg-[#2563eb] text-white rounded-lg font-semibold text-sm hover:bg-[#1e40af]"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!record) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-[#64748b]">Record not found</div>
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
          onClick={() => navigate('/exceptions')}
          className="text-[#2563eb] hover:underline"
        >
          Exceptions
        </button>
        <span className="text-[#cbd5e1]">›</span>
        <span>Record Trace</span>
      </div>

      {/* Page Header */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <h1 className="text-2xl font-bold text-[#0f172a] mb-4">Record Processing Trace</h1>
        <div className="flex gap-6 text-sm text-[#64748b]">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-[#475569]">Trace ID:</span>
            <span className="font-mono text-[#1e293b]">{record.trace_id}</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-[#475569]">Run ID:</span>
            <button
              onClick={() => navigate(`/runs/${record.run_id}`)}
              className="font-mono text-[#2563eb] hover:underline"
            >
              {record.run_id}
            </button>
          </div>
        </div>
      </div>

      {/* Lineage Flow Diagram */}
      <LineageFlow
        sourceIdentifier={record.lineage.source_identifier}
        referenceKey={record.enrichment.reference_key || 'N/A'}
        outputFileName={record.lineage.output_file_name || 'Pending'}
        changeType={record.lineage.change_type}
      />

      {/* Content Grid */}
      <div className="grid grid-cols-2 gap-6">
        {/* Source Record */}
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Source Record</h2>
            <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
              137-byte Input
            </span>
          </div>
          <div className="space-y-3">
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Raw Record</span>
              <span className="text-sm font-mono text-[#1e293b] truncate max-w-[200px]">
                {record.source_record.raw_137_record}
              </span>
            </div>
            {Object.entries(record.source_record.source_attributes).map(([key, value]) => (
              <div key={key} className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
                <span className="text-sm font-semibold text-[#475569]">{key}</span>
                <span className="text-sm font-mono text-[#1e293b]">{String(value)}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Validation */}
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Validation</h2>
            <span className={`px-3 py-1 rounded-md text-xs font-semibold ${
              record.validation.is_valid
                ? 'bg-[#d1fae5] text-[#065f46]'
                : 'bg-[#fee2e2] text-[#991b1b]'
            }`}>
              {record.validation.is_valid ? 'Valid' : 'Invalid'}
            </span>
          </div>
          <div className="space-y-3">
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Is Valid</span>
              <span className="text-sm text-[#1e293b]">
                {record.validation.is_valid ? 'Yes' : 'No'}
              </span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
              <span className="text-sm font-semibold text-[#475569]">Failures</span>
              <span className="text-sm text-[#1e293b]">
                {record.validation.failures.length > 0
                  ? record.validation.failures.join(', ')
                  : 'None'}
              </span>
            </div>
          </div>
        </div>

        {/* Enrichment */}
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Enrichment</h2>
            <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
              {record.enrichment.enrichment_status}
            </span>
          </div>
          <div className="space-y-3">
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Reference Key</span>
              <span className="text-sm font-mono text-[#1e293b]">
                {record.enrichment.reference_key || 'N/A'}
              </span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Status</span>
              <span className="text-sm text-[#1e293b]">{record.enrichment.enrichment_status}</span>
            </div>
            <div className="py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569] block mb-2">Mapped Attributes</span>
              <div className="text-xs font-mono text-[#64748b] space-y-1">
                {Object.entries(record.enrichment.mapped_attributes).map(([key, value]) => (
                  <div key={key}>
                    {key}: {String(value)}
                  </div>
                ))}
              </div>
            </div>
            <div className="py-3 last:border-0">
              <span className="text-sm font-semibold text-[#475569] block mb-2">Derived Attributes</span>
              <div className="text-xs font-mono text-[#64748b] space-y-1">
                {Object.entries(record.enrichment.derived_attributes).map(([key, value]) => (
                  <div key={key}>
                    {key}: {String(value)}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Disposition */}
        <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
          <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
            <h2 className="text-base font-bold text-[#0f172a]">Disposition</h2>
            <span className={`px-3 py-1 rounded-md text-xs font-semibold ${getDispositionBadgeClass(record.disposition.state)}`}>
              {record.disposition.state}
            </span>
          </div>
          <div className="space-y-3">
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">State</span>
              <span className="text-sm text-[#1e293b]">{record.disposition.state}</span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
              <span className="text-sm font-semibold text-[#475569]">Exclusion Reason</span>
              <span className="text-sm text-[#1e293b]">
                {record.disposition.exclusion_reason || 'N/A'}
              </span>
            </div>
            <div className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
              <span className="text-sm font-semibold text-[#475569]">Output Generated</span>
              <span className="text-sm text-[#1e293b]">
                {record.disposition.output_generated ? 'Yes' : 'No'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Rules - Full Width */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
          <h2 className="text-base font-bold text-[#0f172a]">Rule Evaluations</h2>
          <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
            {record.rules.length} Rules Evaluated
          </span>
        </div>
        <div className="space-y-3">
          {record.rules.map((rule) => (
            <div key={rule.rule_id} className="p-4 bg-[#f8fafc] rounded-lg border-l-4 border-[#cbd5e1]">
              <div className="flex items-start justify-between mb-2">
                <div>
                  <span className="text-sm font-bold text-[#0f172a]">{rule.rule_id}</span>
                  <span className={`ml-3 px-2 py-1 rounded text-xs font-semibold ${getOutcomeBadgeClass(rule.outcome)}`}>
                    {rule.outcome}
                  </span>
                </div>
              </div>
              <div className="text-sm text-[#475569]">{rule.evidence}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Thresholds - Full Width */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
          <h2 className="text-base font-bold text-[#0f172a]">Threshold Evaluations</h2>
          <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
            {record.thresholds.length} Thresholds Evaluated
          </span>
        </div>
        <div className="space-y-3">
          {record.thresholds.map((threshold) => (
            <div key={threshold.threshold_id} className="flex items-center justify-between py-3 border-b border-[#f1f5f9] last:border-0">
              <div className="flex items-center gap-3">
                <span className="text-sm font-bold text-[#0f172a]">{threshold.threshold_id}</span>
                <span className={`px-2 py-1 rounded text-xs font-semibold ${getThresholdStateBadgeClass(threshold.state)}`}>
                  {threshold.state}
                </span>
              </div>
              <span className="text-sm font-mono text-[#1e293b]">
                Measured: {(threshold.measured_value * 100).toFixed(1)}%
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Lineage Metadata - Full Width */}
      <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
        <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
          <h2 className="text-base font-bold text-[#0f172a]">Lineage Metadata</h2>
          <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
            SCD Type 2
          </span>
        </div>
        <div className="space-y-3">
          <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
            <span className="text-sm font-semibold text-[#475569]">Source Identifier</span>
            <span className="text-sm font-mono text-[#1e293b]">{record.lineage.source_identifier}</span>
          </div>
          <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
            <span className="text-sm font-semibold text-[#475569]">Output File Name</span>
            <span className="text-sm font-mono text-[#1e293b]">
              {record.lineage.output_file_name || 'Pending'}
            </span>
          </div>
          <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
            <span className="text-sm font-semibold text-[#475569]">Change Type</span>
            <span className="text-sm text-[#1e293b]">{record.lineage.change_type}</span>
          </div>
          <div className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
            <span className="text-sm font-semibold text-[#475569]">Rerun Flag</span>
            <span className="text-sm text-[#1e293b]">
              {record.lineage.rerun_flag ? 'Yes' : 'No'}
            </span>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          onClick={() => navigate('/exceptions')}
          className="px-6 py-3 bg-white text-[#475569] border border-[#e2e8f0] rounded-lg font-semibold text-sm hover:bg-[#f8fafc]"
        >
          ← Back to Exceptions
        </button>
        <button
          onClick={() => navigate(`/audit/${record.run_id}`)}
          className="px-6 py-3 bg-white text-[#475569] border border-[#e2e8f0] rounded-lg font-semibold text-sm hover:bg-[#f8fafc]"
        >
          View Audit Trail
        </button>
      </div>
    </div>
  );
}
