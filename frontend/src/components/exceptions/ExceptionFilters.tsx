import { useState, useEffect } from 'react';

interface ExceptionFiltersProps {
  currentFilters: {
    run_id?: string;
    disposition?: string;
    category?: string;
  };
  onFilterChange: (filters: {
    run_id?: string;
    disposition?: string;
    category?: string;
  }) => void;
  onClearFilters: () => void;
}

export function ExceptionFilters({
  currentFilters,
  onFilterChange,
  onClearFilters,
}: ExceptionFiltersProps) {
  const [runId, setRunId] = useState(currentFilters.run_id || '');
  const [disposition, setDisposition] = useState(currentFilters.disposition || '');
  const [category, setCategory] = useState(currentFilters.category || '');

  useEffect(() => {
    setRunId(currentFilters.run_id || '');
    setDisposition(currentFilters.disposition || '');
    setCategory(currentFilters.category || '');
  }, [currentFilters]);

  function handleApplyFilters() {
    onFilterChange({
      run_id: runId || undefined,
      disposition: disposition || undefined,
      category: category || undefined,
    });
  }

  function handleClearFilters() {
    setRunId('');
    setDisposition('');
    setCategory('');
    onClearFilters();
  }

  return (
    <div className="bg-white rounded-xl p-6 border border-[#e2e8f0] shadow-sm mb-6">
      <div className="grid grid-cols-4 gap-4 mb-4">
        <div className="flex flex-col gap-2">
          <label className="text-13 font-semibold text-[#475569]">Run ID</label>
          <input
            type="text"
            value={runId}
            onChange={(e) => setRunId(e.target.value)}
            placeholder="Filter by Run ID"
            className="px-3 py-2.5 border border-[#e2e8f0] rounded-md text-14 font-inherit bg-white cursor-text focus:outline-none focus:border-[#2563eb] transition-colors"
          />
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-13 font-semibold text-[#475569]">Disposition</label>
          <select
            value={disposition}
            onChange={(e) => setDisposition(e.target.value)}
            className="px-3 py-2.5 border border-[#e2e8f0] rounded-md text-14 font-inherit bg-white cursor-pointer focus:outline-none focus:border-[#2563eb] transition-colors"
          >
            <option value="">All Dispositions</option>
            <option value="review_required">Review Required</option>
            <option value="blocked">Blocked</option>
            <option value="auto_complete">Auto-Complete</option>
          </select>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-13 font-semibold text-[#475569]">Category</label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="px-3 py-2.5 border border-[#e2e8f0] rounded-md text-14 font-inherit bg-white cursor-pointer focus:outline-none focus:border-[#2563eb] transition-colors"
          >
            <option value="">All Categories</option>
            <option value="structural">Structural</option>
            <option value="reference">Reference</option>
            <option value="mapping">Mapping</option>
            <option value="rule">Rule</option>
            <option value="threshold">Threshold</option>
          </select>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-13 font-semibold text-[#475569] invisible">Actions</label>
          <div className="flex gap-3">
            <button
              onClick={handleClearFilters}
              className="flex-1 px-5 py-2.5 bg-[#f8fafc] border border-[#e2e8f0] rounded-md text-14 font-semibold text-[#475569] hover:bg-[#f1f5f9] hover:border-[#cbd5e1] transition-colors"
            >
              Clear
            </button>
            <button
              onClick={handleApplyFilters}
              className="flex-1 px-5 py-2.5 bg-gradient-to-br from-[#2563eb] to-[#1e40af] border-none rounded-md text-14 font-semibold text-white hover:shadow-lg transition-all"
            >
              Apply
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
