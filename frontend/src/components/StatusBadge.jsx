const STATUS_STYLES = {
  PENDING: 'bg-gray-700 text-gray-300',
  CALL_INITIATED: 'bg-blue-900 text-blue-300 animate-pulse',
  QUALIFIED: 'bg-green-900 text-green-300',
  NOT_INTERESTED: 'bg-red-900 text-red-300',
  FAILED: 'bg-orange-900 text-orange-300',
  NEEDS_REVIEW: 'bg-yellow-900 text-yellow-300',
}

const STATUS_ICONS = {
  PENDING: '⏳',
  CALL_INITIATED: '📞',
  QUALIFIED: '✅',
  NOT_INTERESTED: '❌',
  FAILED: '⚠️',
  NEEDS_REVIEW: '🔍',
}

export default function StatusBadge({ status }) {
  const style = STATUS_STYLES[status] || 'bg-gray-700 text-gray-300'
  const icon = STATUS_ICONS[status] || '❓'
  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold ${style}`}>
      <span>{icon}</span>
      {status}
    </span>
  )
}
