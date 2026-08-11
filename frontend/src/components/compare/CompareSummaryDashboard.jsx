import { useState } from 'react'

function StatusBadge({ status }) {
  if (status === 'Present') {
    return <span className="inline-flex items-center rounded-md bg-green-50 px-2 py-1 text-xs font-medium text-green-700 ring-1 ring-inset ring-green-600/20">Present</span>
  }
  if (status === 'NotPresent') {
    return <span className="inline-flex items-center rounded-md bg-red-50 px-2 py-1 text-xs font-medium text-red-700 ring-1 ring-inset ring-red-600/10">NotPresent</span>
  }
  if (status === 'New') {
    return <span className="inline-flex items-center rounded-md bg-amber-50 px-2 py-1 text-xs font-medium text-amber-700 ring-1 ring-inset ring-amber-600/20">New</span>
  }
  return <span className="text-slate-500">{status}</span>
}

function SummaryTable({ title, rows }) {
  const [expanded, setExpanded] = useState(true)
  
  if (!rows || Object.keys(rows).length === 0) return null
  
  return (
    <div className="mb-6">
      <div 
        className="flex items-center justify-between cursor-pointer bg-slate-100 p-3 rounded-t-md border-t border-l border-r border-slate-200 hover:bg-slate-200 transition-colors"
        onClick={() => setExpanded(!expanded)}
      >
        <h3 className="text-sm font-semibold text-slate-700">{title}</h3>
        <span className="text-slate-400 text-xs font-medium">{expanded ? '▼ Collapse' : '▶ Expand'}</span>
      </div>
      
      {expanded && (
        <div className="overflow-x-auto border-b border-l border-r border-slate-200 rounded-b-md">
          <table className="min-w-full text-sm border-collapse">
            <thead className="bg-slate-50">
              <tr>
                <th className="text-left font-medium text-slate-600 px-3 py-2 border-b border-slate-200">Category</th>
                <th className="text-center font-medium text-slate-600 px-3 py-2 border-b border-slate-200">Present</th>
                <th className="text-center font-medium text-slate-600 px-3 py-2 border-b border-slate-200">NotPresent</th>
                <th className="text-center font-medium text-slate-600 px-3 py-2 border-b border-slate-200">New</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(rows).map(([category, counts]) => (
                <tr key={category} className="odd:bg-white even:bg-slate-50 hover:bg-slate-100">
                  <td className="px-3 py-2 border-b border-slate-100 text-slate-700 font-medium whitespace-nowrap">
                    {category}
                  </td>
                  <td className="px-3 py-2 border-b border-slate-100 text-center">
                    {counts.Present > 0 ? <StatusBadge status="Present" /> : <span className="text-slate-400 font-mono">0</span>}
                    <span className="ml-2 font-mono text-slate-700">{counts.Present > 0 ? counts.Present : ''}</span>
                  </td>
                  <td className="px-3 py-2 border-b border-slate-100 text-center">
                    {counts.NotPresent > 0 ? <StatusBadge status="NotPresent" /> : <span className="text-slate-400 font-mono">0</span>}
                    <span className="ml-2 font-mono text-slate-700">{counts.NotPresent > 0 ? counts.NotPresent : ''}</span>
                  </td>
                  <td className="px-3 py-2 border-b border-slate-100 text-center">
                    {counts.New > 0 ? <StatusBadge status="New" /> : <span className="text-slate-400 font-mono">0</span>}
                    <span className="ml-2 font-mono text-slate-700">{counts.New > 0 ? counts.New : ''}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function CompareSummaryDashboard({ dashboardSummary }) {
  if (!dashboardSummary) return null
  
  return (
    <div className="mb-8">
      <h2 className="text-lg font-bold text-slate-800 mb-4">Comparison Dashboard</h2>
      <div className="grid grid-cols-1 gap-4">
        {dashboardSummary.bands && (
          <SummaryTable title={dashboardSummary.bands.title} rows={dashboardSummary.bands.rows} />
        )}
        {dashboardSummary.ca_combos && (
          <SummaryTable title={dashboardSummary.ca_combos.title} rows={dashboardSummary.ca_combos.rows} />
        )}
        {dashboardSummary.ie_components && (
          <SummaryTable title={dashboardSummary.ie_components.title} rows={dashboardSummary.ie_components.rows} />
        )}
      </div>
    </div>
  )
}

export { StatusBadge }
export default CompareSummaryDashboard
