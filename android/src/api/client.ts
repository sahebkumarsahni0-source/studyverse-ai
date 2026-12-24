// Shared /api/v1/ client for Android (NEVER store provider secrets in mobile code)
// Android Emulator reaches host machine localhost:8000 via 10.0.2.2:8000.
export const API_BASE = "http://10.0.2.2:8000/api/v1";

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error: { code: string; message: string } | null;
}

async function req<T>(path: string, options: RequestInit = {}): Promise<ApiEnvelope<T>> {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  return res.json();
}

export const mobileApi = {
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
  mockTestTemplates: () => req<Record<string, any>>("/mock-tests/"),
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
  referralDashboard: () =>
    req<{ referral_code: string; wallet: { balance_inr: string; today_earned_inr: string } }>("/rewards/referral/dashboard/"),
};
