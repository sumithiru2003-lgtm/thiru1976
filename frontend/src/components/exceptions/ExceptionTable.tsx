import { useNavigate } from 'react-router-dom';

interface ExceptionQueueItem {
  trace_id: string;
  run_id: string;
  category: string;
  disposition: string;
  reason_code: string;
  reason_message: string;
  threshold_code: string | null;
  rule_code: string | null;
}

interface ExceptionTableProps {
  exceptions: ExceptionQueueItem[];
  loading: boolean;
}

export function ExceptionTable({ exceptions, loading }: ExceptionTableProps) {
  const navigate = useNavigate();

  function getDispositionBadgeClasses(disposition: string): string {
    const dispositionLower = disposition.toLowerCase();
    switch (dispositionLower) {
      case 'review_required':
        return 'bg-[#fef3c7] text-[#92400e]';
      case 'blocked':
        return 'bg-[#fee2e2] text-[#991b1b]';
      case 'auto_complete':
        return 'bg-[#d1fae5] text-[#065f46]';
      default:
        return 'bg-[#f1f5f9] text-[#475569]';
    }
  }

  function getCategoryBadgeClasses(category: string): string {
    const categoryLower = category.toLowerCase();
    switch (categoryLower) {
      case 'structural':
        return 'bg-[#fee2e2] text-[#991b1b]';
      case 'reference':
        return 'bg-[#fef3c7] text-[#92400e]';
      case 'mapping':
        return 'bg-[#dbeafe] text-[#1e40af]';
      case 'rule':
        return 'bg-[#fce7f3] text-[#831843]';
      case 'threshold':
        return 'bg-[#e0e7ff] text-[#3730a3]';
      default:
        return 'bg-[#f1f5f9] text-[#475569]';
    }
  }

  function formatDisposition(disposition: string): string {
    return disposition
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  }

  function formatCategory(category: string): string {
    return category.charAt(0).toUpperCase() + category.slice(1);
  }

  function handleTraceClick(traceId: string) {
    navigate(`/records/${traceId}`);
  }

  if (loading && exceptions.length === 0) {
    return (
      <div className="p-12 text-center">
        <div className="inline-block w-8 h-8 border-4 border-[#2563eb] border-t-transparent rounded-full animate-spin"></div>
        <p className="mt-4 text-[#64748b] text-14">Loading exceptions...</p>
      </div>
    );
  }

  if (exceptions.length === 0) {
    return (
      <div className="p-12 text-center">
        <div className="text-[#94a3b8] text-48 mb-4">✓</div>
        <p className="text-[#0f172a] text-16 font-semibold mb-2">No Exceptions Found</p>
        <p className="text-[#64748b] text-14">
          There are no exceptions matching the current filters.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead className="bg-[#f8fafc]">
          <tr>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wide border-b border-[#e2e8f0]">
              Trace ID
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wide border-b border-[#e2e8f0]">
              Disposition
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wide border-b border-[#e2e8f0]">
              Category
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wide border-b border-[#e2e8f0]">
              Reason
            </th>
            <th className="px-6 py-3 text-left text-12 font-bold text-[#475569] uppercase tracking-wide border-b border-[#e2e8f0]">
              Run ID
            </th>
          </tr>
        </thead>
        <tbody>
          {exceptions.map((exception) => (
            <tr
              key={exception.trace_id}
              className="hover:bg-[#f8fafc] transition-colors"
            >
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                <button
                  onClick={() => handleTraceClick(exception.trace_id)}
                  className="text-[#2563eb] font-semibold hover:underline"
                >
                  {exception.trace_id}
                </button>
              </td>
              <td className="px-6 py-4 text-14 border-b border-[#f1f5f9]">
                <span
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-12 font-semibold ${getDispositionBadgeClasses(
                    exception.disposition
                  )}`}
                >
                  {formatDisposition(exception.disposition)}
                </span>
              </td>
              <td className="px-6 py-4 text-14 border-b border-[#f1f5f9]">
                <span
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-12 font-semibold ${getCategoryBadgeClasses(
                    exception.category
                  )}`}
                >
                  {formatCategory(exception.category)}
                </span>
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                <div className="flex flex-col gap-0.5">
                  <div className="font-semibold">{exception.reason_code}</div>
                  <div className="text-13 text-[#64748b] truncate max-w-md">
                    {exception.reason_message}
                  </div>
                </div>
              </td>
              <td className="px-6 py-4 text-14 text-[#334155] border-b border-[#f1f5f9]">
                <span className="font-medium">{exception.run_id}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
