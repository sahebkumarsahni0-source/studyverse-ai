/** Typed API client for all STUDYVERSE AI backend modules (uses Vite /api proxy by default for same-origin cookies). */
const API_BASE = (import.meta as { env?: Record<string, string> }).env?.VITE_API_BASE_URL || "";

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  account_state?: string;
  roles: string[];
  is_staff?: boolean;
  is_superuser?: boolean;
  is_admin?: boolean;
  mfa_enabled?: boolean;
  preferred_language?: string;
}

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error: { code: string; message: string; details?: Record<string, unknown> } | null;
  meta: Record<string, unknown>;
}

function getCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie.match(new RegExp(`(^|; )${name}=([^;]+)`));
  return match ? decodeURIComponent(match[2]) : null;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<ApiEnvelope<T>> {
  const method = (options.method || "GET").toUpperCase();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (method !== "GET" && method !== "HEAD") {
    const csrf = getCookie("csrftoken");
    if (csrf) headers["X-CSRFToken"] = csrf;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    ...options,
    headers,
  });

  try {
    return (await res.json()) as ApiEnvelope<T>;
  } catch {
    return {
      success: false,
      data: null as unknown as T,
      error: { code: `HTTP_${res.status}`, message: `Server returned status ${res.status}` },
      meta: {},
    };
  }
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body !== undefined ? JSON.stringify(body) : undefined }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "PATCH", body: body !== undefined ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: "DELETE" }),
  uploadFile: async <T>(path: string, file: File): Promise<ApiEnvelope<T>> => {
    const fd = new FormData();
    fd.append("file", file);
    const headers: Record<string, string> = {};
    const csrf = getCookie("csrftoken");
    if (csrf) headers["X-CSRFToken"] = csrf;
    const res = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      credentials: "include",
      headers,
      body: fd,
    });
    try {
      return (await res.json()) as ApiEnvelope<T>;
    } catch {
      return {
        success: false,
        data: null as unknown as T,
        error: { code: `HTTP_${res.status}`, message: `Server returned status ${res.status}` },
        meta: {},
      };
    }
  },

  // Auth
  me: () => request<AuthUser>("/api/v1/accounts/me/"),
  login: (email: string, password: string) =>
    request<AuthUser>("/api/v1/accounts/login/", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (payload: { email: string; password: string; full_name: string; preferred_language?: string }) =>
    request<AuthUser>("/api/v1/accounts/register/", { method: "POST", body: JSON.stringify(payload) }),
  logout: () => request<{ logged_out: boolean }>("/api/v1/accounts/logout/", { method: "POST" }),

  // Admin Control Center
  adminOverview: () => request<Record<string, unknown>>("/api/v1/admin-center/overview/"),
  knowledgeOverview: () => request<Record<string, unknown>>("/api/v1/knowledge/admin/overview/"),
  ingestionSources: () => request<{ sources: Array<Record<string, unknown>> }>("/api/v1/ingestion/admin/sources/"),
  pdfDocuments: () => request<{ documents: Array<Record<string, unknown>> }>("/api/v1/pdf/admin/documents/"),

  // Student Modules
  examCategories: () =>
    request<{ categories: Array<{ id: string; slug: string; name: string; name_hi?: string }> }>("/api/v1/exams/categories/"),
  askAITeacher: (prompt: string, language = "hi", conversation_id?: string) =>
    request<{
      conversation_id: string;
      reply: string;
      is_simulated: boolean;
      grounded: boolean;
      verification_status: string;
      citations: Array<{ title: string; source_name: string; source_url: string; verification_status: string }>;
    }>("/api/v1/ai-teacher/ask/", { method: "POST", body: JSON.stringify({ prompt, language, conversation_id }) }),
  notes: () => request<{ notes: Array<{ id: string; title: string; body: string; sync_version: number }> }>("/api/v1/notes/"),
  studyPlans: () =>
    request<{
      plans: Array<{
        id: string;
        title: string;
        tasks: Array<{ id: string; title: string; scheduled_date: string; is_completed: boolean; is_rest_day: boolean }>;
      }>;
    }>("/api/v1/study-planner/plans/"),
  currentAffairs: () =>
    request<{
      articles: Array<{ id: string; title: string; summary: string; primary_source_name: string; published_date: string }>;
    }>("/api/v1/current-affairs/articles/"),
  notifications: () =>
    request<{ notifications: Array<{ id: string; title: string; body: string; is_read: boolean }> }>("/api/v1/notifications/"),
  wallet: () => request<{ balances: Record<string, string> }>("/api/v1/rewards/wallet/"),
  mastery: () =>
    request<{ mastery: Array<{ id: string; topic_name: string; accuracy_pct: string | null; classification: string }> }>(
      "/api/v1/analytics/mastery/"
    ),
  communityThreads: () =>
    request<{ threads: Array<{ id: string; title: string; body: string; is_resolved: boolean; reply_count: number }> }>(
      "/api/v1/community/threads/"
    ),
};
