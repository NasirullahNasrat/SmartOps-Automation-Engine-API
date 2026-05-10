import type {
  DashboardStats,
  WorkflowEvent,
  AutomationLog,
  TimelineResponse,
  AIInsights,
  AnalysisResult,
  EmailSummary,
} from "../types";

const API_BASE = "/api";

interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

async function request<T>(
  url: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response
      .json()
      .catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

// ── Dashboard ──

export async function fetchDashboardStats() {
  return request<DashboardStats>("/workflows/dashboard/stats/");
}

export async function fetchTimeline() {
  return request<TimelineResponse>("/workflows/dashboard/timeline/");
}

export async function fetchAIInsights() {
  return request<AIInsights>("/workflows/dashboard/ai-insights/");
}

// ── Workflows (paginated) ──

export async function fetchWorkflowEvents(
  params?: Record<string, string>
): Promise<WorkflowEvent[]> {
  const query = params
    ? "?" + new URLSearchParams(params).toString()
    : "";
  const data = await request<PaginatedResponse<WorkflowEvent>>(
    `/workflows/events/${query}`
  );
  return data.results;
}

export async function fetchWorkflowEvent(id: string) {
  return request<WorkflowEvent>(`/workflows/events/${id}/`);
}

// ── Automation Logs (paginated) ──

export async function fetchAutomationLogs(
  params?: Record<string, string>
): Promise<AutomationLog[]> {
  const query = params
    ? "?" + new URLSearchParams(params).toString()
    : "";
  const data = await request<PaginatedResponse<AutomationLog>>(
    `/workflows/logs/${query}`
  );
  return data.results;
}

// ── AI Analysis ──

export async function analyzeMessage(message: string) {
  return request<AnalysisResult>("/automation/analyze/", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}

export async function summarizeEmail(subject: string, body: string) {
  return request<EmailSummary>("/automation/summarize-email/", {
    method: "POST",
    body: JSON.stringify({ subject, body }),
  });
}

// ── Trigger Workflow ──

export async function triggerWorkflow(
  workflowType: string,
  targetUserId?: number,
  payload?: Record<string, unknown>
) {
  return request("/automation/trigger/", {
    method: "POST",
    body: JSON.stringify({
      workflow_type: workflowType,
      target_user_id: targetUserId,
      payload,
    }),
  });
}

// ── n8n ──

export async function triggerN8n(
  eventType: string,
  payload: Record<string, unknown>
) {
  return request("/automation/trigger-n8n/", {
    method: "POST",
    body: JSON.stringify({ event_type: eventType, payload }),
  });
}

// ── User Registration ──

export async function registerUser(
  username: string,
  email: string,
  password: string,
  role?: string
) {
  return request<{ message: string; user: Record<string, unknown> }>(
    "/accounts/register/",
    {
      method: "POST",
      body: JSON.stringify({ username, email, password, role }),
    }
  );
}
