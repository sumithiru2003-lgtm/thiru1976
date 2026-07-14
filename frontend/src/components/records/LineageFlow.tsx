interface LineageFlowProps {
  sourceIdentifier: string;
  referenceKey: string;
  outputFileName: string;
  changeType: string;
}

export function LineageFlow({ sourceIdentifier, referenceKey, outputFileName, changeType }: LineageFlowProps) {
  function getChangeTypeBadgeClass(type: string): string {
    const typeLower = type.toLowerCase();
    if (typeLower === 'new') {
      return 'bg-[#d1fae5] text-[#065f46]';
    }
    if (typeLower === 'updated') {
      return 'bg-[#dbeafe] text-[#1e40af]';
    }
    if (typeLower === 'rerun' || typeLower === 'rerun_no_material_change') {
      return 'bg-[#fef3c7] text-[#92400e]';
    }
    return 'bg-[#f1f5f9] text-[#64748b]';
  }

  return (
    <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm">
      <div className="flex items-center justify-between mb-5 pb-4 border-b border-[#e2e8f0]">
        <h2 className="text-base font-bold text-[#0f172a]">Data Lineage Flow</h2>
        <span className={`px-3 py-1 rounded-md text-xs font-semibold ${getChangeTypeBadgeClass(changeType)}`}>
          {changeType}
        </span>
      </div>

      {/* Lineage Flow Diagram */}
      <div className="flex items-center gap-4 p-5 bg-[#f8fafc] rounded-lg mb-4">
        {/* Source Node */}
        <div className="flex-1 flex flex-col items-center gap-2">
          <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#8b5cf6] to-[#7c3aed] flex items-center justify-center text-white text-xl font-bold">
            📥
          </div>
          <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
            Source Input
          </div>
          <div className="text-xs font-mono text-[#1e293b]">137-byte</div>
        </div>

        {/* Arrow */}
        <div className="text-2xl text-[#cbd5e1]">→</div>

        {/* Reference Node */}
        <div className="flex-1 flex flex-col items-center gap-2">
          <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#06b6d4] to-[#0891b2] flex items-center justify-center text-white text-xl font-bold">
            🔍
          </div>
          <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
            Reference Data
          </div>
          <div className="text-xs font-mono text-[#1e293b]">111-byte</div>
        </div>

        {/* Arrow */}
        <div className="text-2xl text-[#cbd5e1]">→</div>

        {/* Output Node */}
        <div className="flex-1 flex flex-col items-center gap-2">
          <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#10b981] to-[#059669] flex items-center justify-center text-white text-xl font-bold">
            📤
          </div>
          <div className="text-xs font-bold text-[#475569] uppercase tracking-wider">
            Output File
          </div>
          <div className="text-xs font-mono text-[#1e293b]">187-byte</div>
        </div>
      </div>

      {/* Lineage Details */}
      <div className="space-y-3">
        <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
          <span className="text-sm font-semibold text-[#475569]">Source File</span>
          <span className="text-sm font-mono text-[#1e293b]">{sourceIdentifier}</span>
        </div>
        <div className="flex justify-between py-3 border-b border-[#f1f5f9]">
          <span className="text-sm font-semibold text-[#475569]">Reference Lookup Key</span>
          <span className="text-sm font-mono text-[#1e293b]">{referenceKey}</span>
        </div>
        <div className="flex justify-between py-3 border-b border-[#f1f5f9] last:border-0">
          <span className="text-sm font-semibold text-[#475569]">Output File</span>
          <span className="text-sm font-mono text-[#1e293b]">{outputFileName}</span>
        </div>
      </div>
    </div>
  );
}
