import { useState } from "react";
import { triggerWorkflow, triggerN8n } from "../services/api";
import {
  Play,
  Webhook,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

export default function Trigger() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Trigger Actions</h1>
        <p className="text-gray-500 mt-1">
          Execute workflows and n8n webhooks directly from the dashboard.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <TriggerWorkflowSection />
        <TriggerN8nSection />
      </div>
    </div>
  );
}

function TriggerWorkflowSection() {
  const [workflowType, setWorkflowType] = useState("onboarding");
  const [targetUserId, setTargetUserId] = useState("");
  const [payload, setPayload] = useState("{\n  \n}");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{
    success: boolean;
    message: string;
  } | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    try {
      let parsedPayload: Record<string, unknown> = {};
      try {
        parsedPayload = JSON.parse(payload);
      } catch {
        setResult({
          success: false,
          message: "Invalid JSON in payload field.",
        });
        setLoading(false);
        return;
      }
      const res = await triggerWorkflow(
        workflowType,
        targetUserId ? Number(targetUserId) : undefined,
        parsedPayload
      ) as { message?: string };
      setResult({
        success: true,
        message: res.message || "Workflow triggered successfully!",
      });
    } catch (err: unknown) {
      setResult({
        success: false,
        message: err instanceof Error ? err.message : "Failed to trigger workflow",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center">
          <Play className="w-5 h-5 text-indigo-600" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            Trigger Workflow
          </h2>
          <p className="text-sm text-gray-500">
            Start an onboarding or notification workflow
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Workflow Type
          </label>
          <select
            value={workflowType}
            onChange={(e) => setWorkflowType(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
          >
            <option value="onboarding">Onboarding</option>
            <option value="notification">Notification</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Target User ID <span className="text-gray-400">(optional)</span>
          </label>
          <input
            type="number"
            value={targetUserId}
            onChange={(e) => setTargetUserId(e.target.value)}
            placeholder="e.g. 1"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Payload <span className="text-gray-400">(JSON)</span>
          </label>
          <textarea
            value={payload}
            onChange={(e) => setPayload(e.target.value)}
            rows={5}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm font-mono focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition-colors"
        >
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Play className="w-4 h-4" />
          )}
          {loading ? "Triggering..." : "Trigger Workflow"}
        </button>
      </form>

      {result && (
        <div
          className={`mt-4 p-3 rounded-lg text-sm flex items-start gap-2 ${
            result.success
              ? "bg-green-50 text-green-700 border border-green-200"
              : "bg-red-50 text-red-700 border border-red-200"
          }`}
        >
          {result.success ? (
            <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" />
          ) : (
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
          )}
          <span>{result.message}</span>
        </div>
      )}
    </div>
  );
}

function TriggerN8nSection() {
  const [eventType, setEventType] = useState("user.created");
  const [payload, setPayload] = useState(
    JSON.stringify({ userId: 1, email: "user@example.com" }, null, 2)
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{
    success: boolean;
    message: string;
  } | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    try {
      let parsedPayload: Record<string, unknown> = {};
      try {
        parsedPayload = JSON.parse(payload);
      } catch {
        setResult({
          success: false,
          message: "Invalid JSON in payload field.",
        });
        setLoading(false);
        return;
      }
      const res = await triggerN8n(eventType, parsedPayload) as { message?: string };
      setResult({
        success: true,
        message: res.message || "n8n webhook triggered successfully!",
      });
    } catch (err: unknown) {
      setResult({
        success: false,
        message: err instanceof Error ? err.message : "Failed to trigger n8n webhook",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 bg-emerald-100 rounded-lg flex items-center justify-center">
          <Webhook className="w-5 h-5 text-emerald-600" />
        </div>
        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            Trigger n8n Webhook
          </h2>
          <p className="text-sm text-gray-500">
            Send an event to n8n for external automation
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Event Type
          </label>
          <select
            value={eventType}
            onChange={(e) => setEventType(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
          >
            <option value="user.created">User Created</option>
            <option value="user.updated">User Updated</option>
            <option value="workflow.completed">Workflow Completed</option>
            <option value="workflow.failed">Workflow Failed</option>
            <option value="alert.high">High Priority Alert</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Payload <span className="text-gray-400">(JSON)</span>
          </label>
          <textarea
            value={payload}
            onChange={(e) => setPayload(e.target.value)}
            rows={6}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm font-mono focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700 disabled:opacity-50 transition-colors"
        >
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Webhook className="w-4 h-4" />
          )}
          {loading ? "Triggering..." : "Trigger n8n Webhook"}
        </button>
      </form>

      {result && (
        <div
          className={`mt-4 p-3 rounded-lg text-sm flex items-start gap-2 ${
            result.success
              ? "bg-green-50 text-green-700 border border-green-200"
              : "bg-red-50 text-red-700 border border-red-200"
          }`}
        >
          {result.success ? (
            <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" />
          ) : (
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
          )}
          <span>{result.message}</span>
        </div>
      )}
    </div>
  );
}
