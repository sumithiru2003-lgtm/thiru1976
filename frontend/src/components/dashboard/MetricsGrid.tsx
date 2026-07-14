interface DashboardMetrics {
  total_runs: number;
  active_runs: number;
  total_exceptions: number;
  success_rate: number;
}

interface MetricsGridProps {
  metrics: DashboardMetrics;
  loading: boolean;
}

export function MetricsGrid({ metrics, loading }: MetricsGridProps) {
  return (
    <div className="grid grid-cols-4 gap-5 mb-8">
      <MetricCard
        label="Total Runs"
        value={metrics.total_runs}
        loading={loading}
      />
      <MetricCard
        label="Active Runs"
        value={metrics.active_runs}
        loading={loading}
        subtitle="Currently processing"
      />
      <MetricCard
        label="Exceptions"
        value={metrics.total_exceptions}
        loading={loading}
      />
      <MetricCard
        label="Success Rate"
        value={`${metrics.success_rate}%`}
        loading={loading}
      />
    </div>
  );
}

interface MetricCardProps {
  label: string;
  value: number | string;
  loading: boolean;
  subtitle?: string;
}

function MetricCard({ label, value, loading, subtitle }: MetricCardProps) {
  return (
    <div className="bg-white rounded-xl px-6 py-6 border border-[#e2e8f0] shadow-sm">
      <div className="text-13 font-semibold text-[#64748b] uppercase tracking-wider mb-3">
        {label}
      </div>
      {loading ? (
        <div className="h-12 bg-[#f1f5f9] rounded animate-pulse mb-2"></div>
      ) : (
        <div className="text-36 font-bold text-[#0f172a] mb-2">
          {value}
        </div>
      )}
      {subtitle && (
        <div className="text-13 font-semibold text-[#64748b]">
          {subtitle}
        </div>
      )}
    </div>
  );
}
