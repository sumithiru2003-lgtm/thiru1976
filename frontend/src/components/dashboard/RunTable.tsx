import { formatDateTime } from '../../lib/utils';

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

interface RunTableProps {
  runs: RunSummary[];
  loading: boolean;
  onRunClick: (runId: string) => void;
}

export function RunTable({ runs, loading, onRunClick }: RunTableProps) {
  if (loading && runs.length === 0) {
    return (
      <div className="px-6 py-12">
        <div className="space-y-4">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="h-16 bg-[#f8fafc] rounded animate-pulse"></div>
          ))}
        </div>
      </div>
    );
  }

  if (runs.length === 0) {
    return (
      <div className="px-6 py-12 text-center">
        <div className="text-[#64748b] text-14">No runs found</div>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead className="bg-[#f8fafc]">
          <tr>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Run ID
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Status
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Source
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Received Count
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Valid Count
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Exception Count
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wider border-b border-[#e2e8f0]">
              Created At
            </th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run) => (
            <tr
              key={run.run_id}
              className="hover:bg-[#f8fafc] transition-colors"
            >
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                <button
                  onClick={() => onRunClick(run.run_id)}
                  className="text-[#2563eb] font-semibold hover:underline cursor-pointer"
                >
                  {run.run_id}
                </button>
              </td>
              <td className="px-6 py-4 text-14 border-b border-[#f1f5f9]">
                <StatusBadge status={run.status} />
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                {run.run_id.split('-')[0] || 'Unknown'}
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                {run.received_count.toLocaleString()}
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                {run.valid_count.toLocaleString()}
              </td>
              <td className="px-6 py-4 text-14 border-b border-[#f1f5f9]">
                {run.exception_count > 0 ? (
                  <span className="inline-flex items-center gap-1.5 px-2 py-1 bg-[#fef3c7] text-[#92400e] text-12 font-semibold rounded-md">
                    {run.exception_count.toLocaleString()}
                  </span>
                ) : (
                  <span className="text-[#64748b]">0</span>
                )}
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                {formatDateTime(run.created_at)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

interface StatusBadgeProps {
  status: string;
}

function StatusBadge({ status }: StatusBadgeProps) {
  const statusLower = status.toLowerCase();
  
  let bgColor = 'bg-[#f1f5f9]';
  let textColor = 'text-[#475569]';
  let dotColor = 'bg-[#64748b]';
  
  if (statusLower === 'completed') {
    bgColor = 'bg-[#d1fae5]';
    textColor = 'text-[#065f46]';
    dotColor = 'bg-[#10b981]';
  } else if (statusLower === 'running' || statusLower === 'validating' || statusLower === 'enriching' || statusLower === 'evaluating' || statusLower === 'classifying' || statusLower === 'publishing') {
    bgColor = 'bg-[#dbeafe]';
    textColor = 'text-[#1e40af]';
    dotColor = 'bg-[#3b82f6]';
  } else if (statusLower === 'failed') {
    bgColor = 'bg-[#fee2e2]';
    textColor = 'text-[#991b1b]';
    dotColor = 'bg-[#ef4444]';
  } else if (statusLower === 'review_required' || statusLower === 'review') {
    bgColor = 'bg-[#fef3c7]';
    textColor = 'text-[#92400e]';
    dotColor = 'bg-[#f59e0b]';
  }

  const displayStatus = status.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase());

  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 ${bgColor} ${textColor} text-12 font-semibold rounded-md`}>
      <span className={`w-1.5 h-1.5 ${dotColor} rounded-full`}></span>
      {displayStatus}
    </span>
  );
}
