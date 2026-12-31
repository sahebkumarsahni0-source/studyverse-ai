// Shared /api/v1/ client for Android (NEVER store provider secrets in mobile code)
// Connected to live STUDYVERSE AI Render production backend over HTTPS.
export const API_ORIGIN = "https://studyverse-ai-1ynw.onrender.com";
export const API_BASE = `${API_ORIGIN}/api/v1`;

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error: { code: string; message: string } | null;
}

let csrfToken: string | null = null;

function captureCsrfFromHeaders(headers: Headers) {
  const setCookie = headers.get("set-cookie");
  if (!setCookie) return;
  const match = setCookie.match(/csrftoken=([^;,\s]+)/i);
  if (match && match[1]) {
    csrfToken = match[1];
  }
}

async function req<T>(path: string, options: RequestInit = {}): Promise<ApiEnvelope<T>> {
  const method = (options.method || "GET").toUpperCase();
  const extraHeaders = (options.headers || {}) as Record<string, string>;
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Accept: "application/json",
    ...extraHeaders,
  };

  if (method !== "GET" && method !== "HEAD") {
    headers["Origin"] = API_ORIGIN;
    headers["Referer"] = `${API_ORIGIN}/`;
    if (csrfToken) {
      headers["X-CSRFToken"] = csrfToken;
    }
  }

  try {
    const res = await fetch(`${API_BASE}${path}`, {
      credentials: "include",
      ...options,
      headers,
    });
    captureCsrfFromHeaders(res.headers);

    const text = await res.text();
    try {
      const parsed = JSON.parse(text) as ApiEnvelope<T>;
      if (parsed && typeof parsed === "object" && "success" in parsed) {
        return parsed;
      }
      return {
        success: res.ok,
        data: parsed as unknown as T,
        error: res.ok ? null : { code: `HTTP_${res.status}`, message: `Server returned status ${res.status}` },
      };
    } catch {
      return {
        success: false,
        data: null as unknown as T,
        error: {
          code: `HTTP_${res.status}`,
          message:
            res.status >= 500
              ? `Server wake ho raha hai ya temporary error aaya (${res.status}). 10 second baad dubara try karein.`
              : `Unexpected server response (${res.status}).`,
        },
      };
    }
  } catch {
    return {
      success: false,
      data: null as unknown as T,
      error: {
        code: "NETWORK_ERROR",
        message: "Internet ya server se connect nahi ho paya. Agar Render free backend sleep mode me hai to 30 second baad dubara try karein.",
      },
    };
  }
}

