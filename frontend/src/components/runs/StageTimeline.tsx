import { formatDateTime } from '../../lib/utils';

interface StageInfo {
  stage_name: string;
  entered_at: string;
  completed_at: string | null;
  status: string;
}

interface StageTimelineProps {
  stages: StageInfo[];
}

export function StageTimeline({ stages }: StageTimelineProps) {
  function getStageDisplayName(stageName: string): string {
    const stageNames: Record<string, string> = {
      'received': 'Received',
      'validating': 'AGT-01: Intake Validation',
      'enriching': 'AGT-02: Reference Enrichment',
      'evaluating': 'AGT-03: Rules & Thresholds',
      'classifying': 'AGT-04: Output & Exception',
      'publishing': 'AGT-05: Audit & Metadata',
      'completed': 'Completed',
      'failed': 'Failed',
    };
    return stageNames[stageName.toLowerCase()] || stageName;
  }

  function getStatusDisplay(status: string): string {
    const statusLower = status.toLowerCase();
    switch (statusLower) {
      case 'completed':
        return '✓ Completed';
      case 'in_progress':
      case 'running':
        return '⟳ In Progress';
      case 'failed':
        return '✗ Failed';
      case 'pending':
        return '○ Pending';
      default:
        return status;
    }
  }

  function getStatusColor(status: string): string {
    const statusLower = status.toLowerCase();
    switch (statusLower) {
      case 'completed':
        return 'text-[#10b981]';
      case 'in_progress':
      case 'running':
        return 'text-[#3b82f6]';
      case 'failed':
        return 'text-[#ef4444]';
      default:
        return 'text-[#94a3b8]';
    }
  }

  function calculateDuration(enteredAt: string, completedAt: string | null): string {
    if (!completedAt) {
      return '—';
    }
    const start = new Date(enteredAt).getTime();
    const end = new Date(completedAt).getTime();
    const diffMs = end - start;
    const diffMinutes = Math.floor(diffMs / 60000);
    const diffSeconds = Math.floor((diffMs % 60000) / 1000);
    
    if (diffMinutes > 0) {
      return `${diffMinutes}m ${diffSeconds}s`;
    }
    return `${diffSeconds}s`;
  }

  return (
    <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm mb-6">
      <h2 className="text-18 font-bold text-[#0f172a] mb-6">Stage Progression</h2>
      
      <div className="relative pl-10">
        {/* Vertical timeline line */}
        <div className="absolute left-[15px] top-5 bottom-5 w-0.5 bg-[#e2e8f0]"></div>

        {stages.map((stage, index) => (
          <div key={index} className="relative mb-8 last:mb-0">
            {/* Timeline dot */}
            <div className="absolute -left-[28px] top-1 w-3 h-3 rounded-full bg-[#10b981] border-[3px] border-white shadow-[0_0_0_2px_#10b981]"></div>

            {/* Stage content */}
            <div className="bg-[#f8fafc] p-4 rounded-lg">
              <div className="flex items-center justify-between mb-3">
                <div className="text-15 font-bold text-[#0f172a]">
                  {getStageDisplayName(stage.stage_name)}
                </div>
                <div className={`text-13 font-semibold ${getStatusColor(stage.status)}`}>
                  {getStatusDisplay(stage.status)}
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4 text-13">
                <div className="flex flex-col gap-1">
                  <div className="text-[#64748b] font-medium">Entered At</div>
                  <div className="text-[#0f172a] font-semibold">
                    {formatDateTime(stage.entered_at)}
                  </div>
                </div>
                <div className="flex flex-col gap-1">
                  <div className="text-[#64748b] font-medium">Completed At</div>
                  <div className="text-[#0f172a] font-semibold">
                    {stage.completed_at ? formatDateTime(stage.completed_at) : '—'}
                  </div>
                </div>
                <div className="flex flex-col gap-1">
                  <div className="text-[#64748b] font-medium">Duration</div>
                  <div className="text-[#0f172a] font-semibold">
                    {calculateDuration(stage.entered_at, stage.completed_at)}
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
