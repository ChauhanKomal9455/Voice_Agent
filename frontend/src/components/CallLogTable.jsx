import StatusBadge from './StatusBadge'

export default function CallLogTable({ logs }) {
  if (!logs || logs.length === 0) {
    return <p className="text-gray-500 text-sm">No call logs yet.</p>
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm text-left">
        <thead>
          <tr className="border-b border-gray-800 text-gray-400">
            <th className="pb-2 pr-4">Customer ID</th>
            <th className="pb-2 pr-4">Status</th>
            <th className="pb-2 pr-4">Summary</th>
            <th className="pb-2">Evaluation</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log) => (
            <tr key={log.id} className="border-b border-gray-800 hover:bg-gray-900">
              <td className="py-2 pr-4 text-gray-300 font-mono text-xs">
                {log.customer_id?.slice(0, 8)}...
              </td>
              <td className="py-2 pr-4">
                <StatusBadge status={log.status} />
              </td>
              <td className="py-2 pr-4 text-gray-400 max-w-xs truncate">
                {log.summary || log.transcript?.slice(0, 80) || '—'}
              </td>
              <td className="py-2 text-gray-400 max-w-xs truncate">
                {log.evaluation || '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
