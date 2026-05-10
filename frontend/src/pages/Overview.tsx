import { useEffect, useState } from 'react'
import {
  Activity,
  CheckCircle2,
  XCircle,
  Clock,
  TrendingUp,
  AlertTriangle,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'
import { fetchDashboardStats, fetchAIInsights } from '../services/api'
import type { DashboardStats, AIInsights } from '../types'

const statusColors: Record<string, string> = {
  completed: 'text-green-600 bg-green-50 border-green-200',
  failed: 'text-red-600 bg-red-50 border-red-200',
  running: 'text-blue-600 bg-blue-50 border-blue-200',
  pending: 'text-yellow-600 bg-yellow-50 border-yellow-200',
  partially_completed: 'text-orange-600 bg-orange-50 border-orange-200',
}

const statusLabels: Record<string, string> = {
  completed: 'Completed',
  failed: 'Failed',
  running: 'Running',
  pending: 'Pending',
  partially_completed: 'Partial',
}

export default function Overview() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [insights, setInsights] = useState<AIInsights | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([fetchDashboardStats(), fetchAIInsights()])
      .then(([s, i]) => {
        setStats(s)
        setInsights(i)
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <AlertTriangle className="w-12 h-12 text-red-400 mx-auto mb-3" />
          <p className="text-gray-600">{error}</p>
        </div>
      </div>
    )
  }

  if (!stats) return null

  const chartData = Object.entries(stats.type_distribution).map(([name, value]) => ({
    name: name.replace(/_/g, ' '),
    count: value,
  }))

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard Overview</h1>
        <p className="text-gray-500 mt-1">Real-time monitoring of your automation engine</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon={Activity}
          label="Total Events"
          value={stats.total_events}
          color="blue"
        />
        <StatCard
          icon={CheckCircle2}
          label="Today Success"
          value={stats.today.success}
          color="green"
        />
        <StatCard
          icon={XCircle}
          label="Today Failed"
          value={stats.today.failed}
          color="red"
        />
        <StatCard
          icon={Clock}
          label="Avg Duration"
          value={`${stats.avg_duration_ms}ms`}
          color="purple"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Workflow Type Distribution */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Workflow Types</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Status Distribution */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Status Distribution</h2>
          <div className="space-y-3">
            {Object.entries(stats.status_distribution).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div
                    className={`px-2.5 py-0.5 rounded-full text-xs font-medium border ${
                      statusColors[status] || 'text-gray-600 bg-gray-50 border-gray-200'
                    }`}
                  >
                    {statusLabels[status] || status}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-32 bg-gray-100 rounded-full h-2">
                    <div
                      className="bg-primary-500 h-2 rounded-full transition-all"
                      style={{
                        width: `${stats.total_events > 0 ? (count / stats.total_events) * 100 : 0}%`,
                      }}
                    />
                  </div>
                  <span className="text-sm font-medium text-gray-700 w-8 text-right">
                    {count}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI Insights Summary */}
      {insights && (
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-primary-600" />
            <h2 className="text-lg font-semibold text-gray-900">AI Insights</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-900">{insights.total_workflows}</p>
              <p className="text-sm text-gray-500">Workflows (7d)</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-2xl font-bold text-green-600">{insights.success_rate}%</p>
              <p className="text-sm text-green-600">Success Rate</p>
            </div>
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <p className="text-2xl font-bold text-red-600">{insights.failed_count}</p>
              <p className="text-sm text-red-600">Failed</p>
            </div>
          </div>
          {insights.recommendations.length > 0 && (
            <div className="space-y-2">
              <p className="text-sm font-medium text-gray-700">Recommendations:</p>
              {insights.recommendations.map((rec, i) => (
                <div key={i} className="flex items-start gap-2 text-sm text-gray-600">
                  <span className="text-primary-500 mt-0.5">•</span>
                  <span>{rec}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Recent Events */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Events</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-2 font-medium text-gray-500">Type</th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">Status</th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">Triggered By</th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">Logs</th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">Time</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent_events.map((event) => (
                <tr key={event.event_id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-3 px-2 capitalize">{event.workflow_type.replace(/_/g, ' ')}</td>
                  <td className="py-3 px-2">
                    <span
                      className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium border ${
                        statusColors[event.status] || 'text-gray-600 bg-gray-50 border-gray-200'
                      }`}
                    >
                      {statusLabels[event.status] || event.status}
                    </span>
                  </td>
                  <td className="py-3 px-2 text-gray-600">{event.triggered_by || '—'}</td>
                  <td className="py-3 px-2 text-gray-600">{event.log_count}</td>
                  <td className="py-3 px-2 text-gray-500">
                    {new Date(event.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function StatCard({
  icon: Icon,
  label,
  value,
  color,
}: {
  icon: React.ElementType
  label: string
  value: string | number
  color: 'blue' | 'green' | 'red' | 'purple'
}) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
    purple: 'bg-purple-50 text-purple-600',
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{label}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
        </div>
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </div>
  )
}
