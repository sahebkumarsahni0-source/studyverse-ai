// Shared /api/v1/ client for Android (NEVER store provider secrets in mobile code)
// Connected to live STUDYVERSE AI Render production backend over HTTPS.
import { NativeModules } from "react-native";

export const API_ORIGIN = "https://studyverse-ai-1ynw.onrender.com";
export const API_BASE = `${API_ORIGIN}/api/v1`;

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error: { code: string; message: string } | null;
}

const AUTH_TOKEN_KEY = "sv_auth_token_v1";
const StudyVerseDevice = NativeModules?.StudyVerseDevice;

let csrfToken: string | null = null;
let authToken: string | null = null;

export async function initAuthToken(): Promise<string | null> {
  try {
    if (StudyVerseDevice?.getItem) {
      const saved = await StudyVerseDevice.getItem(AUTH_TOKEN_KEY);
      if (typeof saved === "string" && saved.trim()) {
        authToken = saved.trim();
        return authToken;
      }
    }
  } catch {
    // Ignore storage read errors cleanly
  }
  return authToken;
}

export async function saveAuthToken(token: string | null | undefined): Promise<void> {
  if (!token || typeof token !== "string") return;
  authToken = token.trim();
  try {
    if (StudyVerseDevice?.setItem) {
      await StudyVerseDevice.setItem(AUTH_TOKEN_KEY, authToken);
    }
  } catch {
    // Ignore storage write errors cleanly
  }
}

export async function clearAuthToken(): Promise<void> {
  authToken = null;
  try {
    if (StudyVerseDevice?.removeItem) {
      await StudyVerseDevice.removeItem(AUTH_TOKEN_KEY);
    }
  } catch {
    // Ignore storage clear errors cleanly
  }
}

export function getCachedAuthToken(): string | null {
  return authToken;
}

export async function getLocalPref(key: string): Promise<string | null> {
  try {
    if (StudyVerseDevice?.getItem) {
      const val = await StudyVerseDevice.getItem(key);
      return typeof val === "string" ? val : null;
    }
  } catch {
    // Ignore storage read errors
  }
  return null;
}

export async function setLocalPref(key: string, value: string): Promise<void> {
  try {
    if (StudyVerseDevice?.setItem) {
      await StudyVerseDevice.setItem(key, value);
    }
  } catch {
    // Ignore storage write errors
  }
}

export async function pickDoubtPhoto(
  source: "camera" | "gallery"
): Promise<{ base64: string; mimeType: string; width: number; height: number } | null> {
  try {
    if (StudyVerseDevice?.pickDoubtPhoto) {
      const res = await StudyVerseDevice.pickDoubtPhoto(source);
      if (res && typeof res.base64 === "string" && res.base64.length > 20) {
        return res;
      }
    }
  } catch {
    // Ignore picker cancel/errors
  }
  return null;
}

export async function showPhoneNotification(title: string, body: string, notifId = 1001): Promise<boolean> {
  try {
    if (StudyVerseDevice?.showNotification) {
      return Boolean(await StudyVerseDevice.showNotification(title, body, notifId));
    }
  } catch {
    // Ignore notification errors cleanly
  }
  return false;
}

export async function startVoiceInput(
  langTag = "en-IN",
  prompt = "Boliye — STUDYVERSE AI sun raha hai..."
): Promise<{ text: string; lang: string } | null> {
  try {
    if (StudyVerseDevice?.startVoiceInput) {
      const res = await StudyVerseDevice.startVoiceInput(langTag, prompt);
      if (res && typeof res.text === "string" && res.text.trim()) {
        return { text: res.text.trim(), lang: String(res.lang || langTag) };
      }
    }
  } catch {
    // Ignore voice cancel or unsupported device
  }
  return null;
}

export async function speakText(text: string, langTag = "hi-IN"): Promise<boolean> {
  try {
    if (StudyVerseDevice?.speakText && text.trim()) {
      return Boolean(await StudyVerseDevice.speakText(text, langTag));
    }
  } catch {
    // Ignore TTS errors cleanly
  }
  return false;
}

