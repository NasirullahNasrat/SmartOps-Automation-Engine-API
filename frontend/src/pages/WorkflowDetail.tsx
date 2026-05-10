import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { fetchWorkflowEvent, fetchAutomationLogs } from "../services/api";
import type { WorkflowEvent, AutomationLog } from "../types";
import {
  ArrowLeft,
  Clock,
  Activity,
  User,
  Hash,
  AlertCircle,
  CheckCircle2,
  XCircle,
  Loader2,
  FileText,
} from "lucide-react";

const statusColors: Record<string, string> = {
  completed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
  running: "bg-blue-100 text-blue-700",
  pending: "bg-yellow-100 text-yellow-700",
  partially_completed: "bg-orange-100 text-orange-700",
};

const levelColors: Record<string, string> = {
  info: "bg-blue-100 text-blue-700",
  warning: "bg-yellow-100 text-yellow-700",
  error: "bg-red-100 text-red-700",
  debug: "bg-gray-100 text-gray-700",
};

export default function WorkflowDetail() {
  const { id } = useParams<{ id: string }>();
  const [event, setEvent] = useState<WorkflowEvent | null>(null);
  const [logs, setLogs] = useState<AutomationLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      fetchWorkflowEvent(id),
      fetchAutomationLogs({ workflow_event: id }),
    ])
      .then(([evt, logList]) => {
        setEvent(evt);
        setLogs(logList);
      })
      .catch((err: unknown) => {
        setError(
          err instanceof Error ? err.message : "Failed to load workflow details"
        );
      })
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  if (error || !event) {
    return (
      <div className="space-y-4">
        <Link
          to="/workflows"
          className="inline-flex items-center gap-2 text-sm text-gray-500 hover:text-gray-700"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Workflows
        </Link>
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm flex items-center gap-2">
          <AlertCircle className="w-5 h-5" />
          {error || "Workflow event not found"}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Back link */}
      <Link
        to="/workflows"
        className="inline-flex items-center gap-2 text-sm text-gray-500 hover:text-gray-700"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Workflows
      </Link>

      {/* Header */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-xl font-bold text-gray-900 capitalize">
              {event.workflow_type} Workflow
            </h1>
            <p className="text-sm text-gray-500 mt-1">
              Event ID:{" "}
              <code className="bg-gray-100 px-1.5 py-0.5 rounded text-xs">
                {event.event_id}
              </code>
            </p>
          </div>
          <span
            className={`px-3 py-1 rounded-full text-xs font-medium ${
              statusColors[event.status] || "bg-gray-100 text-gray-700"
            }`}
          >
            {event.status.replace(/_/g, " ")}
          </span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div className="flex items-center gap-2 text-gray-600">
            <Activity className="w-4 h-4 text-gray-400" />
            <span className="font-medium text-gray-900 capitalize">
              {event.workflow_type}
            </span>
          </div>
          <div className="flex items-center gap-2 text-gray-600">
            <User className="w-4 h-4 text-gray-400" />
            <span>{event.triggered_by_name || "System"}</span>
          </div>
          <div className="flex items-center gap-2 text-gray-600">
            <Hash className="w-4 h-4 text-gray-400" />
            <code className="text-xs">
              {event.transaction_id.slice(0, 12)}...
            </code>
          </div>
          <div className="flex items-center gap-2 text-gray-600">
            <Clock className="w-4 h-4 text-gray-400" />
            <span>{new Date(event.created_at).toLocaleString()}</span>
          </div>
        </div>

        {event.target_user_name && (
          <div className="mt-3 text-sm text-gray-600">
            <span className="font-medium text-gray-900">Target User:</span>{" "}
            {event.target_user_name}
          </div>
        )}

        {event.error_message && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700 flex items-start gap-2">
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
            <span>{event.error_message}</span>
          </div>
        )}

        {event.started_at && (
          <div className="mt-3 text-xs text-gray-400">
            Started: {new Date(event.started_at).toLocaleString()}
            {event.completed_at &&
              ` • Completed: ${new Date(event.completed_at).toLocaleString()}`}
          </div>
        )}
      </div>

      {/* Logs section */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-center gap-3 mb-4">
          <FileText className="w-5 h-5 text-gray-500" />
          <h2 className="text-lg font-semibold text-gray-900">
            Automation Logs
          </h2>
          <span className="text-sm text-gray-400">({logs.length})</span>
        </div>

        {logs.length === 0 ? (
          <div className="text-center py-8 text-gray-400 text-sm">
            No logs for this workflow event.
          </div>
        ) : (
          <div className="space-y-2">
            {logs.map((log) => (
              <div
                key={log.log_id}
                className="flex items-start gap-3 p-3 rounded-lg border border-gray-100 hover:bg-gray-50 transition-colors"
              >
                <div className="mt-0.5">
                  {log.success ? (
                    <CheckCircle2 className="w-4 h-4 text-green-500" />
                  ) : (
                    <XCircle className="w-4 h-4 text-red-500" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-sm font-medium text-gray-900">
                      {log.action.replace(/_/g, " ")}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-xs font-medium ${
                        levelColors[log.log_level] || "bg-gray-100 text-gray-700"
                      }`}
                    >
                      {log.log_level}
                    </span>
                    <span className="text-xs text-gray-400">
                      {log.duration_ms}ms
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-0.5">
                    {log.message}
                  </p>
                  <p className="text-xs text-gray-400 mt-1">
                    {new Date(log.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
