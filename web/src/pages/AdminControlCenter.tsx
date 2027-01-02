import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import {
  IconChart,
  IconCheck,
  IconCreditCard,
  IconDatabase,
  IconFileText,
  IconKey,
  IconSearch,
  IconSettings,
  IconShield,
  IconSparkles,
  IconTrophy,
  IconUsers,
} from "../components/Icons";
import { EmptyState, SectionHeader, StatCard } from "../components/UIPrimitives";

type AdminSection =
  | "overview"
  | "api_manager"
  | "ai_providers"
  | "knowledge_db"
  | "pdf_manager"
  | "live_search"
  | "users"
  | "exams"
  | "content"
  | "payments"
  | "all_india_hub"
  | "support_desk"
  | "current_affairs_admin"
  | "community_iq_admin"
  | "banners_contests"
  | "security"
  | "settings";

const ADMIN_NAV: Array<{ id: AdminSection; label: string; icon: React.ReactNode }> = [
  { id: "overview", label: "Dashboard Analytics", icon: <IconChart size={16} /> },
  { id: "api_manager", label: "Centralized API Manager", icon: <IconKey size={16} /> },
  { id: "ai_providers", label: "AI Provider Manager", icon: <IconSparkles size={16} /> },
  { id: "knowledge_db", label: "Knowledge DB Manager", icon: <IconDatabase size={16} /> },
  { id: "pdf_manager", label: "PDF Library (Class 1–12 & Exams)", icon: <IconFileText size={16} /> },
  { id: "live_search", label: "Live Search & Sources", icon: <IconSearch size={16} /> },
  { id: "users", label: "User Management", icon: <IconUsers size={16} /> },
  { id: "exams", label: "Classes, Boards & Exams", icon: <IconTrophy size={16} /> },
  { id: "content", label: "Content Verification", icon: <IconCheck size={16} /> },
  { id: "payments", label: "Payments & Payouts", icon: <IconCreditCard size={16} /> },
  { id: "all_india_hub", label: "All-India Upgrade Hub", icon: <IconSparkles size={16} /> },
  { id: "support_desk", label: "Student Support Desk", icon: <IconUsers size={16} /> },
  { id: "current_affairs_admin", label: "Current Affairs & Alerts", icon: <IconFileText size={16} /> },
  { id: "community_iq_admin", label: "Community & Important Qs", icon: <IconDatabase size={16} /> },
  { id: "banners_contests", label: "Banners, Live Tests & Fee-Back", icon: <IconTrophy size={16} /> },
  { id: "security", label: "Security & Audit Logs", icon: <IconShield size={16} /> },
  { id: "settings", label: "System Settings", icon: <IconSettings size={16} /> },
];


const SUBJECT_PRESETS = [
  "All Subjects", "Mathematics", "Science", "Physics", "Chemistry", "Biology",
  "Hindi", "English", "Social Science", "History", "Geography", "Indian Polity",
  "Economy", "Bihar Special GK", "General Studies & GK", "Reasoning & Mental Ability",
  "Computer & IT", "Current Affairs", "Child Development & Pedagogy", "Sanskrit", "Commerce & Accounts",
];

const OFFICIAL_SOURCES_PRESETS: Array<{ name: string; url: string }> = [
  { name: "PIB / Official Govt Portal", url: "https://www.india.gov.in/" },
  { name: "UPSC Official", url: "https://www.upsc.gov.in/" },
  { name: "BPSC Official", url: "https://www.bpsc.bih.nic.in/" },
  { name: "SSC Official", url: "https://ssc.gov.in/" },
  { name: "Railway RRB", url: "https://www.rrbcdg.gov.in/" },
  { name: "NTA (NEET / JEE / CUET)", url: "https://www.nta.ac.in/" },
  { name: "CBSE Board", url: "https://www.cbse.gov.in/" },
  { name: "Bihar Board (BSEB)", url: "https://secondary.biharboardonline.com/" },
  { name: "UP Board (UPMSP)", url: "https://upmsp.edu.in/" },
  { name: "IBPS / Banking", url: "https://www.ibps.in/" },
];

const ALL_INDIA_LANG_OPTIONS = [
  { code: "hi", label: "Hindi (हिन्दी)" },
  { code: "en", label: "English" },
  { code: "bn", label: "Bengali (বাংলা)" },
  { code: "ta", label: "Tamil (தமிழ்)" },
  { code: "te", label: "Telugu (తెలుగు)" },
  { code: "mr", label: "Marathi (मराठी)" },
  { code: "gu", label: "Gujarati (ગુજરાતી)" },
  { code: "kn", label: "Kannada (ಕನ್ನಡ)" },
  { code: "ml", label: "Malayalam (മലയാളം)" },
  { code: "pa", label: "Punjabi (ਪੰਜਾਬੀ)" },
  { code: "or", label: "Odia (ଓଡ଼ିଆ)" },
  { code: "ur", label: "Urdu (اردو)" },
];

const EXAM_CATEGORY_PRESETS = [
  { slug: "school-classes-1-5", label: "Primary School (Class 1–5)" },
  { slug: "school-classes-6-8", label: "Middle School (Class 6–8)" },
  { slug: "board-class-9-10", label: "Class 9th & 10th Board Exams" },
  { slug: "board-class-11-12", label: "Class 11th & 12th Board Exams" },
  { slug: "upsc-state-pcs", label: "UPSC & State PCS (BPSC, UPPSC)" },
  { slug: "ssc-railway", label: "SSC & Railway Exams" },
  { slug: "banking-insurance", label: "Banking & Insurance (IBPS/SBI/RBI)" },
  { slug: "medical-engineering", label: "NEET UG, JEE Main & CUET" },
  { slug: "teaching-exams", label: "Teaching Exams (CTET/STET/BPSC TRE)" },
  { slug: "police-defence", label: "Police & Defence (NDA/Agniveer)" },
];

const BOARD_AUTHORITY_PRESETS = [
  { code: "CBSE", label: "CBSE (Central Board)" },
  { code: "BSEB", label: "BSEB (Bihar Board)" },
  { code: "UPMSP", label: "UPMSP (UP Board)" },
  { code: "CISCE", label: "CISCE (ICSE/ISC)" },
  { code: "STATE_BOARDS", label: "All-India State Boards" },
  { code: "UPSC", label: "UPSC" },
  { code: "BPSC", label: "BPSC (Bihar PSC)" },
  { code: "SSC", label: "SSC" },
  { code: "RRB", label: "RRB (Railway)" },
  { code: "IBPS", label: "IBPS (Banking)" },
  { code: "NTA", label: "NTA (NEET/JEE/CUET)" },
  { code: "POLICE_DEF", label: "Police & Defence Boards" },
];

const BANNER_TARGET_SCREENS = [
  { value: "Home", label: "Home Dashboard" },
  { value: "AI Teacher", label: "AI Teacher & Photo Doubt" },
  { value: "Mock Tests", label: "CBT Mock Tests" },
  { value: "PDF Library", label: "PDF Library (Class 1–12 & Exams)" },
  { value: "Current Affairs", label: "Current Affairs & Exam Alerts" },
  { value: "Important Questions", label: "AI Important Questions Hub" },
  { value: "Community", label: "Student Community" },
  { value: "Achievements", label: "Achievements & Certificates" },
  { value: "Refer & Earn", label: "Refer & Earn Wallet" },
  { value: "Subscription", label: "Plans & Subscription" },
];

const fmtLabel = (k: string) => k.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
const fmtVal = (v: unknown): string => {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v === "boolean") return v ? "Yes" : "No";
  if (typeof v === "number") return String(v);
  if (typeof v === "string") return v.replace(/_/g, " ");
  if (Array.isArray(v)) return v.length ? v.map((x) => (typeof x === "object" && x ? String((x as Record<string, unknown>).name || (x as Record<string, unknown>).slug || (x as Record<string, unknown>).title || "—") : String(x))).join(", ") : "None";
  return Object.entries(v as Record<string, unknown>).length
    ? Object.entries(v as Record<string, unknown>).map(([sk, sv]) => `${fmtLabel(sk)}: ${fmtVal(sv)}`).join(" · ")
    : "None";
};

const TelemetryGrid: React.FC<{ data: Record<string, unknown>; emptyMessage: string }> = ({ data, emptyMessage }) => {
  const entries = Object.entries(data || {});
  if (!entries.length) {
    return <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>{emptyMessage}</p>;
  }
  return (
    <div className="sv-grid-3" style={{ gap: 10 }}>
      {entries.map(([k, v]) => (
        <div key={k} className="sv-card-subtle" style={{ padding: 12 }}>
          <div style={{ fontSize: 11, color: "var(--sv-text-muted)", marginBottom: 4 }}>{fmtLabel(k)}</div>
          <div style={{ fontSize: 13.5, fontWeight: 600, overflowWrap: "anywhere" }}>{fmtVal(v)}</div>
        </div>
      ))}
    </div>
  );
};