export const mobileApi = {
  me: () => req<{ id: string; email: string; full_name: string; roles: string[] }>("/accounts/me/"),
  login: (email: string, password: string) =>
    req<{ id: string; email: string; full_name: string; roles: string[] }>("/accounts/login/", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  register: (full_name: string, email: string, password: string) =>
    req<{ id: string; email: string; full_name: string; roles: string[] }>("/accounts/register/", {
      method: "POST",
      body: JSON.stringify({ full_name, email, password, preferred_language: "hi" }),
    }),
  logout: () => req<{ logged_out: boolean }>("/accounts/logout/", { method: "POST" }),
  examCategories: () => req<{ categories: Array<{ id: string; slug: string; name: string; name_hi?: string }> }>("/exams/categories/"),
  askAI: (prompt: string, language = "hi", conversation_id?: string) =>
    req<{ conversation_id: string; reply: string; verification_status?: string; is_simulated?: boolean }>("/ai-teacher/ask/", {
      method: "POST",
      body: JSON.stringify({ prompt, language, conversation_id }),
    }),
  notes: () => req<{ notes: Array<{ id: string; title: string; body: string; created_at?: string }> }>("/notes/"),
  createNote: (title: string, body: string) =>
    req<{ id: string; title: string; body: string }>("/notes/", { method: "POST", body: JSON.stringify({ title, body }) }),

  // Parts B–F: real backend learning engines (no client-side fake scoring)
  profile: () => req<Record<string, any>>("/personalization/profile/"),
  updateProfile: (payload: Record<string, any>) => req<Record<string, any>>("/personalization/profile/", { method: "PATCH", body: JSON.stringify(payload) }),
  startDiagnostic: (exam_slug: string, subjects?: string[]) => req<Record<string, any>>("/personalization/diagnostic/start/", { method: "POST", body: JSON.stringify({ exam_slug, subjects }) }),
  answerDiagnostic: (id: string, payload: Record<string, any>) => req<Record<string, any>>(`/personalization/diagnostic/${id}/answer/`, { method: "POST", body: JSON.stringify(payload) }),
  completeDiagnostic: (id: string) => req<Record<string, any>>(`/personalization/diagnostic/${id}/complete/`, { method: "POST", body: "{}" }),
  studentDashboard: () => req<Record<string, any>>("/analytics/dashboard/"),
  studentRecommendations: () => req<Record<string, any>>("/analytics/recommendations/"),
  weeklyReport: () => req<Record<string, any>>("/analytics/reports/weekly/", { method: "POST", body: "{}" }),
  monthlyReport: () => req<Record<string, any>>("/analytics/reports/monthly/", { method: "POST", body: "{}" }),
  myReports: () => req<Record<string, any>>("/analytics/reports/"),
  todayPlan: () => req<Record<string, any>>("/study-planner/today/"),
  weeklyPlan: () => req<Record<string, any>>("/study-planner/weekly/"),
  generatePlan: (available_minutes: number) => req<Record<string, any>>("/study-planner/generate/", { method: "POST", body: JSON.stringify({ available_minutes }) }),
  dueRevisions: () => req<Record<string, any>>("/study-planner/revisions/due/"),
  completeTask: (id: string) => req<Record<string, any>>(`/study-planner/tasks/${id}/complete/`, { method: "POST", body: "{}" }),
  examIntelligence: () => req<Record<string, any>>("/exam-intelligence/exams/"),
  examSyllabus: (slug: string) => req<Record<string, any>>(`/exam-intelligence/exams/${encodeURIComponent(slug)}/syllabus/`),
  importantQuestions: (slug: string) => req<Record<string, any>>(`/exam-intelligence/exams/${encodeURIComponent(slug)}/questions/important/`),
  verifiedPYQs: (slug: string) => req<Record<string, any>>(`/exam-intelligence/exams/${encodeURIComponent(slug)}/questions/pyq/`),
  teachingSessionStart: (payload: Record<string, any>) => req<Record<string, any>>("/ai-teacher/sessions/start/", { method: "POST", body: JSON.stringify(payload) }),
  teachingSessionHint: (id: string) => req<Record<string, any>>(`/ai-teacher/sessions/${id}/hint/`, { method: "POST", body: "{}" }),
  teachingSessionAnswer: (id: string, answer: string, time_taken_seconds = 0) => req<Record<string, any>>(`/ai-teacher/sessions/${id}/answer/`, { method: "POST", body: JSON.stringify({ answer, time_taken_seconds }) }),
  teachingSessionHistory: (id: string) => req<Record<string, any>>(`/ai-teacher/sessions/${id}/history/`),
  evaluateDescriptive: (payload: { student_text: string; expected_keywords: string[]; max_marks?: number; formula_terms?: string[]; ocr_confidence?: number }) =>
    req<Record<string, any>>("/ai-teacher/evaluate-descriptive/", { method: "POST", body: JSON.stringify(payload) }),
  evaluateAnswerSubmission: (submissionId: string, payload: { confirmed_text?: string; expected_keywords: string[]; max_marks?: number; ocr_confidence?: number }) =>
    req<Record<string, any>>(`/answer-checker/submissions/${submissionId}/evaluate/`, { method: "POST", body: JSON.stringify(payload) }),
  allIndiaCatalog: (state = "", category = "", q = "") =>
    req<Record<string, any>>(`/exams/catalog/?state=${encodeURIComponent(state)}&category=${encodeURIComponent(category)}&q=${encodeURIComponent(q)}`),
  examSubjects: (exam_slug: string, class_level = "", stream = "") =>
    req<Record<string, any>>(`/exams/catalog/subjects/?exam_slug=${encodeURIComponent(exam_slug)}&class_level=${encodeURIComponent(class_level)}&stream=${encodeURIComponent(stream)}`),
  leaderboard: (period: "all_time" | "month" | "week" = "all_time", exam_slug = "") =>
    req<Record<string, any>>(`/mock-tests/leaderboard/?period=${encodeURIComponent(period)}&exam_slug=${encodeURIComponent(exam_slug)}`),
  scopedPdfs: (class_or_level = "", exam = "", subject = "") =>
    req<Record<string, any>>(`/pdf/student/library/?class_or_level=${encodeURIComponent(class_or_level)}&exam=${encodeURIComponent(exam)}&subject=${encodeURIComponent(subject)}`),
  mockTestTemplates: (exam_slug = "") =>
    req<Record<string, any>>(exam_slug ? `/mock-tests/?exam_slug=${encodeURIComponent(exam_slug)}` : "/mock-tests/"),
  startMockTest: (id: string) => req<Record<string, any>>(`/mock-tests/${id}/start/`, { method: "POST", body: "{}" }),
  recoverMockTest: (id: string) => req<Record<string, any>>(`/mock-tests/attempts/${id}/recover/`),
  coachOverview: () => req<Record<string, any>>("/ai-teacher/coach/overview/"),
  coachLesson: (payload: { subject?: string; chapter?: string; topic?: string; language?: string; level?: string; save_to_notes?: boolean }) =>
    req<Record<string, any>>("/ai-teacher/coach/lesson/", { method: "POST", body: JSON.stringify(payload) }),
  coachGeneratePractice: (payload: { subject?: string; topic?: string; count?: number; language?: string; level?: string }) =>
    req<Record<string, any>>("/ai-teacher/coach/practice/generate/", { method: "POST", body: JSON.stringify(payload) }),
  coachAnswerPractice: (quizId: string, question_index: number, answer: string) =>
    req<Record<string, any>>(`/ai-teacher/coach/practice/${quizId}/answer/`, { method: "POST", body: JSON.stringify({ question_index, answer }) }),
  unifiedSearch: (q: string, type = "all") => req<Record<string, any>>(`/search/?q=${encodeURIComponent(q)}&type=${encodeURIComponent(type)}`),
  submitMockTest: (id: string, answers: Record<string, string>) => req<Record<string, any>>(`/mock-tests/attempts/${id}/submit/`, { method: "POST", body: JSON.stringify({ answers }) }),
  billingPlans: () => req<{ plans: Array<Record<string, any>> }>("/billing/plans/"),
  mySubscription: () => req<{ subscription: Record<string, any>; payment_history: Array<Record<string, any>> }>("/billing/my-subscription/"),
  createRazorpayOrder: (plan_slug: string) =>
    req<Record<string, any>>("/billing/razorpay/create-order/", { method: "POST", body: JSON.stringify({ plan_slug }) }),
  studyReminders: () => req<{ reminders: Array<Record<string, any>>; ai_tickets_remaining: number; plan_name: string }>("/notifications/study-reminders/"),
  requestPhoneOtp: (phone: string) =>
    req<Record<string, any>>("/accounts/phone/request-otp/", { method: "POST", body: JSON.stringify({ phone }) }),
  phoneInstantLogin: (phone: string, device_id: string, trusted_device_token: string) =>
    req<Record<string, any>>("/accounts/phone/instant-login/", { method: "POST", body: JSON.stringify({ phone, device_id, trusted_device_token }) }),
  googleLogin: (id_token: string) =>
    req<Record<string, any>>("/accounts/google/", { method: "POST", body: JSON.stringify({ id_token }) }),
  referralDashboard: () =>
    req<{ referral_code: string; wallet: { balance_inr: string; today_earned_inr: string } }>("/rewards/referral/dashboard/"),
};
