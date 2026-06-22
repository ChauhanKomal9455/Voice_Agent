import StatusBadge from './StatusBadge'

export default function LeadCard({ customer, onReset }) {
  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-gray-800 hover:border-gray-700 transition">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-lg font-semibold text-gray-100">{customer.name}</h3>
          <p className="text-sm text-gray-400 mt-1">{customer.phone_number}</p>
        </div>
        <StatusBadge status={customer.status} />
      </div>
      {customer.vapi_call_id && (
        <div className="mt-3 text-xs text-gray-500">
          Call ID: <code className="bg-gray-800 px-1 py-0.5 rounded">{customer.vapi_call_id.slice(0, 12)}...</code>
        </div>
      )}
      {onReset && customer.status !== 'PENDING' && (
        <button
          onClick={() => onReset(customer.id)}
          className="mt-3 text-xs text-blue-400 hover:text-blue-300 underline"
        >
          Reset to PENDING
        </button>
      )}
    </div>
  )
}
