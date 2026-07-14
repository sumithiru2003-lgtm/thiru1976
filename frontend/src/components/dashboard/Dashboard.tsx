import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { MetricsGrid } from './MetricsGrid';
import { RunTable } from './RunTable';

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

interface RunListResponse {
  items: RunSummary[];
  total: number;
  page: number;
  page_size: number;
}

interface DashboardMetrics {
  total_runs: number;
  active_runs: number;
  total_exceptions: number;
  success_rate: number;
}

export function Dashboard() {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [metrics, setMetrics] = useState<DashboardMetrics>({
    total_runs: 0,
    active_runs: 0,
    total_exceptions: 0,
    success_rate: 0,
  });
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const page = parseInt(searchParams.get('page') || '1', 10);
  const pageSize = parseInt(searchParams.get('page_size') || '20', 10);
  const statusFilter = searchParams.get('status') || undefined;

  useEffect(() => {
    loadDashboardData();
  }, [page, pageSize, statusFilter]);

  async function loadDashboardData() {
    try {
      setLoading(true);
      setError(null);

      // Fetch run list with pagination
      const params = new URLSearchParams();
      params.set('page', page.toString());
      params.set('page_size', pageSize.toString());
      if (statusFilter) {
        params.set('status', statusFilter);
      }

      const runListResponse = await apiClient.get<RunListResponse>(
        `/runs?${params.toString()}`
      );

      setRuns(runListResponse.items);
      setTotal(runListResponse.total);

      // Calculate metrics from run list
      calculateMetrics(runListResponse.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  }

  function calculateMetrics(runList: RunSummary[]) {
    // Calculate total runs (use total from pagination, or count from items)
    const totalRuns = total > 0 ? total : runList.length;

    // Count active runs (running, validating, enriching, evaluating, classifying, publishing)
    const activeStatuses = ['running', 'validating', 'enriching', 'evaluating', 'classifying', 'publishing'];
    const activeRuns = runList.filter((run) =>
      activeStatuses.includes(run.status.toLowerCase())
    ).length;

    // Sum exceptions from all runs
    const totalExceptions = runList.reduce((sum, run) => sum + run.exception_count, 0);

    // Calculate success rate (completed / total)
    const completedRuns = runList.filter((run) => run.status.toLowerCase() === 'completed').length;
    const successRate = totalRuns > 0 ? (completedRuns / totalRuns) * 100 : 0;

    setMetrics({
      total_runs: totalRuns,
      active_runs: activeRuns,
      total_exceptions: totalExceptions,
      success_rate: Math.round(successRate * 10) / 10, // Round to 1 decimal
    });
  }

  function handlePageChange(newPage: number) {
    setSearchParams({
      page: newPage.toString(),
      page_size: pageSize.toString(),
      ...(statusFilter ? { status: statusFilter } : {}),
    });
  }

  function handlePageSizeChange(newPageSize: number) {
    setSearchParams({
      page: '1',
      page_size: newPageSize.toString(),
      ...(statusFilter ? { status: statusFilter } : {}),
    });
  }

  function handleStatusFilter(status: string | null) {
    setSearchParams({
      page: '1',
      page_size: pageSize.toString(),
      ...(status ? { status } : {}),
    });
  }

  function handleRunClick(runId: string) {
    navigate(`/runs/${runId}`);
  }

  function handleRefresh() {
    loadDashboardData();
  }

  if (loading && runs.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="inline-block w-8 h-8 border-4 border-[#2563eb] border-t-transparent rounded-full animate-spin"></div>
          <p className="mt-4 text-[#64748b] text-14">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error && runs.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center max-w-md">
          <div className="text-[#ef4444] text-48 mb-4">⚠️</div>
          <p className="text-[#0f172a] text-18 font-semibold mb-2">Failed to Load Dashboard</p>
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
      <div className="mb-8">
        <h1 className="text-28 font-bold text-[#0f172a] mb-2">Run Summary Dashboard</h1>
        <p className="text-15 text-[#64748b]">Monitor batch processing runs and operational metrics</p>
      </div>

      <MetricsGrid metrics={metrics} loading={loading} />

      <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm">
        <div className="px-6 py-5 border-b border-[#e2e8f0] flex items-center justify-between">
          <h2 className="text-18 font-bold text-[#0f172a]">Recent Runs</h2>
          <div className="flex gap-3">
            <button
              onClick={() => handleStatusFilter(null)}
              className={`px-4 py-2 text-14 font-semibold rounded-md border transition-colors ${
                !statusFilter
                  ? 'bg-[#f8fafc] border-[#e2e8f0] text-[#475569]'
                  : 'bg-white border-[#e2e8f0] text-[#64748b] hover:bg-[#f1f5f9]'
              }`}
            >
              All
            </button>
            <button
              onClick={() => handleStatusFilter('running')}
              className={`px-4 py-2 text-14 font-semibold rounded-md border transition-colors ${
                statusFilter === 'running'
                  ? 'bg-[#f8fafc] border-[#e2e8f0] text-[#475569]'
                  : 'bg-white border-[#e2e8f0] text-[#64748b] hover:bg-[#f1f5f9]'
              }`}
            >
              Running
            </button>
            <button
              onClick={() => handleStatusFilter('completed')}
              className={`px-4 py-2 text-14 font-semibold rounded-md border transition-colors ${
                statusFilter === 'completed'
                  ? 'bg-[#f8fafc] border-[#e2e8f0] text-[#475569]'
                  : 'bg-white border-[#e2e8f0] text-[#64748b] hover:bg-[#f1f5f9]'
              }`}
            >
              Completed
            </button>
            <button
              onClick={handleRefresh}
              disabled={loading}
              className="px-4 py-2 bg-gradient-to-br from-[#2563eb] to-[#1e40af] text-white text-14 font-semibold rounded-md hover:shadow-lg transition-all disabled:opacity-50"
            >
              Refresh
            </button>
          </div>
        </div>

        <RunTable
          runs={runs}
          loading={loading}
          onRunClick={handleRunClick}
        />

        {/* Pagination Controls */}
        <div className="px-6 py-4 border-t border-[#e2e8f0] flex items-center justify-between">
          <div className="text-14 text-[#64748b]">
            Showing {(page - 1) * pageSize + 1} to {Math.min(page * pageSize, total)} of {total} runs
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
