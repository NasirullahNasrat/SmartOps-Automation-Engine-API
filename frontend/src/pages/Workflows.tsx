import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { RefreshCw, AlertTriangle, Search, ExternalLink } from 'lucide-react'
import { fetchWorkflowEvents } from '../services/api'
import type { WorkflowEvent } from '../types'

const statusColors: Record<string, string> = {
  completed: 'text-green-700 bg-green-50 border-green-200',
  failed: 'text-red-700 bg-red-50 border-red-200',
  running: 'text-blue-700 bg-blue-50 border-blue-200',
  pending: 'text-yellow-700 bg-yellow-50 border-yellow-200',
  partially_completed: 'text-orange-700 bg-orange-50 border-orange-200',
}

const statusLabels: Record<string, string> = {
  completed: 'Completed',
  failed: 'Failed',
  running: 'Running',
  pending: 'Pending',
  partially_completed: 'Partial',
}

export default function Workflows() {
  const [events, setEvents] = useState<WorkflowEvent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  const load = () => {
    setLoading(true)
    const params: Record<string, string> = {}
    if (statusFilter) params.status = statusFilter
    if (search) params.search = search

    fetchWorkflowEvents(params)
      .then(setEvents)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [statusFilter])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Workflow Monitoring</h1>
          <p className="text-gray-500 mt-1">Track and monitor all workflow executions</p>
        </div>
        <button
          onClick={load}
          className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search by transaction ID, type..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && load()}
            className="w-full pl-10 pr-4 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
        >
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="running">Running</option>
          <option value="completed">Completed</option>
          <option value="failed">Failed</option>
          <option value="partially_completed">Partial</option>
        </select>
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-center gap-2 p-4 text-red-700 bg-red-50 rounded-lg border border-red-200">
          <AlertTriangle className="w-5 h-5" />
          <span className="text-sm">{error}</span>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary-600" />
        </div>
      )}

      {/* Table */}
      {!loading && !error && (
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50 border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Type</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Status</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Transaction ID</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Triggered By</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Logs</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Created</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Error</th>
                </tr>
              </thead>
              <tbody>
                {events.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="text-center py-8 text-gray-500">
                      No workflow events found
                    </td>
                  </tr>
                ) : (
                  events.map((event) => (
                    <tr
                      key={event.event_id}
                      className="border-b border-gray-100 hover:bg-gray-50 cursor-pointer"
                      onClick={() => window.location.href = `/workflows/${event.event_id}`}
                    >
                      <td className="py-3 px-4 capitalize font-medium flex items-center gap-2">
                        {event.workflow_type.replace(/_/g, ' ')}
                        <ExternalLink className="w-3 h-3 text-gray-300" />
                      </td>
                      <td className="py-3 px-4">
                        <span
                          className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium border ${
                            statusColors[event.status] || 'text-gray-600 bg-gray-50'
                          }`}
                        >
                          {statusLabels[event.status] || event.status}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-xs text-gray-500">
                        {event.transaction_id.substring(0, 12)}...
                      </td>
                      <td className="py-3 px-4 text-gray-600">{event.triggered_by || '—'}</td>
                      <td className="py-3 px-4 text-gray-600">{event.log_count}</td>
                      <td className="py-3 px-4 text-gray-500">
                        {new Date(event.created_at).toLocaleString()}
                      </td>
                      <td className="py-3 px-4 max-w-[200px]">
                        {event.error_message ? (
                          <span className="text-red-600 text-xs">{event.error_message.substring(0, 60)}</span>
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