export async function stopSpeaking(): Promise<boolean> {
  try {
    if (StudyVerseDevice?.stopSpeaking) {
      return Boolean(await StudyVerseDevice.stopSpeaking());
    }
  } catch {
    // Ignore stop errors
  }
  return false;
}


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

  if (authToken) {
    headers["Authorization"] = `Bearer ${authToken}`;
  }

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
        const maybeToken = (parsed.data as any)?.auth_token;
        if (parsed.success && typeof maybeToken === "string" && maybeToken.length > 10) {
          saveAuthToken(maybeToken);
        }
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
  me: () => req<{ id: string; email: string; full_name: string; phone?: string; roles: string[]; auth_token?: string }>("/accounts/me/"),
  updateAccountProfile: (payload: { full_name?: string; phone?: string }) =>
    req<{ id: string; email: string; full_name: string; phone?: string; roles: string[]; auth_token?: string }>("/accounts/me/", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  login: (email: string, password: string) =>
    req<{ id: string; email: string; full_name: string; phone?: string; roles: string[]; auth_token?: string }>("/accounts/login/", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  register: (full_name: string, email: string, password: string) =>
    req<{ id: string; email: string; full_name: string; phone?: string; roles: string[]; auth_token?: string }>("/accounts/register/", {
      method: "POST",
      body: JSON.stringify({ full_name, email, password, preferred_language: "hi" }),
    }),
  logout: async () => {
    const res = await req<{ logged_out: boolean }>("/accounts/logout/", { method: "POST" });
    await clearAuthToken();
    return res;
  },
  homeBanners: () => req<{ banners: Array<{ id: string; title: string; subtitle?: string; image_url: string; cta_text?: string; target_screen?: string }> }>("/admin-center/banners/public/"),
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
  verifyPhoneOtp: (phone: string, otp: string, otp_session_token: string, device_id = "android-sv-v1") =>
    req<Record<string, any>>("/accounts/phone/verify-otp/", {
      method: "POST",
      body: JSON.stringify({ phone, otp, otp_session_token, device_id }),
    }),
  phoneInstantLogin: (phone: string, device_id: string, trusted_device_token: string) =>
    req<Record<string, any>>("/accounts/phone/instant-login/", { method: "POST", body: JSON.stringify({ phone, device_id, trusted_device_token }) }),
  googleLogin: (id_token: string) =>
    req<Record<string, any>>("/accounts/google/", { method: "POST", body: JSON.stringify({ id_token }) }),
  googleConfig: () =>
    req<{ enabled: boolean; browser_oauth_ready?: boolean; client_id?: string }>("/accounts/google/config/"),
  referralDashboard: () =>
    req<{ referral_code: string; wallet: { balance_inr: string; today_earned_inr: string } }>("/rewards/referral/dashboard/"),
  feeRefundStatus: () =>
    req<{
      total_paid_inr: string;
      mock_tests_completed: number;
      min_mock_tests_required: number;
      progress_percent: number;
      has_paid_subscription: boolean;
      rules: string[];
      my_claims: Array<Record<string, any>>;
      hall_of_fame: Array<Record<string, any>>;
    }>("/billing/fee-refund/status/"),
  submitFeeRefundClaim: (payload: {
    exam_name: string;
    exam_type: "competitive" | "board";
    roll_number: string;
    score_or_rank: string;
    upi_id: string;
    proof_url?: string;
    testimonial_quote?: string;
    testimonial_consent?: boolean;
  }) =>
    req<Record<string, any>>("/billing/fee-refund/claim/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  monthlyLiveCurrent: () => req<Record<string, any>>("/mock-tests/monthly-live/current/"),
  monthlyLiveRegister: (
    testId: string,
    payload: { full_name: string; phone: string; target_exam: string; state_district?: string }
  ) =>
    req<Record<string, any>>(`/mock-tests/monthly-live/${testId}/register/`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  monthlyLiveJoin: (testId: string) =>
    req<Record<string, any>>(`/mock-tests/monthly-live/${testId}/join/`, {
      method: "POST",
      body: "{}",
    }),
  monthlyLiveSubmit: (testId: string, answers: Record<string, string>) =>
    req<Record<string, any>>(`/mock-tests/monthly-live/${testId}/submit/`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    }),
  solvePhotoDoubt: (payload: {
    image_base64: string;
    question_text?: string;
    language?: string;
    subject?: string;
  }) =>
    req<Record<string, any>>("/ai-teacher/photo-doubt/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  offlineVaultList: (itemType?: string) =>
    req<{ items: Array<Record<string, any>>; count: number }>(
      `/offline/vault/${itemType ? `?item_type=${encodeURIComponent(itemType)}` : ""}`
    ),
  offlineVaultSave: (payload: {
    item_type: "note" | "doubt" | "wrong_mcq" | "pdf_bookmark";
    title: string;
    subject?: string;
    content_text: string;
    metadata?: Record<string, any>;
  }) =>
    req<{ item: Record<string, any> }>("/offline/vault/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  offlineVaultToggleMastered: (itemId: string) =>
    req<{ item: Record<string, any> }>(`/offline/vault/${itemId}/toggle-mastered/`, {
      method: "POST",
      body: "{}",
    }),
  offlineVaultDelete: (itemId: string) =>
    req<{ deleted: boolean }>(`/offline/vault/${itemId}/delete/`, {
      method: "POST",
      body: "{}",
    }),
  supportConfig: () =>
    req<{
      whatsapp_number: string;
      whatsapp_url: string;
      support_hours: string;
      response_sla: string;
      categories: Array<{ code: string; label: string }>;
    }>("/support/config/"),
  supportTickets: () =>
    req<{ tickets: Array<Record<string, any>> }>("/support/tickets/"),
  supportCreateTicket: (payload: { category: string; subject: string; message: string }) =>
    req<{ ticket: Record<string, any> }>("/support/tickets/", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  languagesList: () => req<{ languages: Array<Record<string, any>>; total: number }>("/localization/languages/"),
  skillsHub: () => req<Record<string, any>>("/ai-teacher/skills/hub/"),
  speakingPartner: (
    sentence: string,
    topic = "Daily Conversation",
    opts?: { scenario?: string; target_sentence?: string; preferred_language?: string }
  ) =>
    req<Record<string, any>>("/ai-teacher/skills/speaking-partner/", {
      method: "POST",
      body: JSON.stringify({
        sentence,
        topic,
        scenario: opts?.scenario || "",
        target_sentence: opts?.target_sentence || "",
        preferred_language: opts?.preferred_language || "hi",
      }),
    }),
  achievementsCenter: () => req<Record<string, any>>("/rewards/achievements/"),
  currentAffairsHub: (lang?: string) =>
    req<Record<string, any>>(`/current-affairs/hub/${lang ? `?language=${encodeURIComponent(lang)}` : ""}`),
  communityHub: () => req<Record<string, any>>("/community/hub/"),
  communityThreads: () => req<{ threads: Array<Record<string, any>> }>("/community/threads/"),
  communityCreateThread: (title: string, body: string) =>
    req<Record<string, any>>("/community/threads/", {
      method: "POST",
      body: JSON.stringify({ title, body }),
    }),
  leaderboardScopes: (scope: string) =>
    req<Record<string, any>>(`/analytics/leaderboard-scopes/?scope=${encodeURIComponent(scope)}`),
  importantQuestionsHub: (difficulty = "", qtype = "", source = "") =>
    req<Record<string, any>>(
      `/questions/important-hub/?difficulty=${encodeURIComponent(difficulty)}&qtype=${encodeURIComponent(qtype)}&source=${encodeURIComponent(source)}`
    ),
  plannerAutoReschedule: () =>
    req<Record<string, any>>("/study-planner/auto-reschedule/", {
      method: "POST",
      body: "{}",
    }),
};
