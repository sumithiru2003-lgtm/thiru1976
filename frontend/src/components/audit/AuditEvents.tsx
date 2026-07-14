import { formatDateTime } from '../../lib/utils';

interface AuditEvent {
  event_type: string;
  stage_name: string | null;
  trace_id: string | null;
  timestamp: string;
  payload: Record<string, unknown>;
}

interface AuditEventsProps {
  events: AuditEvent[];
}

export function AuditEvents({ events }: AuditEventsProps) {
  function getEventBorderColor(eventType: string): string {
    const typeLower = eventType.toLowerCase();
    
    if (typeLower.includes('stage') || typeLower.includes('run')) {
      return 'border-[#3b82f6]';
    }
    if (typeLower.includes('validation') || typeLower.includes('agt-01')) {
      return 'border-[#8b5cf6]';
    }
    if (typeLower.includes('enrichment') || typeLower.includes('reference') || typeLower.includes('agt-02')) {
      return 'border-[#06b6d4]';
    }
    if (typeLower.includes('rule') || typeLower.includes('threshold') || typeLower.includes('agt-03')) {
      return 'border-[#f59e0b]';
    }
    if (typeLower.includes('output') || typeLower.includes('exception') || typeLower.includes('agt-04')) {
      return 'border-[#10b981]';
    }
    if (typeLower.includes('access') || typeLower.includes('user')) {
      return 'border-[#ef4444]';
    }
    if (typeLower.includes('audit') || typeLower.includes('metadata') || typeLower.includes('agt-05')) {
      return 'border-[#06b6d4]';
    }
    
    return 'border-[#e2e8f0]';
  }

  return (
    <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
      <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
        <h2 className="text-base font-bold text-[#0f172a]">Audit Event Timeline</h2>
        <span className="px-3 py-1 rounded-md text-xs font-semibold bg-[#eff6ff] text-[#1e40af]">
          Complete Processing History
        </span>
      </div>
      
      <div className="space-y-4">
        {events.length === 0 && (
          <div className="text-center py-8 text-sm text-[#64748b]">
            No audit events found
          </div>
        )}
        
        {events.map((event, idx) => (
          <div
            key={idx}
            className={`flex gap-4 p-4 bg-[#f8fafc] rounded-lg border-l-4 ${getEventBorderColor(event.event_type)}`}
          >
            <div className="min-w-[140px] text-xs font-mono text-[#64748b]">
              {formatDateTime(event.timestamp)}
            </div>
            <div className="flex-1">
              <div className="text-xs font-bold text-[#475569] uppercase tracking-wider mb-1">
                {event.event_type}
              </div>
              <div className="text-sm text-[#1e293b] leading-relaxed">
                {event.stage_name && (
                  <span className="block mb-1">Stage: {event.stage_name}</span>
                )}
                {event.trace_id && (
                  <span className="block mb-1 font-mono text-xs">Trace ID: {event.trace_id}</span>
                )}
                {Object.keys(event.payload).length > 0 && (
                  <div className="mt-2 text-xs text-[#64748b]">
                    {Object.entries(event.payload).map(([key, value]) => (
                      <div key={key}>
                        {key}: {String(value)}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
