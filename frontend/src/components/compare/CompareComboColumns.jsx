import { useState, useMemo } from 'react'

function ColumnList({ label, items, tint }) {
  const tints = {
    neutral: 'border-slate-200 bg-slate-50',
    red: 'border-red-200 bg-red-50',
    green: 'border-green-200 bg-green-50',
  }
  
  const [filter, setFilter] = useState('')
  const [limit, setLimit] = useState(50)

  const filteredItems = useMemo(() => {
    if (!filter) return items
    const lower = filter.toLowerCase()
    return items.filter(i => String(i).toLowerCase().includes(lower))
  }, [items, filter])

  const visibleItems = filteredItems.slice(0, limit)
  const hasMore = filteredItems.length > limit

  return (
    <div className={`flex-1 min-w-0 border rounded-md p-3 flex flex-col ${tints[tint]}`}>
      <div className="flex justify-between items-center mb-2">
        <div className="text-xs font-semibold text-slate-600">{label} ({filteredItems.length}{filteredItems.length !== items.length ? ` / ${items.length}` : ''})</div>
      </div>
      
      {items.length > 0 && (
        <input 
          type="text" 
          placeholder="Filter..." 
          value={filter}
          onChange={e => {
            setFilter(e.target.value)
            setLimit(50)
          }}
          className="mb-2 px-2 py-1 text-xs border border-slate-300 rounded focus:outline-none focus:border-slate-400"
        />
      )}

      {filteredItems.length === 0 ? (
        <div className="text-xs text-slate-400">None</div>
      ) : (
        <ul className="text-xs font-mono text-slate-700 space-y-1 overflow-y-auto" style={{ maxHeight: '16rem' }}>
          {visibleItems.map((item) => (
            <li key={item} className="break-all">{item}</li>
          ))}
          {hasMore && (
            <li className="pt-2 pb-1 flex justify-center">
              <button 
                onClick={() => setLimit(prev => prev + 50)}
                className="text-xs font-medium text-blue-600 hover:text-blue-800 underline"
              >
                Show {Math.min(50, filteredItems.length - limit)} more
              </button>
            </li>
          )}
        </ul>
      )}
    </div>
  )
}

// Renders a section's both / only_ref / only_dut key lists side by side.
function CompareComboColumns({ title, section }) {
  const both = section?.both || []
  const onlyRef = section?.only_ref || []
  const onlyDut = section?.only_dut || []

  return (
    <div className="mb-8">
      <h3 className="text-sm font-semibold text-slate-700 mb-2">{title}</h3>
      <div className="flex flex-col sm:flex-row gap-3">
        <ColumnList label="Supported by both" items={both} tint="neutral" />
        <ColumnList label="Only in Reference" items={onlyRef} tint="red" />
        <ColumnList label="Only in DUT" items={onlyDut} tint="green" />
      </div>
    </div>
  )
}

export default CompareComboColumns
