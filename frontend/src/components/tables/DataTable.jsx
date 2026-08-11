import { useState, useMemo } from 'react'

// Generic bordered table shell with a sticky header, used by all three
// capability tables so they share one consistent look.
function DataTable({ title, columns, rows, emptyLabel }) {
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' })
  const [currentPage, setCurrentPage] = useState(1)
  const pageSize = 50

  const handleSort = (colIndex) => {
    let direction = 'asc'
    if (sortConfig.key === colIndex && sortConfig.direction === 'asc') {
      direction = 'desc'
    }
    setSortConfig({ key: colIndex, direction })
    setCurrentPage(1)
  }

  const sortedRows = useMemo(() => {
    let sortableItems = [...rows]
    if (sortConfig.key !== null) {
      sortableItems.sort((a, b) => {
        const aVal = String(a[sortConfig.key] ?? '')
        const bVal = String(b[sortConfig.key] ?? '')
        return aVal.localeCompare(bVal, undefined, { numeric: true }) * (sortConfig.direction === 'asc' ? 1 : -1)
      })
    }
    return sortableItems
  }, [rows, sortConfig])

  const paginatedRows = useMemo(() => {
    const startIdx = (currentPage - 1) * pageSize
    return sortedRows.slice(startIdx, startIdx + pageSize)
  }, [sortedRows, currentPage, pageSize])

  const totalPages = Math.ceil(sortedRows.length / pageSize)

  return (
    <div className="mb-8">
      <div className="flex justify-between items-center mb-2">
        <h3 className="text-sm font-semibold text-slate-700">{title} <span className="text-slate-400 font-normal">({sortedRows.length})</span></h3>
      </div>
      <div className="overflow-x-auto border border-slate-200 rounded-md">
        <table className="min-w-full text-sm border-collapse">
          <thead className="sticky top-0 bg-slate-100 shadow-sm z-10">
            <tr>
              {columns.map((col, idx) => (
                <th
                  key={col}
                  onClick={() => handleSort(idx)}
                  className="text-left font-medium text-slate-600 px-3 py-2 border-b border-slate-200 whitespace-nowrap cursor-pointer hover:bg-slate-200 select-none"
                >
                  <div className="flex items-center gap-1">
                    {col}
                    {sortConfig.key === idx ? (
                      <span className="text-slate-400 text-xs">{sortConfig.direction === 'asc' ? '▲' : '▼'}</span>
                    ) : (
                      <span className="text-transparent text-xs">▲</span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paginatedRows.length === 0 && (
              <tr>
                <td colSpan={columns.length} className="px-3 py-4 text-center text-slate-400">
                  {emptyLabel || 'No data'}
                </td>
              </tr>
            )}
            {paginatedRows.map((row, i) => (
              <tr key={i} className="odd:bg-white even:bg-slate-50 hover:bg-slate-100">
                {row.map((cell, j) => (
                  <td key={j} className="px-3 py-2 border-b border-slate-100 text-slate-700 whitespace-nowrap">
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      
      {totalPages > 1 && (
        <div className="mt-3 flex items-center justify-between text-sm text-slate-600">
          <div>
            Showing {(currentPage - 1) * pageSize + 1} to {Math.min(currentPage * pageSize, sortedRows.length)} of {sortedRows.length} entries
          </div>
          <div className="flex gap-1">
            <button
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              disabled={currentPage === 1}
              className="px-2 py-1 rounded border border-slate-300 disabled:opacity-50 hover:bg-slate-100"
            >
              Previous
            </button>
            <span className="px-3 py-1">Page {currentPage} of {totalPages}</span>
            <button
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              disabled={currentPage === totalPages}
              className="px-2 py-1 rounded border border-slate-300 disabled:opacity-50 hover:bg-slate-100"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default DataTable
