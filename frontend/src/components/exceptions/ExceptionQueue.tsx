import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { ExceptionFilters } from './ExceptionFilters';
import { ExceptionTable } from './ExceptionTable';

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

interface ExceptionListResponse {
  items: ExceptionQueueItem[];
  total: number;
  page: number;
  page_size: number;
}

interface ExceptionMetrics {
  total_exceptions: number;
  review_required: number;
  blocked: number;
  auto_complete: number;
}

export function ExceptionQueue() {
  const [searchParams, setSearchParams] = useSearchParams();
  
  const [exceptions, setExceptions] = useState<ExceptionQueueItem[]>([]);
  const [metrics, setMetrics] = useState<ExceptionMetrics>({
    total_exceptions: 0,
    review_required: 0,
    blocked: 0,
    auto_complete: 0,
  });
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const page = parseInt(searchParams.get('page') || '1', 10);
  const pageSize = parseInt(searchParams.get('page_size') || '20', 10);
  const runIdFilter = searchParams.get('run_id') || undefined;
  const dispositionFilter = searchParams.get('disposition') || undefined;
  const categoryFilter = searchParams.get('category') || undefined;

  useEffect(() => {
    loadExceptionQueue();
  }, [page, pageSize, runIdFilter, dispositionFilter, categoryFilter]);

  async function loadExceptionQueue() {
    try {
      setLoading(true);
      setError(null);

      const params = new URLSearchParams();
      params.set('page', page.toString());
      params.set('page_size', pageSize.toString());
      if (runIdFilter) params.set('run_id', runIdFilter);
      if (dispositionFilter) params.set('disposition', dispositionFilter);
      if (categoryFilter) params.set('category', categoryFilter);

      const response = await apiClient.get<ExceptionListResponse>(
        `/exceptions?${params.toString()}`
      );

      setExceptions(response.items);
      setTotal(response.total);
      
      // Calculate metrics from current page (in real app, backend should provide these)
      calculateMetrics(response.items, response.total);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load exception queue');
    } finally {
      setLoading(false);
    }
  }

  function calculateMetrics(items: ExceptionQueueItem[], totalCount: number) {
    // For metrics, we use the total count as baseline
    // In production, backend should provide these aggregates
    const reviewRequired = items.filter(item => 
      item.disposition.toLowerCase() === 'review_required'
    ).length;
    const blocked = items.filter(item => 
      item.disposition.toLowerCase() === 'blocked'
    ).length;
    const autoComplete = items.filter(item => 
      item.disposition.toLowerCase() === 'auto_complete'
    ).length;

    setMetrics({
      total_exceptions: totalCount,
      review_required: reviewRequired,
      blocked: blocked,
      auto_complete: autoComplete,
    });
  }

  function handleFilterChange(filters: {
    run_id?: string;
    disposition?: string;
    category?: string;
  }) {
    const newParams: Record<string, string> = {
      page: '1',
      page_size: pageSize.toString(),
    };

    if (filters.run_id) newParams.run_id = filters.run_id;
    if (filters.disposition) newParams.disposition = filters.disposition;
    if (filters.category) newParams.category = filters.category;

    setSearchParams(newParams);
  }

  function handleClearFilters() {
    setSearchParams({
      page: '1',
      page_size: pageSize.toString(),
    });
  }

  function handlePageChange(newPage: number) {
    const newParams: Record<string, string> = {
      page: newPage.toString(),
      page_size: pageSize.toString(),
    };
    if (runIdFilter) newParams.run_id = runIdFilter;
    if (dispositionFilter) newParams.disposition = dispositionFilter;
    if (categoryFilter) newParams.category = categoryFilter;
    
    setSearchParams(newParams);
  }

  function handleRefresh() {
    loadExceptionQueue();
  }

  if (loading && exceptions.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="inline-block w-8 h-8 border-4 border-[#2563eb] border-t-transparent rounded-full animate-spin"></div>
          <p className="mt-4 text-[#64748b] text-14">Loading exceptions...</p>
        </div>
      </div>
    );
  }

  if (error && exceptions.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center max-w-md">
          <div className="text-[#ef4444] text-48 mb-4">⚠️</div>
          <p className="text-[#0f172a] text-18 font-semibold mb-2">Failed to Load Exceptions</p>
          <p className="text-[#64748b] text-14 mb-4">{error}</p>
          <button
            onClick={handleRefresh}
            className="px-4 py-2 bg-[#2563eb] text-white text-14 font-semibold rounded-md hover:bg-[#1e40af] transition-colors"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-[1600px] mx-auto">
      <div className="text-14 text-[#64748b] mb-6">
        <button 
          onClick={() => window.history.back()}
          className="text-[#2563eb] hover:underline"
        >
          Dashboard
        </button>
        {' > Exception Queue'}
      </div>

      <div className="mb-8">
        <h1 className="text-28 font-bold text-[#0f172a] mb-2">Exception Review Queue</h1>
        <p className="text-15 text-[#64748b]">Review and route records requiring human intervention</p>
      </div>

      <ExceptionFilters
        currentFilters={{
          run_id: runIdFilter,
          disposition: dispositionFilter,
          category: categoryFilter,
        }}
        onFilterChange={handleFilterChange}
        onClearFilters={handleClearFilters}
      />

      {/* Metrics Grid */}
      <div className="grid grid-cols-4 gap-5 mb-6">
        <div className="bg-white rounded-xl p-5 border border-[#e2e8f0] shadow-sm">
          <div className="text-13 font-semibold text-[#64748b] uppercase tracking-wide mb-2.5">
            Total Exceptions
          </div>
          <div className="text-32 font-bold text-[#0f172a]">
            {metrics.total_exceptions.toLocaleString()}
          </div>
        </div>
        <div className="bg-white rounded-xl p-5 border border-[#e2e8f0] shadow-sm">
          <div className="text-13 font-semibold text-[#64748b] uppercase tracking-wide mb-2.5">
            Review Required
          </div>
          <div className="text-32 font-bold text-[#0f172a]">
            {metrics.review_required.toLocaleString()}
          </div>
        </div>
        <div className="bg-white rounded-xl p-5 border border-[#e2e8f0] shadow-sm">
          <div className="text-13 font-semibold text-[#64748b] uppercase tracking-wide mb-2.5">
            Blocked
          </div>
          <div className="text-32 font-bold text-[#0f172a]">
            {metrics.blocked.toLocaleString()}
          </div>
        </div>
        <div className="bg-white rounded-xl p-5 border border-[#e2e8f0] shadow-sm">
          <div className="text-13 font-semibold text-[#64748b] uppercase tracking-wide mb-2.5">
            Auto-Complete
          </div>
          <div className="text-32 font-bold text-[#0f172a]">
            {metrics.auto_complete.toLocaleString()}
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm">
        <div className="px-6 py-5 border-b border-[#e2e8f0] flex items-center justify-between">
          <h2 className="text-18 font-bold text-[#0f172a]">Exception Records</h2>
          <button
            onClick={handleRefresh}
            disabled={loading}
            className="px-4 py-2 bg-gradient-to-br from-[#2563eb] to-[#1e40af] text-white text-14 font-semibold rounded-md hover:shadow-lg transition-all disabled:opacity-50"
          >
            Refresh
          </button>
        </div>

        <ExceptionTable exceptions={exceptions} loading={loading} />

        {/* Pagination */}
        <div className="px-6 py-4 border-t border-[#e2e8f0] flex items-center justify-between">
          <div className="text-14 text-[#64748b]">
            Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, total)} of {total} exceptions
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => handlePageChange(page - 1)}
              disabled={page === 1}
              className="px-3 py-2 text-14 font-semibold text-[#475569] border border-[#e2e8f0] rounded-md hover:bg-[#f1f5f9] disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Previous
            </button>
            <div className="flex items-center gap-1">
              {Array.from({ length: Math.min(5, Math.ceil(total / pageSize)) }, (_, i) => {
                const pageNum = i + 1;
                return (
                  <button
                    key={pageNum}
                    onClick={() => handlePageChange(pageNum)}
                    className={`px-3 py-2 text-14 font-semibold rounded-md transition-colors ${
                      page === pageNum
                        ? 'bg-[#2563eb] text-white'
                        : 'text-[#475569] hover:bg-[#f1f5f9]'
                    }`}
                  >
                    {pageNum}
                  </button>
                );
              })}
            </div>
            <button
              onClick={() => handlePageChange(page + 1)}
              disabled={page * pageSize >= total}
              className="px-3 py-2 text-14 font-semibold text-[#475569] border border-[#e2e8f0] rounded-md hover:bg-[#f1f5f9] disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
