import { useEffect, useState } from 'react';
import { apiClient } from '../../services/api';
import { formatDateTime } from '../../lib/utils';

interface RunSummary {
  run_id: string;
  status: string;
  source_identifier: string | null;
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
  completed_at: string | null;
}

interface RunListResponse {
  items: RunSummary[];
  total: number;
  page: number;
  page_size: number;
}

interface DataQualityMetrics {
  total_records_processed: number;
  structural_validation_failures: number;
  structural_validation_rate: number;
  reference_lookup_issues: number;
  reference_lookup_success_rate: number;
  mapping_validation_issues: number;
  mapping_validation_success_rate: number;
  rule_trigger_count: number;
  threshold_trigger_count: number;
  overall_quality_score: number;
}

interface IssueCategory {
  category: string;
  count: number;
  percentage: number;
  description: string;
}

export function StewardshipSummary() {
  const [metrics, setMetrics] = useState<DataQualityMetrics>({
    total_records_processed: 0,
    structural_validation_failures: 0,
    structural_validation_rate: 100,
    reference_lookup_issues: 0,
    reference_lookup_success_rate: 100,
    mapping_validation_issues: 0,
    mapping_validation_success_rate: 100,
    rule_trigger_count: 0,
    threshold_trigger_count: 0,
    overall_quality_score: 100,
  });
  const [issueCategories, setIssueCategories] = useState<IssueCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>('');

  useEffect(() => {
    loadStewardshipData();
  }, []);

  async function loadStewardshipData() {
    try {
      setLoading(true);
      setError(null);

      // Fetch all completed runs for stewardship metrics (no pagination limit)
      const params = new URLSearchParams();
      params.set('page', '1');
      params.set('page_size', '1000'); // Large page size to get comprehensive metrics
      params.set('status', 'completed');

      const runListResponse = await apiClient.get<RunListResponse>(
        `/runs?${params.toString()}`
      );

      calculateStewardshipMetrics(runListResponse.items);
      setLastUpdated(new Date().toISOString());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load stewardship data');
    } finally {
      setLoading(false);
    }
  }

  function calculateStewardshipMetrics(runs: RunSummary[]) {
    // Aggregate counts across all runs
    let totalRecords = 0;
    let structuralFailures = 0;
    let referenceIssues = 0;
    let mappingIssues = 0;
    let ruleTriggers = 0;
    let thresholdTriggers = 0;

    runs.forEach((run) => {
      totalRecords += run.received_count;
      
      // Structural validation failures: invalid_count
      structuralFailures += run.invalid_count || 0;
      
      // Reference lookup issues: records that didn't get enriched
      // (partial_enrichment_count represents records with reference issues)
      referenceIssues += run.partial_enrichment_count || 0;
      
      // Mapping validation issues: exception_count includes mapping failures
      mappingIssues += run.exception_count;
      
      // Rule and threshold triggers
      ruleTriggers += run.rule_trigger_total || 0;
      thresholdTriggers += run.threshold_trigger_total || 0;
    });

    // Calculate rates
    const structuralValidationRate =
      totalRecords > 0 ? ((totalRecords - structuralFailures) / totalRecords) * 100 : 100;
    
    const referenceLookupSuccessRate =
      totalRecords > 0 ? ((totalRecords - referenceIssues) / totalRecords) * 100 : 100;
    
    const mappingValidationSuccessRate =
      totalRecords > 0 ? ((totalRecords - mappingIssues) / totalRecords) * 100 : 100;

    // Overall quality score: weighted average of success rates
    const overallQualityScore =
      (structuralValidationRate * 0.3 +
        referenceLookupSuccessRate * 0.3 +
        mappingValidationSuccessRate * 0.4);

    setMetrics({
      total_records_processed: totalRecords,
      structural_validation_failures: structuralFailures,
      structural_validation_rate: Math.round(structuralValidationRate * 10) / 10,
      reference_lookup_issues: referenceIssues,
      reference_lookup_success_rate: Math.round(referenceLookupSuccessRate * 10) / 10,
      mapping_validation_issues: mappingIssues,
      mapping_validation_success_rate: Math.round(mappingValidationSuccessRate * 10) / 10,
      rule_trigger_count: ruleTriggers,
      threshold_trigger_count: thresholdTriggers,
      overall_quality_score: Math.round(overallQualityScore * 10) / 10,
    });

    // Build issue categories breakdown
    const categories: IssueCategory[] = [
      {
        category: 'Structural Validation',
        count: structuralFailures,
        percentage: totalRecords > 0 ? (structuralFailures / totalRecords) * 100 : 0,
        description: 'Records failing 137-byte structure validation',
      },
      {
        category: 'Reference Lookup',
        count: referenceIssues,
        percentage: totalRecords > 0 ? (referenceIssues / totalRecords) * 100 : 0,
        description: 'Missing, invalid, stale, or ambiguous reference data',
      },
      {
        category: 'Mapping Validation',
        count: mappingIssues,
        percentage: totalRecords > 0 ? (mappingIssues / totalRecords) * 100 : 0,
        description: 'Mapping validation and enrichment issues',
      },
      {
        category: 'Rule Triggers',
        count: ruleTriggers,
        percentage: totalRecords > 0 ? (ruleTriggers / totalRecords) * 100 : 0,
        description: 'Records triggering EX, MAP, TS, DEF, or DOM-WH rules',
      },
      {
        category: 'Threshold Triggers',
        count: thresholdTriggers,
        percentage: totalRecords > 0 ? (thresholdTriggers / totalRecords) * 100 : 0,
        description: 'Records triggering TH-01 or TH-02 thresholds',
      },
    ];

    setIssueCategories(categories);
  }

  function handleRefresh() {
    loadStewardshipData();
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <div className="inline-block w-8 h-8 border-4 border-[#2563eb] border-t-transparent rounded-full animate-spin"></div>
          <p className="mt-4 text-[#64748b] text-14">Loading stewardship data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center max-w-md">
          <div className="text-[#ef4444] text-48 mb-4">⚠️</div>
          <p className="text-[#0f172a] text-18 font-semibold mb-2">Failed to Load Stewardship Data</p>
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
        <h1 className="text-28 font-bold text-[#0f172a] mb-2">Data Stewardship Summary</h1>
        <p className="text-15 text-[#64748b]">
          Monitor data quality metrics and enrichment patterns across all processing runs
        </p>
      </div>

      {/* Overall Quality Score Card */}
      <div className="bg-gradient-to-br from-[#2563eb] to-[#1e40af] rounded-xl p-8 mb-6 shadow-lg">
        <div className="flex items-center justify-between text-white">
          <div>
            <div className="text-13 font-semibold uppercase tracking-wider opacity-90 mb-2">
              Overall Quality Score
            </div>
            <div className="text-48 font-bold">{metrics.overall_quality_score}%</div>
            <div className="text-14 opacity-90 mt-2">
              Based on {metrics.total_records_processed.toLocaleString()} processed records
            </div>
          </div>
          <div className="text-right">
            <button
              onClick={handleRefresh}
              className="px-4 py-2 bg-white/20 hover:bg-white/30 text-white text-14 font-semibold rounded-md transition-colors"
            >
              Refresh
            </button>
            {lastUpdated && (
              <div className="text-12 opacity-80 mt-3">
                Last updated: {formatDateTime(lastUpdated)}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Quality Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {/* Structural Validation */}
        <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm p-6">
          <div className="flex items-start justify-between mb-4">
            <div className="text-13 font-semibold uppercase tracking-wider text-[#64748b]">
              Structural Validation
            </div>
            <div className={`text-24 ${
              metrics.structural_validation_rate >= 95 ? 'text-[#10b981]' :
              metrics.structural_validation_rate >= 85 ? 'text-[#f59e0b]' :
              'text-[#ef4444]'
            }`}>
              ✓
            </div>
          </div>
          <div className="text-36 font-bold text-[#0f172a] mb-2">
            {metrics.structural_validation_rate}%
          </div>
          <div className="text-14 text-[#64748b]">
            {metrics.structural_validation_failures.toLocaleString()} failures out of{' '}
            {metrics.total_records_processed.toLocaleString()} records
          </div>
        </div>

        {/* Reference Lookup */}
        <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm p-6">
          <div className="flex items-start justify-between mb-4">
            <div className="text-13 font-semibold uppercase tracking-wider text-[#64748b]">
              Reference Lookup
            </div>
            <div className={`text-24 ${
              metrics.reference_lookup_success_rate >= 95 ? 'text-[#10b981]' :
              metrics.reference_lookup_success_rate >= 85 ? 'text-[#f59e0b]' :
              'text-[#ef4444]'
            }`}>
              🔍
            </div>
          </div>
          <div className="text-36 font-bold text-[#0f172a] mb-2">
            {metrics.reference_lookup_success_rate}%
          </div>
          <div className="text-14 text-[#64748b]">
            {metrics.reference_lookup_issues.toLocaleString()} issues (missing, invalid, stale, ambiguous)
          </div>
        </div>

        {/* Mapping Validation */}
        <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm p-6">
          <div className="flex items-start justify-between mb-4">
            <div className="text-13 font-semibold uppercase tracking-wider text-[#64748b]">
              Mapping Validation
            </div>
            <div className={`text-24 ${
              metrics.mapping_validation_success_rate >= 95 ? 'text-[#10b981]' :
              metrics.mapping_validation_success_rate >= 85 ? 'text-[#f59e0b]' :
              'text-[#ef4444]'
            }`}>
              🔗
            </div>
          </div>
          <div className="text-36 font-bold text-[#0f172a] mb-2">
            {metrics.mapping_validation_success_rate}%
          </div>
          <div className="text-14 text-[#64748b]">
            {metrics.mapping_validation_issues.toLocaleString()} validation issues
          </div>
        </div>
      </div>

      {/* Issue Categories Breakdown */}
      <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm">
        <div className="px-6 py-5 border-b border-[#e2e8f0]">
          <h2 className="text-18 font-bold text-[#0f172a]">Issue Category Breakdown</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-[#f8fafc] border-b border-[#e2e8f0]">
              <tr>
                <th className="px-6 py-3 text-left text-12 font-bold uppercase tracking-wider text-[#475569]">
                  Category
                </th>
                <th className="px-6 py-3 text-left text-12 font-bold uppercase tracking-wider text-[#475569]">
                  Description
                </th>
                <th className="px-6 py-3 text-right text-12 font-bold uppercase tracking-wider text-[#475569]">
                  Count
                </th>
                <th className="px-6 py-3 text-right text-12 font-bold uppercase tracking-wider text-[#475569]">
                  Percentage
                </th>
                <th className="px-6 py-3 text-left text-12 font-bold uppercase tracking-wider text-[#475569]">
                  Impact
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#e2e8f0]">
              {issueCategories.map((category) => (
                <tr key={category.category} className="hover:bg-[#f8fafc] transition-colors">
                  <td className="px-6 py-4 text-14 font-semibold text-[#0f172a]">
                    {category.category}
                  </td>
                  <td className="px-6 py-4 text-14 text-[#64748b]">
                    {category.description}
                  </td>
                  <td className="px-6 py-4 text-14 text-right font-mono text-[#0f172a]">
                    {category.count.toLocaleString()}
                  </td>
                  <td className="px-6 py-4 text-14 text-right font-mono text-[#0f172a]">
                    {Math.round(category.percentage * 10) / 10}%
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-2 bg-[#e2e8f0] rounded-full overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            category.percentage >= 10 ? 'bg-[#ef4444]' :
                            category.percentage >= 5 ? 'bg-[#f59e0b]' :
                            'bg-[#10b981]'
                          }`}
                          style={{ width: `${Math.min(100, category.percentage * 10)}%` }}
                        />
                      </div>
                      <span className={`text-12 font-semibold ${
                        category.percentage >= 10 ? 'text-[#ef4444]' :
                        category.percentage >= 5 ? 'text-[#f59e0b]' :
                        'text-[#10b981]'
                      }`}>
                        {category.percentage >= 10 ? 'High' :
                         category.percentage >= 5 ? 'Medium' :
                         'Low'}
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Rule and Threshold Summary */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
        <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm p-6">
          <div className="text-16 font-bold text-[#0f172a] mb-4">Rule Trigger Summary</div>
          <div className="flex items-baseline gap-2 mb-2">
            <div className="text-32 font-bold text-[#0f172a]">
              {metrics.rule_trigger_count.toLocaleString()}
            </div>
            <div className="text-14 text-[#64748b]">total triggers</div>
          </div>
          <div className="text-13 text-[#64748b] leading-relaxed">
            Includes EX-01 through EX-08, MAP-01 through MAP-08, TS-01 through TS-03, DEF-01 through DEF-02, and DOM-WH-01 rule evaluations
          </div>
        </div>

        <div className="bg-white rounded-xl border border-[#e2e8f0] shadow-sm p-6">
          <div className="text-16 font-bold text-[#0f172a] mb-4">Threshold Trigger Summary</div>
          <div className="flex items-baseline gap-2 mb-2">
            <div className="text-32 font-bold text-[#0f172a]">
              {metrics.threshold_trigger_count.toLocaleString()}
            </div>
            <div className="text-14 text-[#64748b]">total triggers</div>
          </div>
          <div className="text-13 text-[#64748b] leading-relaxed">
            {'TH-01 (>25% exclusion) and TH-02 (>10% UNKNOWN) threshold evaluations'}
          </div>
        </div>
      </div>
    </div>
  );
}