export const AdminControlCenter: React.FC = () => {
  const [section, setSection] = useState<AdminSection>("overview");
  const [overview, setOverview] = useState<Record<string, unknown>>({});
  const [kb, setKb] = useState<Record<string, unknown>>({});
  const [sources, setSources] = useState<Array<Record<string, unknown>>>([]);
  const [docs, setDocs] = useState<Array<Record<string, unknown>>>([]);
  const [pdfQuestions, setPdfQuestions] = useState<Array<Record<string, any>>>([]);
  const [pdfFolders, setPdfFolders] = useState<Array<Record<string, any>>>([]);
  const [pdfResources, setPdfResources] = useState<Array<Record<string, any>>>([]);
  const [selectedPdfClass, setSelectedPdfClass] = useState("Class 10");
  const [selectedPdfExam, setSelectedPdfExam] = useState("");
  const [newPdfForm, setNewPdfForm] = useState({
    title: "",
    class_or_level: "Class 10",
    exam_slug: "bihar-board",
    exam_name: "Bihar Board (BSEB)",
    subject_name: "Mathematics",
    pdf_url: "",
  });
  const [pdfFolderMsg, setPdfFolderMsg] = useState("");
  const [feeRefundClaims, setFeeRefundClaims] = useState<Array<Record<string, any>>>([]);
  const [monthlyLiveTitle, setMonthlyLiveTitle] = useState("Monthly All-India Live Mega Prize Test");
  const [monthlyLivePrize1, setMonthlyLivePrize1] = useState("50000");
  const [monthlyLiveMsg, setMonthlyLiveMsg] = useState("");
  const [providers, setProviders] = useState<Array<{ slug: string; name: string; category?: string; adapter_implemented?: boolean }>>([]);
  const [integrations, setIntegrations] = useState<Array<Record<string, any>>>([]);
  const [health, setHealth] = useState<Record<string, any>>({});
  const [examRows, setExamRows] = useState<Array<Record<string, any>>>([]);
  const [selectedExamForSyllabus, setSelectedExamForSyllabus] = useState("");
  const [syllabusVersions, setSyllabusVersions] = useState<Array<Record<string, any>>>([]);
  const [newExam, setNewExam] = useState({ name: "", slug: "", category_slug: "", authority_code: "" });
  const [verificationRows, setVerificationRows] = useState<Array<Record<string, any>>>([]);
  const [adminLoadError, setAdminLoadError] = useState("");
  const [aiUsage, setAiUsage] = useState<Record<string, any>>({});
  const [providerQuotas, setProviderQuotas] = useState<Array<Record<string, any>>>([]);
  const [quotaDrafts, setQuotaDrafts] = useState<Record<string, { enabled: boolean; daily: number; minute: number; freeTierVerified: boolean }>>({});
  const [integrationActionMsg, setIntegrationActionMsg] = useState("");
  const [integrationActionBusy, setIntegrationActionBusy] = useState<string | null>(null);
  const [adminUsers, setAdminUsers] = useState<Array<Record<string, any>>>([]);
  const [adminKnowledgeItems, setAdminKnowledgeItems] = useState<Array<Record<string, any>>>([]);
  const [knowledgeDrafts, setKnowledgeDrafts] = useState<Record<string, { title: string; question_text: string; explanation: string }>>({});
  const [knowledgeTitle, setKnowledgeTitle] = useState("");
  const [knowledgeQuestion, setKnowledgeQuestion] = useState("");
  const [knowledgeExplanation, setKnowledgeExplanation] = useState("");
  const [paymentOrders, setPaymentOrders] = useState<Array<Record<string, any>>>([]);
  const [featureFlags, setFeatureFlags] = useState<Array<Record<string, any>>>([]);
  const [userStateDrafts, setUserStateDrafts] = useState<Record<string, string>>({});
  const [adminMutationMsg, setAdminMutationMsg] = useState("");

  // Save API Key Form
  const [providerSlug, setProviderSlug] = useState("google-gemini");
  const [displayName, setDisplayName] = useState("Gemini Primary");
  const [apiKey, setApiKey] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [saveMsg, setSaveMsg] = useState<{ type: "success" | "warn" | "error"; text: string } | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    Promise.allSettled([
      api.adminOverview(),
      api.knowledgeOverview(),
      api.ingestionSources(),
      api.pdfDocuments(),
      api.get<{ questions: Array<Record<string, any>> }>("/api/v1/pdf/admin/extracted-questions/"),
      api.get<{ providers: Array<{ slug: string; name: string; category?: string; adapter_implemented?: boolean }> }>("/api/v1/integrations/providers/"),
      api.get<{ integrations: Array<Record<string, any>> }>("/api/v1/integrations/"),
      api.get<Record<string, any>>("/api/v1/ai-core/usage-summary/"),
      api.get<Record<string, any>>("/api/v1/ai-core/quotas/"),
    ]).then(([ov, k, src, pdf, pdfq, prv, cfg, usage, quotas]) => {
      if (ov.status === "fulfilled" && ov.value.success) setOverview(ov.value.data || {});
      if (k.status === "fulfilled" && k.value.success) setKb(k.value.data || {});
      if (src.status === "fulfilled" && src.value.success) setSources(src.value.data?.sources || []);
      if (pdf.status === "fulfilled" && pdf.value.success) setDocs(pdf.value.data?.documents || []);
      if (pdfq.status === "fulfilled" && pdfq.value.success) setPdfQuestions(pdfq.value.data?.questions || []);
      if (prv.status === "fulfilled" && prv.value.success) {
        const registry = prv.value.data?.providers || [];
        setProviders(registry);
        if (registry.length && !registry.some((p) => p.slug === providerSlug)) setProviderSlug(registry[0].slug);
      }
      if (cfg.status === "fulfilled" && cfg.value.success) setIntegrations(cfg.value.data?.integrations || []);
      if (usage.status === "fulfilled" && usage.value.success) setAiUsage(usage.value.data || {});
      if (quotas.status === "fulfilled" && quotas.value.success) {
        const rows = quotas.value.data?.quotas || [];
        setProviderQuotas(rows);
        setQuotaDrafts(Object.fromEntries(rows.map((q:Record<string, any>) => [q.provider_slug, { enabled: Boolean(q.is_enabled), daily: Number(q.daily_limit || 100), minute: Number(q.minute_limit || 10), freeTierVerified: Boolean(q.is_free_tier_only && !q.is_paid_provider) }])));
      }
    });
  }, []);

  useEffect(() => {
    setAdminLoadError("");
    if (section === "overview" || section === "security") {
      api.get<Record<string, any>>("/api/v1/analytics/admin/health/").then(r => {
        if (r.success) setHealth(r.data || {});
        else setAdminLoadError(r.error?.message || "Admin health access denied or unavailable.");
      }).catch(() => setAdminLoadError("Admin health endpoint unavailable."));
    }
    if (section === "exams") {
      api.get<Record<string, any>>("/api/v1/exam-intelligence/exams/").then(r => {
        if (r.success) setExamRows(r.data.exams || []);
        else setAdminLoadError(r.error?.message || "Exam list unavailable.");
      }).catch(() => setAdminLoadError("Exam intelligence API unavailable."));
    }
    if (section === "content") {
      api.get<Record<string, any>>("/api/v1/exam-intelligence/admin/verification-queue/").then(r => {
        if (r.success) setVerificationRows(r.data.queue || r.data.questions || r.data.items || []);
        else setAdminLoadError(r.error?.message || "Verification queue unavailable.");
      }).catch(() => setAdminLoadError("Verification queue API unavailable."));
    }
    if (section === "knowledge_db") api.get<Record<string, any>>("/api/v1/knowledge/admin/items/").then(r => { if (r.success) { const items = r.data.items || []; setAdminKnowledgeItems(items); setKnowledgeDrafts(Object.fromEntries(items.map((item:Record<string, any>) => [String(item.id), { title: String(item.title || ""), question_text: String(item.question_text || ""), explanation: String(item.explanation || "") }]))); } else setAdminLoadError(r.error?.message || "Knowledge database unavailable."); }).catch(() => setAdminLoadError("Knowledge database API unavailable."));
    if (section === "users") api.get<Record<string, any>>("/api/v1/admin-center/users/").then(r => { if (r.success) setAdminUsers(r.data.users || []); else setAdminLoadError(r.error?.message || "User directory unavailable."); }).catch(() => setAdminLoadError("User management API unavailable."));
    if (section === "payments") api.get<Record<string, any>>("/api/v1/admin-center/payments/").then(r => { if (r.success) setPaymentOrders(r.data.orders || []); else setAdminLoadError(r.error?.message || "Payment ledger unavailable."); }).catch(() => setAdminLoadError("Payment management API unavailable."));
    if (section === "settings") api.get<Record<string, any>>("/api/v1/admin-center/feature-flags/").then(r => { if (r.success) setFeatureFlags(r.data.flags || []); else setAdminLoadError(r.error?.message || "Feature flags unavailable."); }).catch(() => setAdminLoadError("Feature flag API unavailable."));
    if (section === "support_desk") { void loadSupportTickets(); void loadSupportConfig(); }
    if (section === "all_india_hub") void loadAllIndiaSummary();
    if (section === "current_affairs_admin") void loadAdminCurrentAffairs();
    if (section === "community_iq_admin") { void loadAdminCommunity(); void loadAdminImportantQs(); }
    if (section === "pdf_manager") { void loadPdfFolders(selectedPdfClass, selectedPdfExam); }
    if (section === "banners_contests") { void loadHomeBanners(); void loadFeeRefundClaims(); }
  }, [section]);

  const createKnowledgeItem = async (e: React.FormEvent) => {
    e.preventDefault(); setAdminMutationMsg("");
    const result = await api.post<Record<string, any>>("/api/v1/knowledge/admin/items/", {
      title: knowledgeTitle.trim(), question_text: knowledgeQuestion.trim(), explanation: knowledgeExplanation.trim(),
      content_origin: "ai_generated", verification_status: "draft", language: "hi",
    });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Knowledge item could not be saved."); return; }
    setKnowledgeTitle(""); setKnowledgeQuestion(""); setKnowledgeExplanation("");
    const refreshed = await api.get<Record<string, any>>("/api/v1/knowledge/admin/items/");
    if (refreshed.success) { const items = refreshed.data.items || []; setAdminKnowledgeItems(items); setKnowledgeDrafts(Object.fromEntries(items.map((item:Record<string, any>) => [String(item.id), { title: String(item.title || ""), question_text: String(item.question_text || ""), explanation: String(item.explanation || "") }]))); }
    setAdminMutationMsg("Draft saved in the knowledge database. It is not published or presented as verified.");
  };
  const saveKnowledgeItem = async (itemId: string) => {
    const draft = knowledgeDrafts[itemId]; if (!draft) return;
    const result = await api.patch<Record<string, any>>(`/api/v1/knowledge/admin/items/${itemId}/`, { ...draft, change_reason: "Admin content correction" });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Knowledge record update failed."); return; }
    setAdminMutationMsg("Knowledge record updated, versioned and queued for re-indexing.");
    const refreshed = await api.get<Record<string, any>>("/api/v1/knowledge/admin/items/");
    if (refreshed.success) setAdminKnowledgeItems(refreshed.data.items || []);
  };

  const verifyQuestion = async (question: Record<string, any>, status: "verified" | "rejected") => {
    setAdminMutationMsg("");
    const result = await api.post<Record<string, any>>(`/api/v1/exam-intelligence/admin/questions/${String(question.id)}/verify/`, {
      target_status: status,
      official_paper_ref: String(question.pyq_source?.official_paper_ref || ""),
      promote_to_verified_pyq: false,
    });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Question verification failed."); return; }
    setVerificationRows((rows) => rows.filter((q) => q.id !== question.id));
    setAdminMutationMsg(`Question status changed to ${status}.`);
  };

  const saveProviderQuota = async (providerSlugValue: string) => {
    const draft = quotaDrafts[providerSlugValue] || { enabled: false, daily: 100, minute: 10 };
    const result = await api.post<Record<string, any>>("/api/v1/ai-core/quotas/", {
      provider_slug: providerSlugValue, is_enabled: Boolean(draft.enabled && draft.freeTierVerified),
      is_paid_provider: !draft.freeTierVerified, is_free_tier_only: Boolean(draft.freeTierVerified), allow_paid_auto_enable: false,
      daily_request_limit: Math.max(1, Math.min(100000, Math.floor(draft.daily))),
      minute_request_limit: Math.max(1, Math.min(1000, Math.floor(draft.minute))),
    });
    if (!result.success) { setIntegrationActionMsg(result.error?.message || "Quota update failed."); return; }
    setProviderQuotas((rows) => [...rows.filter((q) => q.provider_slug !== providerSlugValue), result.data]);
    setIntegrationActionMsg(`Free-tier quota saved for ${providerSlugValue}. Paid auto-fallback remains locked.`);
  };

  const loadPdfFolders = async (cls = selectedPdfClass, exam = selectedPdfExam) => {
    const q = new URLSearchParams();
    if (cls) q.set("class_or_level", cls);
    if (exam) q.set("exam_slug", exam);
    const res = await api.get<{ folders: Array<Record<string, any>>; resources: Array<Record<string, any>> }>(
      `/api/v1/pdf/admin/library-folders/?${q.toString()}`
    );
    if (res.success && res.data) {
      setPdfFolders(res.data.folders || []);
      setPdfResources(res.data.resources || []);
    }
  };

  const addClassPdfResource = async (e: React.FormEvent) => {
    e.preventDefault();
    setPdfFolderMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/pdf/admin/library-resources/", newPdfForm);
    if (res.success) {
      setPdfFolderMsg(`Saved into ${newPdfForm.class_or_level} (${newPdfForm.exam_name}) folder!`);
      setNewPdfForm((prev) => ({ ...prev, title: "", pdf_url: "" }));
      void loadPdfFolders(newPdfForm.class_or_level, "");
    } else {
      setPdfFolderMsg(res.error?.message || "Failed to add PDF.");
    }
  };

  const deletePdfResource = async (id: string) => {
    const res = await api.post<Record<string, any>>(`/api/v1/pdf/admin/library-resources/${id}/`, { action: "delete" });
    if (res.success) void loadPdfFolders(selectedPdfClass, selectedPdfExam);
  };

  const loadFeeRefundClaims = async () => {
    const res = await api.get<{ claims: Array<Record<string, any>> }>("/api/v1/billing/admin/fee-refund/claims/");
    if (res.success && res.data) setFeeRefundClaims(res.data.claims || []);
  };

  const reviewFeeRefundClaim = async (claimId: string, status: "approved" | "paid" | "rejected") => {
    const res = await api.post<Record<string, any>>(`/api/v1/billing/admin/fee-refund/claims/${claimId}/review/`, {
      status,
      admin_note: status === "paid" ? "Verified & Refunded via Admin Panel" : `Marked ${status} by Admin`,
    });
    if (res.success) void loadFeeRefundClaims();
  };

  const [supportTickets, setSupportTickets] = useState<Array<Record<string, any>>>([]);
  const [supportReplyDrafts, setSupportReplyDrafts] = useState<Record<string, string>>({});
  const [supportAdminMsg, setSupportAdminMsg] = useState("");
  const [supportWhatsappNumber, setSupportWhatsappNumber] = useState("");
  const [supportHours, setSupportHours] = useState("9:00 AM - 9:00 PM IST (Daily)");
  const [supportSla, setSupportSla] = useState("Usually replies within 15 minutes on WhatsApp");
  const [supportCfgSource, setSupportCfgSource] = useState("");
  const [supportCfgSaving, setSupportCfgSaving] = useState(false);
  const [supportCfgMsg, setSupportCfgMsg] = useState("");
  const [allIndiaSummary, setAllIndiaSummary] = useState<Record<string, any> | null>(null);
  const [seedingCatalog, setSeedingCatalog] = useState(false);
  const [seedCatalogMsg, setSeedCatalogMsg] = useState("");
  const [homeBanners, setHomeBanners] = useState<Array<Record<string, any>>>([]);
  const [bannerForm, setBannerForm] = useState({ title: "", subtitle: "", image_url: "", target_screen: "Home" });
  const [bannerMsg, setBannerMsg] = useState("");
  const [uploadingPdf, setUploadingPdf] = useState(false);
  const [uploadingBannerImg, setUploadingBannerImg] = useState(false);
  const [autopilotRunning, setAutopilotRunning] = useState(false);
  const [autopilotMode, setAutopilotMode] = useState<"auto" | "draft">("auto");
  const [autopilotNotify, setAutopilotNotify] = useState(true);
  const [autopilotResult, setAutopilotResult] = useState<Record<string, any> | null>(null);
  const [backupBusy, setBackupBusy] = useState(false);
  const [backupMsg, setBackupMsg] = useState("");

  const runAiExamAutopilot = async () => {
    setAutopilotRunning(true);
    setCaMsg("AI Auto-Pilot official govt portals (PIB, UPSC, BPSC, SSC, NTA, CBSE) check kar raha hai...");
    try {
      const res = await api.post<Record<string, any>>("/api/v1/admin-center/all-india/ai-autopilot-run/", {
        auto_publish: autopilotMode === "auto",
        notify_students: autopilotNotify,
      });
      if (res.success && res.data) {
        setAutopilotResult(res.data);
        setCaMsg(
          `AI Auto-Pilot Complete: ${res.data.sources_checked ?? 0} portals checked, ${res.data.new_articles_added ?? 0} new notices added, ${res.data.student_notifications_sent ?? 0} student alerts sent!`
        );
        void loadAdminCurrentAffairs();
      } else {
        setCaMsg(res.error?.message || "AI Auto-Pilot sync failed.");
      }
    } finally {
      setAutopilotRunning(false);
    }
  };

  const downloadFullBackup = async () => {
    setBackupBusy(true);
    setBackupMsg("");
    try {
      const res = await api.get<Record<string, any>>("/api/v1/admin-center/all-india/backup-export/");
      if (!res.success || !res.data) {
        setBackupMsg(res.error?.message || "Backup download failed.");
        return;
      }
      const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `studyverse_backup_${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      const c = res.data.counts || {};
      setBackupMsg(`Backup downloaded! PDFs: ${c.pdfs ?? 0}, Notices: ${c.current_affairs ?? 0}, Banners: ${c.banners ?? 0}, Questions: ${c.important_questions ?? 0}`);
    } finally {
      setBackupBusy(false);
    }
  };

  const restoreBackupFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBackupBusy(true);
    setBackupMsg("Backup file restore ho rahi hai...");
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const res = await api.post<Record<string, any>>("/api/v1/admin-center/all-india/backup-restore/", { backup: parsed });
      if (res.success && res.data?.restored) {
        const r = res.data.restored;
        setBackupMsg(`Backup Restored! PDFs: +${r.pdfs ?? 0}, Notices: +${r.current_affairs ?? 0}, Banners: +${r.banners ?? 0}, Questions: +${r.important_questions ?? 0}`);
        void loadAllIndiaSummary();
      } else {
        setBackupMsg(res.error?.message || "Restore failed.");
      }
    } catch {
      setBackupMsg("Invalid JSON backup file.");
    } finally {
      setBackupBusy(false);
      e.target.value = "";
    }
  };

  const handlePdfFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadingPdf(true);
    setPdfFolderMsg("PDF file upload ho rahi hai...");
    try {
      const res = await api.uploadFile<{ url: string; original_name: string }>("/api/v1/admin-center/upload-media/", file);
      if (res.success && res.data?.url) {
        setNewPdfForm((v) => ({
          ...v,
          pdf_url: res.data.url,
          title: v.title || file.name.replace(/\.pdf$/i, ""),
        }));
        setPdfFolderMsg(`PDF uploaded (${file.name})! Ab 'Save PDF' dabao.`);
      } else {
        setPdfFolderMsg(res.error?.message || "PDF upload failed.");
      }
    } finally {
      setUploadingPdf(false);
      e.target.value = "";
    }
  };

  const handleBannerImgUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadingBannerImg(true);
    setBannerMsg("Banner image upload ho rahi hai...");
    try {
      const res = await api.uploadFile<{ url: string; original_name: string }>("/api/v1/admin-center/upload-media/", file);
      if (res.success && res.data?.url) {
        setBannerForm((b) => ({ ...b, image_url: res.data.url }));
        setBannerMsg(`Image uploaded (${file.name})! Ab 'Publish Home Banner' dabao.`);
      } else {
        setBannerMsg(res.error?.message || "Image upload failed.");
      }
    } finally {
      setUploadingBannerImg(false);
      e.target.value = "";
    }
  };

  const seedFullAllIndiaCatalog = async () => {
    setSeedingCatalog(true);
    setSeedCatalogMsg("");
    try {
      const res = await api.post<Record<string, any>>("/api/v1/admin-center/all-india/seed-catalog/", {});
      if (res.success) {
        const t = res.data?.totals || {};
        setSeedCatalogMsg(`All-India Catalog Live! Categories: ${t.categories ?? 0}, Exams/Classes: ${t.exams ?? 0}, Subjects: ${t.subjects ?? 0}, Topics: ${t.topics ?? 0}, Official Govt PDFs: ${t.official_pdfs ?? 0}`);
        void loadAllIndiaSummary();
        api.get<Record<string, any>>("/api/v1/exam-intelligence/exams/").then((r) => { if (r.success) setExamRows(r.data.exams || []); });
      } else {
        setSeedCatalogMsg(res.error?.message || "Catalog seed failed.");
      }
    } finally {
      setSeedingCatalog(false);
    }
  };

  const loadHomeBanners = async () => {
    const res = await api.get<{ banners: Array<Record<string, any>> }>("/api/v1/admin-center/banners/");
    if (res.success) setHomeBanners(res.data?.banners || []);
  };

  const addHomeBanner = async (e: React.FormEvent) => {
    e.preventDefault();
    setBannerMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/admin-center/banners/", bannerForm);
    if (!res.success) { setBannerMsg(res.error?.message || "Banner could not be added."); return; }
    setBannerForm({ title: "", subtitle: "", image_url: "", target_screen: "Home" });
    setBannerMsg("Home Banner published live to Student App.");
    void loadHomeBanners();
  };

  const deleteHomeBanner = async (id: string) => {
    const res = await api.delete<Record<string, any>>(`/api/v1/admin-center/banners/${id}/`);
    setBannerMsg(res.success ? "Banner deleted." : (res.error?.message || "Delete failed."));
    void loadHomeBanners();
  };
  const [caArticles, setCaArticles] = useState<Array<Record<string, any>>>([]);
  const [caMsg, setCaMsg] = useState("");
  const [caForm, setCaForm] = useState({ title: "", summary: "", language: "hi", primary_source_name: "PIB / Official Govt Portal", primary_source_url: "https://www.india.gov.in/" });
  const [communityThreads, setCommunityThreads] = useState<Array<Record<string, any>>>([]);
  const [importantQs, setImportantQs] = useState<Array<Record<string, any>>>([]);
  const [commIqMsg, setCommIqMsg] = useState("");
  const [iqForm, setIqForm] = useState({ prompt_text: "", prompt_text_hi: "", difficulty: "medium", question_type: "mcq", option_a: "", option_b: "", option_c: "", option_d: "", correct_option_key: "A", explanation: "", explanation_hi: "" });

  const loadAllIndiaSummary = async () => {
    const res = await api.get<Record<string, any>>("/api/v1/admin-center/all-india/summary/");
    if (res.success) setAllIndiaSummary(res.data || null);
    else setAdminLoadError(res.error?.message || "All-India summary unavailable.");
  };

  const loadAdminCurrentAffairs = async () => {
    const res = await api.get<{ articles: Array<Record<string, any>> }>("/api/v1/admin-center/all-india/current-affairs/");
    if (res.success) setCaArticles(res.data?.articles || []);
    else setCaMsg(res.error?.message || "Could not load current affairs.");
  };

  const createCurrentAffairs = async (e: React.FormEvent) => {
    e.preventDefault();
    setCaMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/admin-center/all-india/current-affairs/", { ...caForm, is_published: true });
    if (!res.success) { setCaMsg(res.error?.message || "Failed to publish article."); return; }
    setCaForm({ title: "", summary: "", language: "hi", primary_source_name: "PIB / Official Govt Portal", primary_source_url: "https://www.india.gov.in/" });
    setCaMsg("Current Affairs / Exam Update published live.");
    void loadAdminCurrentAffairs();
  };

  const actionCurrentAffairs = async (id: string, action: "toggle_publish" | "delete") => {
    const res = await api.post<Record<string, any>>(`/api/v1/admin-center/all-india/current-affairs/${id}/action/`, { action });
    setCaMsg(res.success ? (action === "delete" ? "Article deleted." : "Publish status updated.") : (res.error?.message || "Action failed."));
    void loadAdminCurrentAffairs();
  };

  const loadAdminCommunity = async () => {
    const res = await api.get<{ threads: Array<Record<string, any>> }>("/api/v1/admin-center/all-india/community/");
    if (res.success) setCommunityThreads(res.data?.threads || []);
  };

  const actionCommunityThread = async (id: string, action: "toggle_hide" | "toggle_resolve" | "delete") => {
    const res = await api.post<Record<string, any>>(`/api/v1/admin-center/all-india/community/${id}/action/`, { action });
    setCommIqMsg(res.success ? `Community thread updated (${action}).` : (res.error?.message || "Action failed."));
    void loadAdminCommunity();
  };

  const loadAdminImportantQs = async () => {
    const res = await api.get<{ questions: Array<Record<string, any>> }>("/api/v1/admin-center/all-india/important-questions/");
    if (res.success) setImportantQs(res.data?.questions || []);
  };

  const createImportantQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    setCommIqMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/admin-center/all-india/important-questions/", iqForm);
    if (!res.success) { setCommIqMsg(res.error?.message || "Could not add important question."); return; }
    setIqForm({ prompt_text: "", prompt_text_hi: "", difficulty: "medium", question_type: "mcq", option_a: "", option_b: "", option_c: "", option_d: "", correct_option_key: "A", explanation: "", explanation_hi: "" });
    setCommIqMsg("Bilingual Important Question published to AI Important Questions Hub.");
    void loadAdminImportantQs();
  };

  const loadSupportConfig = async () => {
    const res = await api.get<Record<string, any>>("/api/v1/support/admin/config/");
    if (res.success && res.data) {
      setSupportWhatsappNumber(String(res.data.whatsapp_number || ""));
      setSupportHours(String(res.data.support_hours || "9:00 AM - 9:00 PM IST (Daily)"));
      setSupportSla(String(res.data.response_sla || "Usually replies within 15 minutes on WhatsApp"));
      setSupportCfgSource(String(res.data.source || ""));
    }
  };

  const saveSupportConfig = async (e: React.FormEvent) => {
    e.preventDefault();
    setSupportCfgSaving(true);
    setSupportCfgMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/support/admin/config/", {
      whatsapp_number: supportWhatsappNumber,
      support_hours: supportHours,
      response_sla: supportSla,
    });
    setSupportCfgSaving(false);
    if (res.success && res.data) {
      setSupportWhatsappNumber(String(res.data.whatsapp_number || supportWhatsappNumber));
      setSupportHours(String(res.data.support_hours || supportHours));
      setSupportSla(String(res.data.response_sla || supportSla));
      setSupportCfgSource("admin_panel");
      setSupportCfgMsg(String(res.data.message || "WhatsApp Support number updated live!"));
    } else {
      setSupportCfgMsg(res.error?.message || "Failed to update WhatsApp support number.");
    }
  };

  const loadSupportTickets = async () => {
    const res = await api.get<{ tickets: Array<Record<string, any>> }>("/api/v1/support/admin/tickets/");
    if (res.success && res.data) setSupportTickets(res.data.tickets || []);
  };

  const replySupportTicket = async (ticketId: string, status: "in_progress" | "resolved") => {
    const reply = (supportReplyDrafts[ticketId] || "").trim();
    if (!reply) { setSupportAdminMsg("Please type a reply message first."); return; }
    setSupportAdminMsg("");
    const res = await api.post<Record<string, any>>(`/api/v1/support/admin/tickets/${ticketId}/reply/`, { reply, status });
    if (res.success) {
      setSupportReplyDrafts((d) => ({ ...d, [ticketId]: "" }));
      setSupportAdminMsg(`Reply sent & ticket marked ${status}.`);
      void loadSupportTickets();
    } else {
      setSupportAdminMsg(res.error?.message || "Failed to send reply.");
    }
  };

  const scheduleMonthlyLiveTest = async (e: React.FormEvent) => {
    e.preventDefault();
    setMonthlyLiveMsg("");
    const res = await api.post<Record<string, any>>("/api/v1/mock-tests/admin/monthly-live/create/", {
      title: monthlyLiveTitle,
      prize_rank_1_inr: monthlyLivePrize1,
      prize_rank_2_inr: "25000",
      prize_rank_3_inr: "10000",
    });
    setMonthlyLiveMsg(res.success ? "New Monthly Live Mega Prize Test scheduled (1-day advance form gate active)!" : (res.error?.message || "Failed to create."));
  };

    const publishPdfQuestion = async (questionId: string) => {
    setAdminMutationMsg("");
    const result = await api.post<Record<string, any>>(`/api/v1/pdf/admin/questions/${questionId}/publish/`, {
      content_origin: "teacher_verified", verification_status: "source_verified",
    });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "PDF question publish failed."); return; }
    setPdfQuestions((rows) => rows.filter((q) => q.id !== questionId));
    setAdminMutationMsg("Reviewed PDF question was published into the Knowledge DB with its source document/page provenance.");
  };

  const createExam = async (e: React.FormEvent) => {
    e.preventDefault(); setAdminMutationMsg("");
    const result = await api.post<Record<string, any>>("/api/v1/exam-intelligence/admin/exams/", newExam);
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Exam creation failed."); return; }
    setNewExam({ name: "", slug: "", category_slug: "", authority_code: "" });
    const refreshed = await api.get<Record<string, any>>("/api/v1/exam-intelligence/exams/");
    if (refreshed.success) setExamRows(refreshed.data.exams || []);
    setAdminMutationMsg("Exam record created in the backend. Syllabus still requires verified version data and approval.");
  };
  const loadSyllabusVersions = async () => {
    if (!selectedExamForSyllabus) return;
    const result = await api.get<Record<string, any>>(`/api/v1/exam-intelligence/exams/${encodeURIComponent(selectedExamForSyllabus)}/versions/`);
    if (result.success) setSyllabusVersions(result.data.versions || []);
    else setAdminMutationMsg(result.error?.message || "Syllabus versions unavailable.");
  };
  const approveSyllabus = async (versionId: string) => {
    const result = await api.post<Record<string, any>>(`/api/v1/exam-intelligence/admin/syllabus/${versionId}/approve/`, {});
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Syllabus approval failed."); return; }
    setAdminMutationMsg("Syllabus version approved and locked by the backend.");
    await loadSyllabusVersions();
  };
  const toggleSource = async (sourceId: string) => {
    const result = await api.post<Record<string, any>>(`/api/v1/ingestion/admin/sources/${sourceId}/toggle/`, {});
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Source status update failed."); return; }
    setSources((rows) => rows.map((row) => row.id === sourceId ? { ...row, is_enabled: result.data.is_enabled } : row));
    setAdminMutationMsg("Official source status updated by backend.");
  };

  const saveUserState = async (userId: string) => {
    const account_state = userStateDrafts[userId]; if (!account_state) return;
    setAdminMutationMsg("");
    const result = await api.patch<Record<string, any>>(`/api/v1/admin-center/users/${userId}/state/`, { account_state });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Account state update failed."); return; }
    setAdminUsers((rows) => rows.map((u) => u.id === userId ? { ...u, account_state: result.data.account_state, is_active: result.data.is_active } : u));
    setUserStateDrafts((drafts) => { const next = { ...drafts }; delete next[userId]; return next; });
    setAdminMutationMsg("Account state updated and recorded in audit log.");
  };
  const toggleFeatureFlag = async (flag: Record<string, any>) => {
    setAdminMutationMsg("");
    const result = await api.patch<Record<string, any>>(`/api/v1/admin-center/feature-flags/${String(flag.id)}/`, { is_enabled: !flag.is_enabled });
    if (!result.success) { setAdminMutationMsg(result.error?.message || "Feature flag update failed."); return; }
    setFeatureFlags((rows) => rows.map((f) => f.id === flag.id ? { ...f, is_enabled: result.data.is_enabled } : f));
    setAdminMutationMsg("Feature flag updated and recorded in audit log.");
  };

  const runIntegrationAction = async (id: string, action: "toggle" | "test") => {
    setIntegrationActionBusy(`${id}:${action}`);
    setIntegrationActionMsg("");
    try {
      const result = action === "toggle"
        ? await api.post<Record<string, any>>(`/api/v1/integrations/${id}/toggle/`)
        : await api.post<Record<string, any>>(`/api/v1/integrations/${id}/test/`);
      if (!result.success) {
        setIntegrationActionMsg(result.error?.message || `Provider ${action} failed.`);
        return;
      }
      if (action === "test") {
        const d = result.data || {};
        setIntegrationActionMsg(`Connection test: ${String(d.status || "unknown")} — ${String(d.message || d.error_code || "No additional details")}`);
      } else {
        setIntegrationActionMsg("Provider enabled state updated by backend.");
      }
      const refreshed = await api.get<{ integrations: Array<Record<string, any>> }>("/api/v1/integrations/");
      if (refreshed.success) setIntegrations(refreshed.data?.integrations || []);
    } catch {
      setIntegrationActionMsg("Integration service is unreachable. No local state was changed.");
    } finally {
      setIntegrationActionBusy(null);
    }
  };

  const handleSaveKey = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaveMsg(null);
    try {
      const res = await api.post("/api/v1/integrations/", {
        name: displayName.trim(),
        provider: providerSlug,
        environment: "production",
        api_key: apiKey,
        endpoint_url: baseUrl.trim(),
        is_enabled: false,
        is_primary: false,
      });
      if (res.success) {
        setSaveMsg({ type: "success", text: `Encrypted key saved in DB for ${providerSlug}! Never stored in source code.` });
        setApiKey("");
        const refreshed = await api.get<{ integrations: Array<Record<string, any>> }>("/api/v1/integrations/");
        if (refreshed.success) setIntegrations(refreshed.data?.integrations || []);
      } else {
        setSaveMsg({ type: "warn", text: res.error?.message || "Admin login required to save encrypted API keys." });
      }
    } catch {
      setSaveMsg({ type: "error", text: "Backend server unreachable. Verify Django is running on port 8000." });
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="sv-layout-sidebar sv-fade-in">
      {/* Dark SaaS Sidebar */}
      <aside className="sv-sidebar sv-sidebar-dark">
        <div style={{ padding: "8px 12px 12px", borderBottom: "1px solid #1E293B", marginBottom: 8 }}>
          <div style={{ fontWeight: 800, fontSize: 13.5, color: "#FFFFFF" }}>Admin Control Center</div>
          <div style={{ fontSize: 11.5, color: "#5EEAD4" }}>SaaS Vault • Encrypted</div>
        </div>
        {ADMIN_NAV.map((it) => (
          <button
            key={it.id}
            className={`sv-sidebar-item ${section === it.id ? "active" : ""}`}
            onClick={() => setSection(it.id)}
          >
            {it.icon}
            <span>{it.label}</span>
          </button>
        ))}
      </aside>

      {/* Main Admin Workspace */}
      <main className="sv-grid" style={{ gap: 18 }}>
        {section === "overview" && (
          <>
            <div style={{ background: "var(--sv-navy)", color: "#FFF", borderRadius: "var(--sv-radius-xl)", padding: "24px 28px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
              <div>
                <span className="sv-badge" style={{ background: "rgba(139,92,246,0.22)", color: "#C4B5FD", marginBottom: 8 }}>Control Plane</span>
                <h2 style={{ fontSize: 24, color: "#FFFFFF" }}>Platform Overview &amp; Health</h2>
                <p style={{ margin: "4px 0 0", fontSize: 13.5, color: "#94A3B8" }}>Zero hardcoded secrets • Real PostgreSQL/Django API telemetry.</p>
              </div>
              <button className="sv-btn sv-btn-teal sv-btn-sm" onClick={() => setSection("api_manager")}>
                + Add / Save API Key
              </button>
            </div>
            <div className="sv-grid-4">
              <StatCard label="Registered Providers" value={providers.length} sub="Loaded from backend registry" icon={<IconSparkles size={18} />} accent="primary" />
              <StatCard label="Official Sources" value={sources.length} sub="Hybrid search ingestion" icon={<IconSearch size={18} />} accent="teal" />
              <StatCard label="PDF Documents" value={docs.length} sub="Page-wise OCR pipeline" icon={<IconFileText size={18} />} accent="blue" />
              <StatCard label="Knowledge Records" value={Number((kb as { total_records?: number }).total_records ?? 0)} sub="Verified RAG database" icon={<IconDatabase size={18} />} accent="amber" />
            </div>
            <div className="sv-card">
              <SectionHeader title="Backend Status Snapshot" subtitle="Live response from /api/v1/admin-center/overview/" />
              <TelemetryGrid data={overview as Record<string, unknown>} emptyMessage="Log in as Django Superuser (admin) to view live platform telemetry." />
              <div style={{ marginTop: 18 }}>
                <SectionHeader title="Parts A–F Health Snapshot" subtitle="Secret-free backend status" />
                <TelemetryGrid data={health as Record<string, unknown>} emptyMessage="Health snapshot loads for staff/superusers." />
              </div>
              <div style={{ marginTop: 18 }}>
                <SectionHeader title="AI Usage & Zero-Cost Guardrails" subtitle="Provider usage counters and quota status" />
                <div className="sv-grid-2" style={{ gap: 12 }}>
                  <div className="sv-card-subtle">
                    <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>AI Usage Summary</div>
                    <TelemetryGrid data={aiUsage as Record<string, unknown>} emptyMessage="No AI usage recorded yet." />
                  </div>
                  <div className="sv-card-subtle">
                    <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>Provider Quotas</div>
                    {Array.isArray(providerQuotas) && providerQuotas.length ? (
                      <div className="sv-grid" style={{ gap: 6 }}>
                        {providerQuotas.map((q, idx) => (
                          <div key={idx} style={{ fontSize: 13, borderBottom: "1px solid var(--sv-border)", paddingBottom: 4 }}>
                            {fmtVal(q)}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <TelemetryGrid data={providerQuotas && typeof providerQuotas === "object" ? (providerQuotas as unknown as Record<string, unknown>) : {}} emptyMessage="No provider quota limits configured yet." />
                    )}
                  </div>
                </div>
              </div>
            </div>
          </>
        )}

        {(section === "api_manager" || section === "ai_providers") && (
          <div className="sv-grid-2">
            <div className="sv-card">
              <SectionHeader title="+ Add / Save Encrypted API Key" subtitle="Supports Gemini, OpenAI, Claude, or any Custom OpenAI-Compatible API" badge="Admin Vault" />
              <form onSubmit={handleSaveKey} className="sv-grid" style={{ gap: 12 }}>
                <div>
                  <label className="sv-label">Provider</label>
                  <select className="sv-select" value={providerSlug} onChange={(e) => setProviderSlug(e.target.value)} required disabled={!providers.length}>
                    {providers.map((p) => <option key={p.slug} value={p.slug}>{p.name} ({p.slug})</option>)}
                  </select>
                  {!providers.length && <small className="sv-text-muted">Provider registry unavailable. Seed registered providers and reload this page.</small>}
                </div>
                <div>
                  <label className="sv-label">Display Name</label>
                  <input className="sv-input" value={displayName} onChange={(e) => setDisplayName(e.target.value)} required />
                </div>
                <div>
                  <label className="sv-label">API Key (Encrypted in DB via INTEGRATION_MASTER_KEY)</label>
                  <input className="sv-input" type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)} placeholder="sk-... / AIza..." required />
                </div>
                <div>
                  <label className="sv-label">Custom Base URL (Optional)</label>
                  <input className="sv-input" value={baseUrl} onChange={(e) => setBaseUrl(e.target.value)} placeholder="https://api.example.com/v1" />
                </div>
                {saveMsg && <div className={`sv-alert sv-alert-${saveMsg.type}`}>{saveMsg.text}</div>}
                <small className="sv-text-muted">New configurations are saved disabled. Enable them separately only after testing and explicit approval.</small>
                <button className="sv-btn sv-btn-primary" type="submit" disabled={saving || !providers.length || !apiKey.trim()}>
                  {saving ? "Encrypting & Saving..." : "Save API Configuration"}
                </button>
              </form>
            </div>
            <div className="sv-card">
              <SectionHeader title="Registered Provider Adapters" subtitle="Zero code edit required to switch providers" />
              {providers.length > 0 ? (
                <div className="sv-grid" style={{ gap: 8, maxHeight: 380, overflowY: "auto" }}>
                  {providers.map((p) => (
                    <div key={p.slug} className="sv-card-subtle" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px 14px" }}>
                      <div>
                        <strong style={{ fontSize: 13.5 }}>{p.name}</strong>
                        <div style={{ fontSize: 11.5, color: "var(--sv-text-muted)" }}>{p.slug}</div>
                      </div>
                      <span className={`sv-badge ${p.adapter_implemented ? "sv-badge-teal" : "sv-badge-neutral"}`}>{p.adapter_implemented ? "Implemented" : "Not implemented"}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <EmptyState icon={<IconKey size={22} />} title="Provider registry unavailable" description="No provider records were returned by the backend. Check admin permissions and run the provider registry seed command." />
              )}
              <div style={{marginTop:16}}>
                <SectionHeader title="Saved Configurations" subtitle="Secrets are never displayed. New configurations remain disabled until explicitly enabled." />
                {integrationActionMsg && <div className="sv-alert sv-alert-info">{integrationActionMsg}</div>}
                {integrations.length ? integrations.map((item) => <div className="sv-card-subtle" key={String(item.id)} style={{marginBottom:8}}><strong>{String(item.name)}</strong><div style={{fontSize:12,color:"var(--sv-text-muted)"}}>{String(item.provider)} · {String(item.environment)} · {String(item.health_status || "unknown")}</div><span className={`sv-badge ${item.is_enabled ? "sv-badge-success" : "sv-badge-neutral"}`}>{item.is_enabled ? "Enabled" : "Disabled"}</span>{item.masked_secrets && <small style={{display:"block"}}>Saved credentials: {Object.keys(item.masked_secrets).join(", ") || "none"}</small>}<div style={{display:"flex",gap:8,marginTop:8,flexWrap:"wrap"}}><button className="sv-btn sv-btn-sm" disabled={integrationActionBusy !== null || !item.adapter_implemented} onClick={() => void runIntegrationAction(String(item.id),"test")}>{integrationActionBusy === `${item.id}:test` ? "Testing…" : "Test connection"}</button><button className="sv-btn sv-btn-sm" disabled={integrationActionBusy !== null || !item.adapter_implemented} onClick={() => void runIntegrationAction(String(item.id),"toggle")}>{integrationActionBusy === `${item.id}:toggle` ? "Updating…" : item.is_enabled ? "Disable" : "Enable"}</button></div>{!item.adapter_implemented && <small className="sv-text-muted">This provider has no implemented adapter and cannot be tested or enabled from this screen.</small>}</div>) : <EmptyState title="No saved configurations" description="Add a provider configuration above. Credentials are stored only by the backend." />}
                <div style={{marginTop:18}}><SectionHeader title="Free-tier quota controls" subtitle="Unknown or paid plans stay blocked until the free-tier plan is explicitly verified. Paid auto-fallback is always locked here." />{providers.filter((p) => p.category === "ai_llm" || p.category === "ai_embedding").map((p)=>(<div className="sv-card-subtle" key={`quota-${p.slug}`} style={{marginBottom:8}}><strong>{p.name}</strong><div style={{display:"flex",gap:8,alignItems:"center",flexWrap:"wrap",marginTop:8}}><label style={{fontSize:12}}><input type="checkbox" checked={quotaDrafts[p.slug]?.freeTierVerified ?? false} onChange={e=>setQuotaDrafts(d=>({...d,[p.slug]:{enabled:d[p.slug]?.enabled ?? false,daily:d[p.slug]?.daily ?? 100,minute:d[p.slug]?.minute ?? 10,freeTierVerified:e.target.checked}}))}/> Verified free-tier plan</label><label style={{fontSize:12}}><input type="checkbox" checked={quotaDrafts[p.slug]?.enabled ?? false} disabled={!quotaDrafts[p.slug]?.freeTierVerified} onChange={e=>setQuotaDrafts(d=>({...d,[p.slug]:{enabled:e.target.checked,daily:d[p.slug]?.daily ?? 100,minute:d[p.slug]?.minute ?? 10,freeTierVerified:d[p.slug]?.freeTierVerified ?? false}}))}/> Enabled</label><label style={{fontSize:12}}>Daily limit <input className="sv-input" style={{width:90}} type="number" min={1} max={100000} value={quotaDrafts[p.slug]?.daily ?? 100} onChange={e=>setQuotaDrafts(d=>({...d,[p.slug]:{enabled:d[p.slug]?.enabled ?? false,daily:Number(e.target.value),minute:d[p.slug]?.minute ?? 10,freeTierVerified:d[p.slug]?.freeTierVerified ?? false}}))}/></label><label style={{fontSize:12}}>Per-minute <input className="sv-input" style={{width:90}} type="number" min={1} max={1000} value={quotaDrafts[p.slug]?.minute ?? 10} onChange={e=>setQuotaDrafts(d=>({...d,[p.slug]:{enabled:d[p.slug]?.enabled ?? false,daily:d[p.slug]?.daily ?? 100,minute:Number(e.target.value),freeTierVerified:d[p.slug]?.freeTierVerified ?? false}}))}/></label><button className="sv-btn sv-btn-sm" onClick={()=>void saveProviderQuota(p.slug)}>Save quota</button></div></div>))}</div>
              </div>
            </div>
          </div>
        )}

        {section === "live_search" && (
          <div className="sv-card">
            <SectionHeader title="Official Sources & Live Search" subtitle="Managed via /api/v1/ingestion/admin/sources/" />
            {sources.length > 0 ? (
              <div className="sv-table-wrap">
                <table className="sv-table">
                  <thead><tr><th>Source</th><th>URL</th><th>Status</th></tr></thead>
                  <tbody>
                    {sources.map((s, i) => (
                      <tr key={String(s.id ?? i)}>
                        <td><strong>{String(s.name ?? "Source")}</strong></td>
                        <td>{String(s.base_url ?? "—")}</td>
                        <td><span className={`sv-badge ${s.is_enabled ? "sv-badge-success" : "sv-badge-neutral"}`}>{s.is_enabled ? "Enabled" : "Disabled"}</span> <button className="sv-btn sv-btn-sm" onClick={() => void toggleSource(String(s.id))}>{s.is_enabled ? "Disable" : "Enable"}</button></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <EmptyState icon={<IconSearch size={22} />} title="Sources not loaded" description="Log in as Admin to toggle official exam websites and search ingestion." />
            )}
          </div>
        )}

        {section === "pdf_manager" && (
          <div className="sv-card">
            <SectionHeader
              title="Class-Wise & Exam-Wise PDF Folder Manager"
              subtitle="Har Class (1–12), State/CBSE Boards aur Competitive Exam ka alag folder — zero mixing! Kisi bhi folder par click karke us class ke PDFs dekhein ya add karein."
            />
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
              <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void loadPdfFolders(selectedPdfClass, selectedPdfExam)}>
                Load / Refresh Class Folders
              </button>
              {["Class 1", "Class 2", "Class 3", "Class 4", "Class 5", "Class 6", "Class 7", "Class 8", "Class 9", "Class 10", "Class 11", "Class 12", "Competitive"].map((cls) => (
                <button
                  key={cls}
                  className={`sv-btn sv-btn-sm ${selectedPdfClass === cls ? "sv-btn-primary" : ""}`}
                  onClick={() => {
                    setSelectedPdfClass(cls);
                    setSelectedPdfExam("");
                    setNewPdfForm((p) => ({ ...p, class_or_level: cls }));
                    void loadPdfFolders(cls, "");
                  }}
                >
                  {cls}
                </button>
              ))}
            </div>

            {pdfFolders.length > 0 && (
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
                {pdfFolders.map((f, idx) => (
                  <button
                    key={`${f.class_or_level}_${f.exam_slug}_${idx}`}
                    className="sv-card-subtle"
                    style={{ cursor: "pointer", padding: "8px 12px", textAlign: "left" }}
                    onClick={() => {
                      setSelectedPdfClass(String(f.class_or_level));
                      setSelectedPdfExam(String(f.exam_slug));
                      setNewPdfForm((p) => ({ ...p, class_or_level: String(f.class_or_level), exam_slug: String(f.exam_slug), exam_name: String(f.exam_name) }));
                      void loadPdfFolders(String(f.class_or_level), String(f.exam_slug));
                    }}
                  >
                    <strong>{String(f.class_or_level)} · {String(f.exam_name)}</strong>
                    <div style={{ fontSize: 12, opacity: 0.8 }}>{String(f.pdf_count)} PDFs</div>
                  </button>
                ))}
              </div>
            )}

            <form className="sv-card-subtle sv-grid" style={{ gap: 8, marginBottom: 16 }} onSubmit={(e) => void addClassPdfResource(e)}>
              <strong>Add New PDF Directly Inside: {newPdfForm.class_or_level} ({newPdfForm.exam_slug})</strong>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8 }}>
                <select className="sv-select" value={newPdfForm.class_or_level} onChange={(e) => setNewPdfForm((v) => ({ ...v, class_or_level: e.target.value }))}>
                  {["Class 1", "Class 2", "Class 3", "Class 4", "Class 5", "Class 6", "Class 7", "Class 8", "Class 9", "Class 10", "Class 11", "Class 12", "Competitive"].map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
                <select
                  className="sv-select"
                  value={newPdfForm.exam_slug}
                  onChange={(e) => setNewPdfForm((v) => ({ ...v, exam_slug: e.target.value, exam_name: e.target.options[e.target.selectedIndex].text }))}
                >
                  <option value="all-boards">All School Boards (NCERT/BSEB/CBSE)</option>
                  <option value="bihar-board">Bihar Board (BSEB)</option>
                  <option value="cbse">CBSE Board</option>
                  <option value="up-board">UP Board</option>
                  <option value="bpsc">BPSC CCE</option>
                  <option value="upsc-cse">UPSC CSE (IAS)</option>
                  <option value="ssc-cgl">SSC / Railway / Police</option>
                  <option value="neet-ug">NEET UG</option>
                  <option value="jee-main">JEE Main</option>
                  <option value="railway-ntpc-groupd">Railway RRB NTPC / Group D</option>
                  <option value="banking-ibps-sbi">Banking (IBPS / SBI / RBI)</option>
                  <option value="ctet-bpsc-tre">CTET / STET / BPSC TRE</option>
                  <option value="cuet-ug">CUET UG</option>
                  <option value="police-defence-all">Police & Defence (NDA / Agniveer)</option>
                </select>
                <select className="sv-select" value={SUBJECT_PRESETS.includes(newPdfForm.subject_name) ? newPdfForm.subject_name : "All Subjects"} onChange={(e) => setNewPdfForm((v) => ({ ...v, subject_name: e.target.value }))}>
                  {SUBJECT_PRESETS.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
              <input className="sv-input" placeholder="PDF Title (e.g. Class 10 Bihar Board Maths VVI Notes)" value={newPdfForm.title} onChange={(e) => setNewPdfForm((v) => ({ ...v, title: e.target.value }))} required />
              <div style={{ display: "grid", gridTemplateColumns: "1fr auto", gap: 8, alignItems: "center" }}>
                <input className="sv-input" placeholder="PDF URL paste karein (https://...) YA right side se PDF file upload karein" value={newPdfForm.pdf_url} onChange={(e) => setNewPdfForm((v) => ({ ...v, pdf_url: e.target.value }))} required />
                <label className="sv-btn sv-btn-sm" style={{ cursor: "pointer", whiteSpace: "nowrap" }}>
                  {uploadingPdf ? "Uploading PDF..." : "Upload PDF File"}
                  <input type="file" accept="application/pdf,.pdf" style={{ display: "none" }} disabled={uploadingPdf} onChange={(e) => void handlePdfFileUpload(e)} />
                </label>
              </div>
              {pdfFolderMsg && <div className="sv-alert sv-alert-info">{pdfFolderMsg}</div>}
              <button className="sv-btn sv-btn-primary" type="submit">Add PDF to {newPdfForm.class_or_level} Folder</button>
            </form>

            {pdfResources.length > 0 && (
              <div className="sv-table-wrap" style={{ marginBottom: 20 }}>
                <table className="sv-table">
                  <thead><tr><th>Class / Folder</th><th>Exam</th><th>Subject</th><th>PDF Title</th><th>Source</th><th>Action</th></tr></thead>
                  <tbody>
                    {pdfResources.map((r) => (
                      <tr key={String(r.id)}>
                        <td><span className="sv-badge sv-badge-primary">{String(r.class_or_level)}</span></td>
                        <td>{String(r.exam_name)}</td>
                        <td>{String(r.subject_name)}</td>
                        <td><a href={String(r.pdf_url)} target="_blank" rel="noreferrer">{String(r.title)}</a></td>
                        <td>{String(r.source_authority)}</td>
                        <td><button className="sv-btn sv-btn-sm" onClick={() => void deletePdfResource(String(r.id))}>Delete</button></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <SectionHeader title="Uploaded PDF OCR Queue" subtitle="Page-wise OCR status & extraction queue" />
            {docs.length > 0 ? (
              <div className="sv-table-wrap">
                <table className="sv-table">
                  <thead><tr><th>Document</th><th>Status</th><th>Pages</th></tr></thead>
                  <tbody>
                    {docs.map((d, i) => (
                      <tr key={String(d.id ?? i)}>
                        <td>{String(d.title ?? d.filename ?? "PDF")}</td>
                        <td><span className="sv-badge sv-badge-primary">{String(d.status ?? "PENDING")}</span></td>
                        <td>{String(d.total_pages ?? "—")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <EmptyState icon={<IconFileText size={22} />} title="No PDFs uploaded yet" description="No real PDF document records are currently available." />
            )}
            <div style={{marginTop:18}}><SectionHeader title="Extracted Question Review" subtitle="Only extracted records from stored PDF documents are listed." />{pdfQuestions.length ? pdfQuestions.map((q)=><div className="sv-card-subtle" key={String(q.id)} style={{marginBottom:8}}><strong>{String(q.document_title)} · Page {String(q.page_number)} · Q{String(q.question_index)}</strong><p>{String(q.question_text)}</p><small>{(q.quality_flags || []).join(", ")} {q.is_duplicate ? " · Duplicate flagged" : ""}</small><button className="sv-btn sv-btn-sm" style={{display:"block",marginTop:8}} disabled={Boolean(q.is_duplicate)} onClick={()=>void publishPdfQuestion(String(q.id))}>Publish to Knowledge DB</button></div>) : <EmptyState title="No extracted questions awaiting review" description="The queue is empty; no sample PDF questions are displayed."/>}</div>
          </div>
        )}

        {["knowledge_db", "users", "exams", "content", "payments", "all_india_hub", "support_desk", "current_affairs_admin", "community_iq_admin", "banners_contests", "security", "settings"].includes(section) && (
          <div className="sv-card">
            <SectionHeader title={ADMIN_NAV.find((n) => n.id === section)?.label || "Module"} subtitle="Live backend-backed admin data; unavailable actions are not simulated." />
            {adminLoadError && <div className="sv-alert sv-alert-warn">{adminLoadError}</div>}
            {section === "knowledge_db" && <div className="sv-grid" style={{gap:16}}><form className="sv-card-subtle sv-grid" onSubmit={(e)=>void createKnowledgeItem(e)} style={{gap:10}}><strong>Add knowledge record (draft)</strong><input className="sv-input" value={knowledgeTitle} onChange={(e)=>setKnowledgeTitle(e.target.value)} placeholder="Title" required/><textarea className="sv-textarea" value={knowledgeQuestion} onChange={(e)=>setKnowledgeQuestion(e.target.value)} placeholder="Question / knowledge text" required/><textarea className="sv-textarea" value={knowledgeExplanation} onChange={(e)=>setKnowledgeExplanation(e.target.value)} placeholder="Explanation"/><small>New records are saved as AI-generated drafts. They are not published or labelled official PYQs.</small><button className="sv-btn sv-btn-primary" type="submit">Save draft to database</button></form><div className="sv-grid">{adminKnowledgeItems.length ? adminKnowledgeItems.map((item)=><div className="sv-card-subtle" key={String(item.id)} style={{marginBottom:8}}><p>{String(item.content_origin)} · {String(item.verification_status)} · {String(item.embedding_status)}</p><small>{String(item.exam || "No exam linked")} · {String(item.subject_name || "No subject")} · v{String(item.current_version)}</small><input className="sv-input" style={{marginTop:8}} value={knowledgeDrafts[String(item.id)]?.title ?? String(item.title || "")} onChange={e=>setKnowledgeDrafts(d=>({...d,[String(item.id)]:{title:e.target.value,question_text:d[String(item.id)]?.question_text ?? String(item.question_text || ""),explanation:d[String(item.id)]?.explanation ?? String(item.explanation || "")}}))}/><textarea className="sv-textarea" style={{marginTop:8}} value={knowledgeDrafts[String(item.id)]?.question_text ?? String(item.question_text || "")} onChange={e=>setKnowledgeDrafts(d=>({...d,[String(item.id)]:{title:d[String(item.id)]?.title ?? String(item.title || ""),question_text:e.target.value,explanation:d[String(item.id)]?.explanation ?? String(item.explanation || "")}}))}/><textarea className="sv-textarea" style={{marginTop:8}} value={knowledgeDrafts[String(item.id)]?.explanation ?? String(item.explanation || "")} onChange={e=>setKnowledgeDrafts(d=>({...d,[String(item.id)]:{title:d[String(item.id)]?.title ?? String(item.title || ""),question_text:d[String(item.id)]?.question_text ?? String(item.question_text || ""),explanation:e.target.value}}))}/><button className="sv-btn sv-btn-sm" style={{marginTop:8}} onClick={()=>void saveKnowledgeItem(String(item.id))}>Save version</button></div>) : <EmptyState title="No knowledge records" description="The database currently has no active records. No sample knowledge is inserted."/>}</div></div>}
            {section === "exams" && <div className="sv-grid" style={{gap:16,marginBottom:18}}><div className="sv-card-subtle" style={{display:"flex",justifyContent:"space-between",alignItems:"center",gap:12,flexWrap:"wrap"}}><div><strong>All-India Classes 1–12, State Boards &amp; Competitive Exams Catalog</strong><div style={{fontSize:12,opacity:0.8}}>Ek click me Class 1–12 (CBSE, Bihar Board, UP Board, NCERT) + UPSC, BPSC, SSC, Railway, Banking, NEET, JEE, CUET, CTET, Police/Defence ke Subjects &amp; Topics database me load karein.</div></div><button className="sv-btn sv-btn-primary" disabled={seedingCatalog} onClick={()=>void seedFullAllIndiaCatalog()}>{seedingCatalog ? "Loading Catalog..." : "1-Click Load All Classes & Exams"}</button></div>{seedCatalogMsg && <div className="sv-alert sv-alert-info">{seedCatalogMsg}</div>}<form className="sv-card-subtle sv-grid" style={{gap:8}} onSubmit={(e)=>void createExam(e)}><strong>Create Exam Record</strong><input className="sv-input" placeholder="Exam name" value={newExam.name} onChange={e=>setNewExam(v=>({...v,name:e.target.value}))} required/><input className="sv-input" placeholder="Unique slug (e.g. bpsc)" value={newExam.slug} onChange={e=>setNewExam(v=>({...v,slug:e.target.value}))} required/><select className="sv-select" value={newExam.category_slug} onChange={e=>setNewExam(v=>({...v,category_slug:e.target.value}))} required><option value="">Select Category (Class / Exam Group)</option>{EXAM_CATEGORY_PRESETS.map(c=><option key={c.slug} value={c.slug}>{c.label}</option>)}</select><select className="sv-select" value={newExam.authority_code} onChange={e=>setNewExam(v=>({...v,authority_code:e.target.value}))} required><option value="">Select Board / Exam Authority</option>{BOARD_AUTHORITY_PRESETS.map(a=><option key={a.code} value={a.code}>{a.label}</option>)}</select><button className="sv-btn sv-btn-primary" type="submit">Create exam</button><small>Uses existing category and authority records. No syllabus or questions are invented.</small></form><div className="sv-card-subtle"><strong>Syllabus Versions & Approval</strong><select className="sv-select" value={selectedExamForSyllabus} onChange={e=>setSelectedExamForSyllabus(e.target.value)}><option value="">Choose exam</option>{examRows.map(e=><option key={String(e.slug)} value={String(e.slug)}>{String(e.name)}</option>)}</select><button className="sv-btn sv-btn-sm" style={{marginTop:8}} onClick={()=>void loadSyllabusVersions()} disabled={!selectedExamForSyllabus}>Load versions</button>{syllabusVersions.map(v=><div key={String(v.id)} style={{padding:10,borderBottom:"1px solid var(--sv-border)"}}><strong>Version {String(v.version_number)} · {String(v.label)}</strong><p style={{fontSize:12}}>{String(v.verification_status)} · {v.is_current?"Current":"Not current"} · {v.is_locked?"Locked":"Editable"}</p>{!v.is_locked && <button className="sv-btn sv-btn-sm" onClick={()=>void approveSyllabus(String(v.id))}>Approve & lock</button>}</div>)}</div></div>}
            {section === "exams" && (examRows.length ? <div className="sv-table-wrap"><table className="sv-table"><thead><tr><th>Exam</th><th>Slug</th><th>Authority</th><th>Official Website</th></tr></thead><tbody>{examRows.map(e=><tr key={e.id}><td>{e.name}</td><td>{e.slug}</td><td>{e.authority}</td><td>{e.official_website ? <a href={e.official_website} target="_blank" rel="noreferrer">Open</a> : "—"}</td></tr>)}</tbody></table></div> : <EmptyState title="No active exams" description="Exam records are loaded from Exam Intelligence. Add and approve exams through the secured admin APIs." />)}
            {section === "content" && (verificationRows.length ? <div className="sv-grid">{verificationRows.map((q,i)=><div className="sv-card-subtle" key={String(q.id||i)}><strong>{String(q.prompt_text||q.title||"Question")}</strong><p>{String(q.source_type||"")} · {String(q.verification_status||"")}</p><small>{String(q.source_url || q.pyq_source?.official_url || "No official source URL recorded")}</small><div style={{display:"flex",gap:8,marginTop:10}}><button className="sv-btn sv-btn-sm" onClick={()=>void verifyQuestion(q,"verified")}>Mark verified</button><button className="sv-btn sv-btn-sm" onClick={()=>void verifyQuestion(q,"rejected")}>Reject</button></div></div>)}</div> : <EmptyState title="Verification queue empty or unavailable" description="Only pending imported questions appear here. No placeholder questions are shown." />)}
            {section === "security" && (Object.keys(health).length ? <TelemetryGrid data={health as Record<string, unknown>} emptyMessage="No health metrics returned." /> : <EmptyState icon={<IconShield size={22}/>} title="Health snapshot unavailable" description="Sign in with a Django staff/superuser account. The endpoint never returns provider secrets."/>)}
            {adminMutationMsg && <div className="sv-alert sv-alert-info">{adminMutationMsg}</div>}
            {section === "users" && (adminUsers.length ? <div className="sv-table-wrap"><table className="sv-table"><thead><tr><th>User</th><th>Roles</th><th>State</th><th>Change state</th></tr></thead><tbody>{adminUsers.map((u) => <tr key={String(u.id)}><td><strong>{String(u.full_name || "—")}</strong><br/><small>{String(u.email)}</small></td><td>{(u.roles || []).join(", ") || "—"}</td><td>{String(u.account_state)}</td><td><select className="sv-select" value={userStateDrafts[String(u.id)] ?? String(u.account_state)} onChange={(e) => setUserStateDrafts((d) => ({...d,[String(u.id)]:e.target.value}))}><option value="active">Active</option><option value="limited">Limited</option><option value="suspended">Suspended</option><option value="deactivated">Deactivated</option><option value="pending_verification">Pending verification</option></select><button className="sv-btn sv-btn-sm" style={{marginTop:6}} disabled={!userStateDrafts[String(u.id)] || userStateDrafts[String(u.id)] === String(u.account_state)} onClick={() => void saveUserState(String(u.id))}>Save state</button></td></tr>)}</tbody></table></div> : <EmptyState title="No users returned" description="The authorized user directory is empty or your account lacks admin permissions."/>)}
            {section === "payments" && (paymentOrders.length ? <div className="sv-table-wrap"><table className="sv-table"><thead><tr><th>Order</th><th>Customer</th><th>Plan</th><th>Amount</th><th>Status</th><th>Verified</th><th>Created</th></tr></thead><tbody>{paymentOrders.map((o)=><tr key={String(o.id)}><td>{String(o.gateway_order_id || o.id)}</td><td>{String(o.email)}</td><td>{String(o.plan)}</td><td>₹{String(o.amount_inr)}</td><td>{String(o.status)}</td><td>{o.backend_verified ? "Yes" : "No"}</td><td>{String(o.created_at)}</td></tr>)}</tbody></table><small className="sv-text-muted">Payment records are read-only here; only verified gateway webhooks may change payment state.</small></div> : <EmptyState title="No payment orders" description="No real payment orders have been recorded. No sample transactions are shown."/>)}
            {section === "payments" && (
              <div className="sv-grid" style={{ gap: 16, marginTop: 18 }}>
                <div className="sv-card-subtle">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <strong>100% Topper Fee-Back Refund Claims</strong>
                    <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void loadFeeRefundClaims()}>Load Claims</button>
                  </div>
                  {feeRefundClaims.length === 0 ? (
                    <p style={{ fontSize: 12, marginTop: 8 }}>Click "Load Claims" to view pending student Fee-Back claims.</p>
                  ) : (
                    feeRefundClaims.map((c) => (
                      <div key={String(c.id)} style={{ padding: 10, borderBottom: "1px solid var(--sv-border)" }}>
                        <strong>{String(c.student_name)} · {String(c.exam_name)} ({String(c.score_or_rank)})</strong>
                        <p style={{ fontSize: 12 }}>Roll: {String(c.roll_number)} · UPI: {String(c.upi_id)} · Refund: ₹{String(c.calculated_refund_inr)} · Status: {String(c.status)}</p>
                        <div style={{ display: "flex", gap: 8 }}>
                          <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void reviewFeeRefundClaim(String(c.id), "paid")}>Mark Paid</button>
                          <button className="sv-btn sv-btn-sm" onClick={() => void reviewFeeRefundClaim(String(c.id), "rejected")}>Reject</button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
                <form className="sv-card-subtle sv-grid" style={{ gap: 8 }} onSubmit={(e) => void scheduleMonthlyLiveTest(e)}>
                  <strong>Schedule New Monthly Live Mega Prize Test (1-Day Advance Form Gate)</strong>
                  <input className="sv-input" value={monthlyLiveTitle} onChange={(e) => setMonthlyLiveTitle(e.target.value)} placeholder="Monthly Test Title" required />
                  <input className="sv-input" value={monthlyLivePrize1} onChange={(e) => setMonthlyLivePrize1(e.target.value)} placeholder="Rank 1 Cash Prize (INR)" required />
                  {monthlyLiveMsg && <div className="sv-alert sv-alert-info">{monthlyLiveMsg}</div>}
                  <button className="sv-btn sv-btn-primary" type="submit">Create Monthly Live Mega Prize Test</button>
                </form>
              </div>
            )}
            {section === "settings" && (featureFlags.length ? <div className="sv-grid">{featureFlags.map((f)=><div className="sv-card-subtle" key={String(f.id)} style={{display:"flex",justifyContent:"space-between",gap:12,alignItems:"center"}}><div><strong>{String(f.key)}</strong><p style={{margin:"4px 0",fontSize:12}}>{String(f.description || "")}</p><small>Rollout: {String(f.rollout_percentage)}%</small></div><button className="sv-btn sv-btn-sm" onClick={()=>void toggleFeatureFlag(f)}>{f.is_enabled ? "Disable" : "Enable"}</button></div>)}</div> : <EmptyState title="No feature flags configured" description="Feature flags are loaded from the backend. No defaults or fake settings are shown."/>)}
            {section === "support_desk" && (
              <div className="sv-grid" style={{ gap: 14 }}>
                <form className="sv-card-subtle" onSubmit={(e) => void saveSupportConfig(e)} style={{ padding: 14, borderLeft: "4px solid #16A34A", display: "grid", gap: 10 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                    <div>
                      <strong>WhatsApp Direct Support Number (Live Android + Web)</strong>
                      <div style={{ fontSize: 12, opacity: 0.75 }}>
                        Yahan number save karte hi Android app aur Web dono me turant update ho jayega (bina APK rebuild).
                      </div>
                    </div>
                    <span className="sv-badge sv-badge-primary">
                      {supportCfgSource === "admin_panel" ? "Live from Admin Panel" : "Default / Env"}
                    </span>
                  </div>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 10 }}>
                    <label style={{ display: "grid", gap: 4, fontSize: 12.5 }}>
                      <span>WhatsApp Number (10-digit ya 91XXXXXXXXXX)</span>
                      <input
                        className="sv-input"
                        value={supportWhatsappNumber}
                        onChange={(e) => setSupportWhatsappNumber(e.target.value)}
                        placeholder="e.g. 919876543210"
                        required
                      />
                    </label>
                    <label style={{ display: "grid", gap: 4, fontSize: 12.5 }}>
                      <span>Support Hours</span>
                      <input
                        className="sv-input"
                        value={supportHours}
                        onChange={(e) => setSupportHours(e.target.value)}
                        placeholder="9:00 AM - 9:00 PM IST (Daily)"
                      />
                    </label>
                    <label style={{ display: "grid", gap: 4, fontSize: 12.5 }}>
                      <span>Response Time / SLA</span>
                      <input
                        className="sv-input"
                        value={supportSla}
                        onChange={(e) => setSupportSla(e.target.value)}
                        placeholder="Usually replies within 15 minutes on WhatsApp"
                      />
                    </label>
                  </div>
                  {supportCfgMsg && <div className="sv-alert sv-alert-info">{supportCfgMsg}</div>}
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button className="sv-btn sv-btn-sm sv-btn-primary" type="submit" disabled={supportCfgSaving}>
                      {supportCfgSaving ? "Saving..." : "Save WhatsApp Support Number"}
                    </button>
                    {supportWhatsappNumber.replace(/\D/g, "").length >= 10 && (
                      <a
                        className="sv-btn sv-btn-sm"
                        href={`https://wa.me/${supportWhatsappNumber.replace(/\D/g, "").length === 10 ? "91" + supportWhatsappNumber.replace(/\D/g, "") : supportWhatsappNumber.replace(/\D/g, "")}?text=Namaste%20STUDYVERSE%20AI%20Support`}
                        target="_blank"
                        rel="noreferrer"
                      >
                        Test WhatsApp Link ↗
                      </a>
                    )}
                  </div>
                </form>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong>Student 1-Tap Support Tickets ({supportTickets.length})</strong>
                  <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void loadSupportTickets()}>Refresh Tickets</button>
                </div>
                {supportAdminMsg && <div className="sv-alert sv-alert-info">{supportAdminMsg}</div>}
                {supportTickets.length === 0 ? (
                  <EmptyState title="No student support tickets loaded" description="Click Refresh Tickets to load live student support queries." />
                ) : (
                  supportTickets.map((t) => (
                    <div key={String(t.id)} className="sv-card-subtle" style={{ padding: 12 }}>
                      <div style={{ display: "flex", justifyContent: "space-between" }}>
                        <strong>{String(t.subject)} ({String(t.category)})</strong>
                        <span className="sv-badge sv-badge-primary">{String(t.status).toUpperCase()}</span>
                      </div>
                      <small>{String(t.user_name)} · {String(t.user_email)} · Priority: {String(t.priority)}</small>
                      <div style={{ marginTop: 8 }}>
                        {(t.messages || []).map((m: Record<string, any>) => (
                          <div key={String(m.id)} style={{ fontSize: 12.5, padding: "6px 8px", marginBottom: 4, borderRadius: 6, background: m.is_staff_reply ? "#DCFCE7" : "#F1F5F9" }}>
                            <strong>{m.is_staff_reply ? "Admin" : String(m.sender_name)}:</strong> {String(m.body)}
                          </div>
                        ))}
                      </div>
                      <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
                        <input
                          className="sv-input"
                          style={{ flex: 1 }}
                          placeholder="Type reply for student..."
                          value={supportReplyDrafts[String(t.id)] || ""}
                          onChange={(e) => setSupportReplyDrafts((d) => ({ ...d, [String(t.id)]: e.target.value }))}
                        />
                        <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void replySupportTicket(String(t.id), "resolved")}>Reply &amp; Resolve</button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
            {section === "all_india_hub" && (
              <div className="sv-grid" style={{ gap: 16 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong>All-India 12-Language &amp; Student-Gap Upgrade Control Hub</strong>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    <button className="sv-btn sv-btn-sm sv-btn-primary" disabled={seedingCatalog} onClick={() => void seedFullAllIndiaCatalog()}>
                      {seedingCatalog ? "Seeding All-India Catalog..." : "1-Click Seed Classes 1–12, Exams & 62+ Official Govt PDFs"}
                    </button>
                    <button className="sv-btn sv-btn-sm" onClick={() => void loadAllIndiaSummary()}>Refresh Live Metrics</button>
                  </div>
                </div>
                {seedCatalogMsg && <div className="sv-alert sv-alert-info">{seedCatalogMsg}</div>}
                {allIndiaSummary ? (
                  <>
                    <div className="sv-grid sv-grid-3" style={{ gap: 12 }}>
                      <StatCard label="Supported Languages" value={String(allIndiaSummary.supported_languages_count || 12)} icon={<IconSparkles size={18} />} accent="primary" />
                      <StatCard label="Open Support Tickets" value={String(allIndiaSummary.metrics?.support_tickets_open ?? 0)} icon={<IconUsers size={18} />} accent="amber" />
                      <StatCard label="Current Affairs Published" value={String(allIndiaSummary.metrics?.current_affairs_published ?? 0)} icon={<IconFileText size={18} />} accent="teal" />
                      <StatCard label="Community Threads" value={String(allIndiaSummary.metrics?.community_threads_total ?? 0)} icon={<IconUsers size={18} />} accent="blue" />
                      <StatCard label="Offline Vault Saves" value={String(allIndiaSummary.metrics?.offline_vault_items_total ?? 0)} icon={<IconDatabase size={18} />} accent="teal" />
                      <StatCard label="Important Questions" value={String(allIndiaSummary.metrics?.important_questions_total ?? 0)} icon={<IconCheck size={18} />} accent="primary" />
                      <StatCard label="Completed Mock Tests" value={String(allIndiaSummary.metrics?.completed_tests_total ?? 0)} icon={<IconTrophy size={18} />} accent="amber" />
                      <StatCard label="AI Study Plans" value={String(allIndiaSummary.metrics?.study_plans_total ?? 0)} icon={<IconChart size={18} />} accent="blue" />
                      <StatCard label="Total Students" value={String(allIndiaSummary.metrics?.total_students ?? 0)} icon={<IconUsers size={18} />} accent="primary" />
                    </div>
                    <div className="sv-card-subtle" style={{ padding: 14 }}>
                      <strong>Active Upgrade Modules ({(allIndiaSummary.modules_status || []).length})</strong>
                      <div className="sv-grid sv-grid-2" style={{ gap: 8, marginTop: 10 }}>
                        {(allIndiaSummary.modules_status || []).map((m: Record<string, any>) => (
                          <div key={String(m.key)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 10px", borderRadius: 8, background: "rgba(99,102,241,0.06)" }}>
                            <span style={{ fontSize: 13 }}>{String(m.name)}</span>
                            <span className="sv-badge sv-badge-primary">LIVE</span>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div className="sv-card-subtle sv-grid" style={{ padding: 14, gap: 10 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                        <div>
                          <strong>1-Click Full Backup &amp; Restore Vault (PDFs, Notices, Banners, Questions, Exams)</strong>
                          <div style={{ fontSize: 12, opacity: 0.8 }}>Apna poora content 1 click me JSON backup me download karein aur zaroorat par turant restore karein — zero data loss!</div>
                        </div>
                        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                          <button className="sv-btn sv-btn-sm sv-btn-primary" disabled={backupBusy} onClick={() => void downloadFullBackup()}>
                            {backupBusy ? "Working..." : "Download Full Backup (JSON)"}
                          </button>
                          <label className="sv-btn sv-btn-sm" style={{ cursor: "pointer" }}>
                            Restore Backup (JSON)
                            <input type="file" accept="application/json,.json" style={{ display: "none" }} disabled={backupBusy} onChange={(e) => void restoreBackupFile(e)} />
                          </label>
                        </div>
                      </div>
                      {backupMsg && <div className="sv-alert sv-alert-info">{backupMsg}</div>}
                    </div>
                    <div className="sv-card-subtle" style={{ padding: 14 }}>
                      <strong>12 All-India Languages Enabled</strong>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 10 }}>
                        {(allIndiaSummary.supported_languages || []).map((l: Record<string, any>) => (
                          <span key={String(l.code)} className="sv-badge">{String(l.name)} ({String(l.native)})</span>
                        ))}
                      </div>
                    </div>
                  </>
                ) : (
                  <EmptyState title="Loading All-India Upgrade Metrics" description="Click Refresh Live Metrics to fetch real database counts." />
                )}
              </div>
            )}
            {section === "current_affairs_admin" && (
              <div className="sv-grid" style={{ gap: 16 }}>
                <div className="sv-card-subtle sv-grid" style={{ gap: 10, padding: 14, border: "1px solid var(--sv-primary)" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                    <div>
                      <strong>A-to-Z AI Exam Notice Auto-Pilot (PIB, UPSC, BPSC, SSC, NTA, CBSE)</strong>
                      <div style={{ fontSize: 12, opacity: 0.8 }}>AI khud official sarkari portals check karega, duplicate hata kar Hindi/English summary banayega, publish karega aur sabhi students ko notification bhejega.</div>
                    </div>
                    <button className="sv-btn sv-btn-primary" disabled={autopilotRunning} onClick={() => void runAiExamAutopilot()}>
                      {autopilotRunning ? "AI Checking Official Portals..." : "Run AI Auto-Sync Now"}
                    </button>
                  </div>
                  <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
                    <select className="sv-select" style={{ maxWidth: 260 }} value={autopilotMode} onChange={(e) => setAutopilotMode(e.target.value as "auto" | "draft")}>
                      <option value="auto">Mode: Full Autopilot (Auto-Publish Live)</option>
                      <option value="draft">Mode: Review First (Save as Draft)</option>
                    </select>
                    <label style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 6 }}>
                      <input type="checkbox" checked={autopilotNotify} onChange={(e) => setAutopilotNotify(e.target.checked)} />
                      Auto-Send Student Notification Bell Alert
                    </label>
                  </div>
                  {autopilotResult && (
                    <div style={{ fontSize: 12.5, opacity: 0.9 }}>
                      Checked: <strong>{String(autopilotResult.sources_checked ?? 0)}</strong> · Discovered: <strong>{String(autopilotResult.discovered_count ?? 0)}</strong> · New Added: <strong>{String(autopilotResult.new_articles_added ?? 0)}</strong> · Duplicates Skipped: <strong>{String(autopilotResult.skipped_duplicates ?? 0)}</strong> · Alerts Sent: <strong>{String(autopilotResult.student_notifications_sent ?? 0)}</strong>
                    </div>
                  )}
                </div>
                <form className="sv-card-subtle sv-grid" style={{ gap: 10, padding: 14 }} onSubmit={(e) => void createCurrentAffairs(e)}>
                  <strong>Publish Daily Current Affairs / Official Govt Exam Update</strong>
                  <input className="sv-input" placeholder="Headline / Exam Alert Title (e.g. BPSC 71st Prelims Admit Card Out)" value={caForm.title} onChange={(e) => setCaForm((f) => ({ ...f, title: e.target.value }))} required />
                  <textarea className="sv-input" rows={3} placeholder="Summary / Key exam points (Hindi or English)" value={caForm.summary} onChange={(e) => setCaForm((f) => ({ ...f, summary: e.target.value }))} required />
                  <div className="sv-grid sv-grid-3" style={{ gap: 8 }}>
                    <select className="sv-select" value={caForm.language} onChange={(e) => setCaForm((f) => ({ ...f, language: e.target.value }))}>
                      {ALL_INDIA_LANG_OPTIONS.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
                    </select>
                    <select
                      className="sv-select"
                      value={caForm.primary_source_name}
                      onChange={(e) => {
                        const chosen = OFFICIAL_SOURCES_PRESETS.find((x) => x.name === e.target.value);
                        setCaForm((f) => ({ ...f, primary_source_name: e.target.value, primary_source_url: chosen ? chosen.url : f.primary_source_url }));
                      }}
                    >
                      {OFFICIAL_SOURCES_PRESETS.map((s) => <option key={s.name} value={s.name}>{s.name}</option>)}
                    </select>
                    <input className="sv-input" placeholder="Official Source URL (auto-filled)" value={caForm.primary_source_url} onChange={(e) => setCaForm((f) => ({ ...f, primary_source_url: e.target.value }))} />
                  </div>
                  <button className="sv-btn sv-btn-primary" type="submit">Publish Live to Student App</button>
                </form>
                {caMsg && <div className="sv-alert sv-alert-info">{caMsg}</div>}
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong>Published &amp; Draft Articles ({caArticles.length})</strong>
                  <button className="sv-btn sv-btn-sm" onClick={() => void loadAdminCurrentAffairs()}>Refresh</button>
                </div>
                {caArticles.length === 0 ? (
                  <EmptyState title="No Current Affairs articles yet" description="Publish your first daily current affairs or exam notification above." />
                ) : (
                  caArticles.map((a) => (
                    <div key={String(a.id)} className="sv-card-subtle" style={{ padding: 12, display: "flex", justifyContent: "space-between", gap: 12, alignItems: "flex-start" }}>
                      <div>
                        <strong>{String(a.title)}</strong> <span className="sv-badge">{String(a.language).toUpperCase()}</span>{" "}
                        <span className="sv-badge sv-badge-primary">{a.is_published ? "PUBLISHED" : "DRAFT"}</span>
                        <p style={{ margin: "6px 0", fontSize: 13 }}>{String(a.summary)}</p>
                        <small>{String(a.primary_source_name)} · {String(a.published_date)}</small>
                      </div>
                      <div style={{ display: "flex", gap: 6 }}>
                        <button className="sv-btn sv-btn-sm" onClick={() => void actionCurrentAffairs(String(a.id), "toggle_publish")}>{a.is_published ? "Unpublish" : "Publish"}</button>
                        <button className="sv-btn sv-btn-sm" onClick={() => void actionCurrentAffairs(String(a.id), "delete")}>Delete</button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
            {section === "community_iq_admin" && (
              <div className="sv-grid" style={{ gap: 16 }}>
                {commIqMsg && <div className="sv-alert sv-alert-info">{commIqMsg}</div>}
                <form className="sv-card-subtle sv-grid" style={{ gap: 8, padding: 14 }} onSubmit={(e) => void createImportantQuestion(e)}>
                  <strong>Quick-Add Bilingual Important Question (AI Important Questions Hub)</strong>
                  <input className="sv-input" placeholder="Question (English)" value={iqForm.prompt_text} onChange={(e) => setIqForm((f) => ({ ...f, prompt_text: e.target.value }))} required />
                  <input className="sv-input" placeholder="Question (Hindi - optional)" value={iqForm.prompt_text_hi} onChange={(e) => setIqForm((f) => ({ ...f, prompt_text_hi: e.target.value }))} />
                  <div className="sv-grid sv-grid-3" style={{ gap: 8 }}>
                    <select className="sv-input" value={iqForm.difficulty} onChange={(e) => setIqForm((f) => ({ ...f, difficulty: e.target.value }))}>
                      <option value="easy">Easy</option>
                      <option value="medium">Medium</option>
                      <option value="hard">Hard</option>
                    </select>
                    <select className="sv-input" value={iqForm.question_type} onChange={(e) => setIqForm((f) => ({ ...f, question_type: e.target.value }))}>
                      <option value="mcq">Objective (MCQ)</option>
                      <option value="subjective">Subjective</option>
                    </select>
                    <select className="sv-input" value={iqForm.correct_option_key} onChange={(e) => setIqForm((f) => ({ ...f, correct_option_key: e.target.value }))}>
                      <option value="A">Correct: A</option>
                      <option value="B">Correct: B</option>
                      <option value="C">Correct: C</option>
                      <option value="D">Correct: D</option>
                    </select>
                  </div>
                  <div className="sv-grid sv-grid-2" style={{ gap: 8 }}>
                    <input className="sv-input" placeholder="Option A" value={iqForm.option_a} onChange={(e) => setIqForm((f) => ({ ...f, option_a: e.target.value }))} />
                    <input className="sv-input" placeholder="Option B" value={iqForm.option_b} onChange={(e) => setIqForm((f) => ({ ...f, option_b: e.target.value }))} />
                    <input className="sv-input" placeholder="Option C" value={iqForm.option_c} onChange={(e) => setIqForm((f) => ({ ...f, option_c: e.target.value }))} />
                    <input className="sv-input" placeholder="Option D" value={iqForm.option_d} onChange={(e) => setIqForm((f) => ({ ...f, option_d: e.target.value }))} />
                  </div>
                  <input className="sv-input" placeholder="Explanation (English)" value={iqForm.explanation} onChange={(e) => setIqForm((f) => ({ ...f, explanation: e.target.value }))} />
                  <input className="sv-input" placeholder="Explanation (Hindi)" value={iqForm.explanation_hi} onChange={(e) => setIqForm((f) => ({ ...f, explanation_hi: e.target.value }))} />
                  <button className="sv-btn sv-btn-primary" type="submit">Publish Important Question</button>
                </form>

                <div className="sv-card-subtle" style={{ padding: 14 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                    <strong>Recent Important Questions ({importantQs.length})</strong>
                    <button className="sv-btn sv-btn-sm" onClick={() => void loadAdminImportantQs()}>Refresh</button>
                  </div>
                  {importantQs.length === 0 ? (
                    <p style={{ margin: 0, fontSize: 13 }}>No important questions found yet.</p>
                  ) : (
                    importantQs.slice(0, 15).map((q) => (
                      <div key={String(q.id)} style={{ padding: "8px 0", borderBottom: "1px solid rgba(148,163,184,0.2)" }}>
                        <div style={{ fontSize: 13 }}><strong>[{String(q.difficulty).toUpperCase()}]</strong> {String(q.prompt_text)}</div>
                        {q.prompt_text_hi && <div style={{ fontSize: 12, opacity: 0.85 }}>{String(q.prompt_text_hi)}</div>}
                        <small>Answer: {String(q.correct_option_key)} · Status: {String(q.verification_status)}</small>
                      </div>
                    ))
                  )}
                </div>

                <div className="sv-card-subtle" style={{ padding: 14 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                    <strong>Student Community Doubt Moderation ({communityThreads.length})</strong>
                    <button className="sv-btn sv-btn-sm" onClick={() => void loadAdminCommunity()}>Refresh</button>
                  </div>
                  {communityThreads.length === 0 ? (
                    <EmptyState title="No community threads yet" description="Student doubts posted in the Android/Web Community tab will appear here for moderation." />
                  ) : (
                    communityThreads.map((t) => (
                      <div key={String(t.id)} style={{ padding: "10px 0", borderBottom: "1px solid rgba(148,163,184,0.2)", display: "flex", justifyContent: "space-between", gap: 12 }}>
                        <div>
                          <strong>{String(t.title)}</strong> {t.is_hidden && <span className="sv-badge">HIDDEN</span>} {t.is_resolved && <span className="sv-badge sv-badge-primary">RESOLVED</span>}
                          <p style={{ margin: "4px 0", fontSize: 12.5 }}>{String(t.body)}</p>
                          <small>{String(t.author_name)} ({String(t.author_email)}) · Replies: {String(t.reply_count)}</small>
                        </div>
                        <div style={{ display: "flex", gap: 6, flexShrink: 0, alignItems: "flex-start" }}>
                          <button className="sv-btn sv-btn-sm" onClick={() => void actionCommunityThread(String(t.id), "toggle_hide")}>{t.is_hidden ? "Unhide" : "Hide"}</button>
                          <button className="sv-btn sv-btn-sm" onClick={() => void actionCommunityThread(String(t.id), "toggle_resolve")}>{t.is_resolved ? "Reopen" : "Resolve"}</button>
                          <button className="sv-btn sv-btn-sm" onClick={() => void actionCommunityThread(String(t.id), "delete")}>Delete</button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}
            {section === "banners_contests" && (
              <div className="sv-grid" style={{ gap: 16 }}>
                <form className="sv-card-subtle sv-grid" style={{ gap: 8, padding: 14 }} onSubmit={(e) => void addHomeBanner(e)}>
                  <strong>Home Screen Slider Banner Manager (Android &amp; Web)</strong>
                  <div className="sv-grid sv-grid-2" style={{ gap: 8 }}>
                    <input className="sv-input" placeholder="Banner Title (e.g. BPSC & Bihar Board Free Crash Course)" value={bannerForm.title} onChange={(e) => setBannerForm((b) => ({ ...b, title: e.target.value }))} required />
                    <select className="sv-select" value={bannerForm.target_screen} onChange={(e) => setBannerForm((b) => ({ ...b, target_screen: e.target.value }))}>
                      {BANNER_TARGET_SCREENS.map((s) => <option key={s.value} value={s.value}>Open Screen: {s.label}</option>)}
                    </select>
                  </div>
                  <input className="sv-input" placeholder="Subtitle / Offer Tagline" value={bannerForm.subtitle} onChange={(e) => setBannerForm((b) => ({ ...b, subtitle: e.target.value }))} />
                  <div style={{ display: "grid", gridTemplateColumns: "1fr auto", gap: 8, alignItems: "center" }}>
                    <input className="sv-input" placeholder="Image URL paste karein (https://...) YA right side se Image upload karein" value={bannerForm.image_url} onChange={(e) => setBannerForm((b) => ({ ...b, image_url: e.target.value }))} required />
                    <label className="sv-btn sv-btn-sm" style={{ cursor: "pointer", whiteSpace: "nowrap" }}>
                      {uploadingBannerImg ? "Uploading Image..." : "Upload Banner Image"}
                      <input type="file" accept="image/png,image/jpeg,image/webp,.png,.jpg,.jpeg,.webp" style={{ display: "none" }} disabled={uploadingBannerImg} onChange={(e) => void handleBannerImgUpload(e)} />
                    </label>
                  </div>
                  {bannerForm.image_url && (
                    <img src={bannerForm.image_url} alt="Banner preview" style={{ maxHeight: 110, borderRadius: 8, objectFit: "cover", border: "1px solid var(--sv-border)" }} />
                  )}
                  <button className="sv-btn sv-btn-primary" type="submit">Publish Home Banner</button>
                </form>
                {bannerMsg && <div className="sv-alert sv-alert-info">{bannerMsg}</div>}
                <div className="sv-card-subtle" style={{ padding: 14 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                    <strong>Active Home Banners ({homeBanners.length})</strong>
                    <button className="sv-btn sv-btn-sm" onClick={() => void loadHomeBanners()}>Refresh</button>
                  </div>
                  {homeBanners.length === 0 ? (
                    <p style={{ margin: 0, fontSize: 13 }}>No custom Home banners published yet.</p>
                  ) : (
                    homeBanners.map((b) => (
                      <div key={String(b.id)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "8px 0", borderBottom: "1px solid rgba(148,163,184,0.2)" }}>
                        <div>
                          <strong>{String(b.title)}</strong>
                          <div style={{ fontSize: 12, opacity: 0.8 }}>{String(b.subtitle || "")} · {String(b.image_url)}</div>
                        </div>
                        <button className="sv-btn sv-btn-sm" onClick={() => void deleteHomeBanner(String(b.id))}>Delete</button>
                      </div>
                    ))
                  )}
                </div>
                <form className="sv-card-subtle sv-grid" style={{ gap: 8, padding: 14 }} onSubmit={(e) => void scheduleMonthlyLiveTest(e)}>
                  <strong>Schedule New Monthly Live Mega Prize Test (1-Day Advance Form Gate)</strong>
                  <input className="sv-input" value={monthlyLiveTitle} onChange={(e) => setMonthlyLiveTitle(e.target.value)} placeholder="Monthly Test Title" required />
                  <input className="sv-input" value={monthlyLivePrize1} onChange={(e) => setMonthlyLivePrize1(e.target.value)} placeholder="Rank 1 Cash Prize (INR)" required />
                  {monthlyLiveMsg && <div className="sv-alert sv-alert-info">{monthlyLiveMsg}</div>}
                  <button className="sv-btn sv-btn-primary" type="submit">Create Monthly Live Mega Prize Test</button>
                </form>
                <div className="sv-card-subtle" style={{ padding: 14 }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                    <strong>100% Topper Fee-Back Refund Claims ({feeRefundClaims.length})</strong>
                    <button className="sv-btn sv-btn-sm" onClick={() => void loadFeeRefundClaims()}>Load Claims</button>
                  </div>
                  {adminMutationMsg && <div className="sv-alert sv-alert-info">{adminMutationMsg}</div>}
                  {feeRefundClaims.length === 0 ? (
                    <p style={{ margin: 0, fontSize: 13 }}>No pending fee-back claims.</p>
                  ) : (
                    feeRefundClaims.map((c) => (
                      <div key={String(c.id)} style={{ padding: "8px 0", borderBottom: "1px solid rgba(148,163,184,0.2)", display: "flex", justifyContent: "space-between", gap: 10 }}>
                        <div>
                          <strong>{String(c.student_name)} · {String(c.exam_name)} ({String(c.score_or_rank)})</strong>
                          <div style={{ fontSize: 12 }}>Status: {String(c.status)} · Refund: ₹{String(c.refund_amount_inr || 0)}</div>
                        </div>
                        <div style={{ display: "flex", gap: 6 }}>
                          <button className="sv-btn sv-btn-sm sv-btn-primary" onClick={() => void reviewFeeRefundClaim(String(c.id), "approved")}>Approve</button>
                          <button className="sv-btn sv-btn-sm" onClick={() => void reviewFeeRefundClaim(String(c.id), "rejected")}>Reject</button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}
            {!["knowledge_db","exams","content","security","users","payments","all_india_hub","support_desk","current_affairs_admin","community_iq_admin","banners_contests","settings"].includes(section) && <EmptyState icon={<IconShield size={22}/>} title="This admin module needs additional implementation" description={`The ${section.replace("_"," ")} module has no complete admin workflow yet. It is not presented as working.`}/>}
          </div>
        )}
      </main>
    </div>
  );
};
