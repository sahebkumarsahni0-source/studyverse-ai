import React, { useEffect, useState } from "react";
import { api, AuthUser } from "../api/client";
import {
  BrandLogoMark,
  IconBell,
  IconBook,
  IconCalendar,
  IconChart,
  IconCheck,
  IconClipboard,
  IconFileText,
  IconFlame,
  IconGlobe,
  IconHome,
  IconMoon,
  IconPlay,
  IconSearch,
  IconSettings,
  IconSparkles,
  IconSun,
  IconTrophy,
  IconUsers,
  IconWallet,
} from "../components/Icons";
import { EmptyState, MiniBarChart, ProgressRing, SectionHeader, SkeletonBlock, StatCard } from "../components/UIPrimitives";
import { AITeacherPage } from "./AITeacherPage";
import { CBTMockTest } from "./CBTMockTest";
import { ReferAndEarnPage } from "./ReferAndEarnPage";
import { PartBtoFWorkspace } from "./PartBtoFWorkspace";
import { NotificationsPage } from "./NotificationsPage";
import { TopperCoachPage } from "./TopperCoachPage";

type Section =
  | "dashboard"
  | "topper_coach"
  | "search"
  | "my_learning"
  | "ai_teacher"
  | "answer_checker"
  | "mock_test"
  | "question_bank"
  | "notes"
  | "planner"
  | "affairs"
  | "community"
  | "analytics"
  | "rewards"
  | "videos"
  | "notifications"
  | "settings";

interface StudentPortalProps {
  user: AuthUser;
  onLogout: () => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
}

const SIDE_ITEMS: Array<{ id: Section; label: string; icon: React.ReactNode }> = [
  { id: "dashboard", label: "Dashboard", icon: <IconHome size={16} /> },
  { id: "topper_coach", label: "AI Topper Coach", icon: <IconTrophy size={16} /> },
  { id: "search", label: "Search", icon: <IconSearch size={16} /> },
  { id: "my_learning", label: "My Learning", icon: <IconBook size={16} /> },
  { id: "ai_teacher", label: "AI Teacher", icon: <IconSparkles size={16} /> },
  { id: "answer_checker", label: "Answer Checker", icon: <IconCheck size={16} /> },
  { id: "mock_test", label: "Mock Test", icon: <IconClipboard size={16} /> },
  { id: "question_bank", label: "Question Bank", icon: <IconTrophy size={16} /> },
  { id: "notes", label: "Notes", icon: <IconFileText size={16} /> },
  { id: "planner", label: "Study Planner", icon: <IconCalendar size={16} /> },
  { id: "affairs", label: "Current Affairs", icon: <IconGlobe size={16} /> },
  { id: "community", label: "Community", icon: <IconUsers size={16} /> },
  { id: "analytics", label: "Analytics", icon: <IconChart size={16} /> },
  { id: "rewards", label: "Rewards & Wallet", icon: <IconWallet size={16} /> },
  { id: "settings", label: "Settings", icon: <IconSettings size={16} /> },
];

export const StudentPortal: React.FC<StudentPortalProps> = ({ user, onLogout, theme, onToggleTheme }) => {
  const [section, setSection] = useState<Section>("dashboard");
  const [loading, setLoading] = useState(true);
  const [searchText, setSearchText] = useState("");
  const [searchType, setSearchType] = useState<"all" | "exams" | "topics" | "questions" | "pyq">("all");
  const [searchBusy, setSearchBusy] = useState(false);
  const [searchErr, setSearchErr] = useState("");
  const [searchResults, setSearchResults] = useState<{ exams: any[]; topics: any[]; questions: any[] }>({
    exams: [],
    topics: [],
    questions: [],
  });
  const [hasSearched, setHasSearched] = useState(false);

  const [selectedExam, setSelectedExam] = useState("Select Your Exam");
  const [exams, setExams] = useState<Array<{ id: string; name: string; name_hi?: string; slug: string }>>([]);
  const [notes, setNotes] = useState<Array<{ id: string; title: string; body: string; sync_version: number }>>([]);
  const [plans, setPlans] = useState<Array<{ id: string; title: string; tasks: Array<{ id: string; title: string; scheduled_date: string; is_completed: boolean; is_rest_day: boolean }> }>>([]);
  const [articles, setArticles] = useState<Array<{ id: string; title: string; summary: string; primary_source_name: string; published_date: string }>>([]);
  const [notifs, setNotifs] = useState<Array<{ id: string; title: string; body: string; is_read: boolean }>>([]);
  const [mastery, setMastery] = useState<Array<{ id: string; topic_name: string; accuracy_pct: string | null; classification: string }>>([]);
  const [threads, setThreads] = useState<Array<{ id: string; title: string; body: string; is_resolved: boolean; reply_count: number }>>([]);
  const [wallet, setWallet] = useState<Record<string, string>>({});

  // Notes form
  const [noteTitle, setNoteTitle] = useState("");
  const [noteBody, setNoteBody] = useState("");
  const [noteMsg, setNoteMsg] = useState<string | null>(null);

  // Community doubt form
  const [doubtTitle, setDoubtTitle] = useState("");
  const [doubtBody, setDoubtBody] = useState("");
  const [doubtMsg, setDoubtMsg] = useState<string | null>(null);

  // Answer checker state
  const [submissions, setSubmissions] = useState<any[]>([]);
  const [descPrompt, setDescPrompt] = useState("");
  const [descAnswer, setDescAnswer] = useState("");
  const [descMaxMarks, setDescMaxMarks] = useState(10);
  const [descBusy, setDescBusy] = useState(false);
  const [descResult, setDescResult] = useState<any>(null);
  const [descErr, setDescErr] = useState("");

  // Settings / profile state (exact backend fields for apps.personalization)
  const [profileForm, setProfileForm] = useState({
    selected_exam: "",
    class_or_board: "",
    selected_subjects: [] as string[],
    preferred_language: (user as any).preferred_language || "hi",
    daily_study_minutes: 120,
    exam_date: "",
  });
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [profileLoaded, setProfileLoaded] = useState(false);
  const [profileMsg, setProfileMsg] = useState<string | null>(null);
  const [accountMsg, setAccountMsg] = useState<string | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState("");

  const loadAll = async () => {
    setLoading(true);
    const [eR, nR, pR, aR, nfR, mR, tR, wR] = await Promise.allSettled([
      api.examCategories(),
      api.notes(),
      api.studyPlans(),
      api.currentAffairs(),
      api.notifications(),
      api.mastery(),
      api.communityThreads(),
      api.wallet(),
    ]);
    if (eR.status === "fulfilled" && eR.value.success) {
      const list = eR.value.data?.categories || [];
      setExams(list);
      if (list.length && selectedExam === "Select Your Exam") setSelectedExam(list[0].name);
    }
    if (nR.status === "fulfilled" && nR.value.success) setNotes(nR.value.data?.notes || []);
    if (pR.status === "fulfilled" && pR.value.success) setPlans(pR.value.data?.plans || []);
    if (aR.status === "fulfilled" && aR.value.success) setArticles(aR.value.data?.articles || []);
    if (nfR.status === "fulfilled" && nfR.value.success) setNotifs(nfR.value.data?.notifications || []);
    if (mR.status === "fulfilled" && mR.value.success) setMastery(mR.value.data?.mastery || []);
    if (tR.status === "fulfilled" && tR.value.success) setThreads(tR.value.data?.threads || []);
    if (wR.status === "fulfilled" && wR.value.success) setWallet(wR.value.data?.balances || {});
    setLoading(false);
  };

  const loadStudentProfile = async () => {
    try {
      const r = await api.get<any>("/api/v1/personalization/profile/");
      if (r.success && r.data) {
        const selExam = String(r.data.selected_exam || "");
        const clsBoard = String(r.data.class_or_board || "");
        const subjects = Array.isArray(r.data.selected_subjects) ? r.data.selected_subjects : [];
        setProfileForm((f) => ({
          ...f,
          selected_exam: selExam,
          class_or_board: clsBoard,
          selected_subjects: subjects,
          daily_study_minutes: Number(r.data.daily_study_minutes || f.daily_study_minutes),
          exam_date: r.data.exam_date || "",
        }));
        if (selExam || clsBoard) {
          setSelectedExam([clsBoard, selExam].filter(Boolean).join(" · "));
        } else {
          setShowOnboarding(true);
        }
      }
    } catch {}
    setProfileLoaded(true);
  };

  useEffect(() => {
    loadAll();
    void loadStudentProfile();
  }, []);

  useEffect(() => {
    if (section === "answer_checker") {
      api.get<any>("/api/v1/answer-checker/submissions/").then((r) => {
        if (r.success) setSubmissions(r.data?.submissions || []);
      }).catch(() => {});
    }
    if (section === "settings") {
      void loadStudentProfile();
    }
  }, [section]);

  const runSearch = async (e?: React.FormEvent, nextType?: typeof searchType) => {
    if (e) e.preventDefault();
    const q = searchText.trim();
    const t = nextType || searchType;
    if (nextType) setSearchType(nextType);
    setSection("search");
    if (q.length < 2) {
      setSearchErr("Kam se kam 2 akshar type karein.");
      setSearchResults({ exams: [], topics: [], questions: [] });
      setHasSearched(false);
      return;
    }
    setSearchBusy(true);
    setSearchErr("");
    setHasSearched(true);
    try {
      const r = await api.get<any>(`/api/v1/search/?q=${encodeURIComponent(q)}&type=${encodeURIComponent(t)}`);
      if (r.success) {
        setSearchResults({
          exams: r.data?.exams || [],
          topics: r.data?.topics || [],
          questions: r.data?.questions || [],
        });
      } else {
        setSearchErr(r.error?.message || "Search failed.");
      }
    } catch {
      setSearchErr("Search backend se connect nahi ho paya.");
    } finally {
      setSearchBusy(false);
    }
  };

  const saveNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!noteTitle.trim()) return;
    setNoteMsg(null);
    const res = await api.post("/api/v1/notes/", { title: noteTitle, body: noteBody });
    if (res.success) {
      setNoteTitle("");
      setNoteBody("");
      setNoteMsg("Note saved to database!");
      loadAll();
    } else {
      setNoteMsg(res.error?.message || "Could not save note.");
    }
  };

  const postDoubt = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!doubtTitle.trim()) return;
    setDoubtMsg(null);
    const res = await api.post("/api/v1/community/threads/", { title: doubtTitle, body: doubtBody });
    if (res.success) {
      setDoubtTitle("");
      setDoubtBody("");
      setDoubtMsg("Aapka doubt post ho gaya!");
      loadAll();
    } else {
      setDoubtMsg(res.error?.message || "Doubt post nahi ho paya.");
    }
  };

  const evaluateDescriptive = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!descPrompt.trim() || !descAnswer.trim()) return;
    setDescBusy(true);
    setDescErr("");
    setDescResult(null);
    try {
      const r = await api.post<any>("/api/v1/ai-teacher/evaluate-descriptive/", {
        question_text: descPrompt,
        student_answer: descAnswer,
        max_marks: descMaxMarks,
      });
      if (r.success) setDescResult(r.data);
      else setDescErr(r.error?.message || "Evaluation failed.");
    } catch {
      setDescErr("Answer evaluation API unavailable.");
    } finally {
      setDescBusy(false);
    }
  };

  const toggleSubject = (subj: string) => {
    setProfileForm((f) => ({
      ...f,
      selected_subjects: f.selected_subjects.includes(subj)
        ? f.selected_subjects.filter((s) => s !== subj)
        : [...f.selected_subjects, subj],
    }));
  };

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileMsg(null);
    const r = await api.patch("/api/v1/personalization/profile/", {
      selected_exam: profileForm.selected_exam,
      class_or_board: profileForm.class_or_board,
      selected_subjects: profileForm.selected_subjects,
      daily_study_minutes: profileForm.daily_study_minutes,
      exam_date: profileForm.exam_date || null,
    });
    if (r.success) {
      setSelectedExam([profileForm.class_or_board, profileForm.selected_exam].filter(Boolean).join(" · ") || "Select Your Exam");
      setProfileMsg("Aapki Class / Board / Exam profile save ho gayi!");
      setShowOnboarding(false);
    } else {
      setProfileMsg(r.error?.message || "Could not update profile.");
    }
  };

  const exportMyData = async () => {
    setAccountMsg(null);
    const r = await api.get<any>("/api/v1/accounts/export/");
    if (r.success) {
      const blob = new Blob([JSON.stringify(r.data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "studyverse_my_data.json";
      a.click();
      URL.revokeObjectURL(url);
      setAccountMsg("Aapka data JSON file mein download ho gaya.");
    } else {
      setAccountMsg(r.error?.message || "Data export failed.");
    }
  };

  const requestDeletion = async () => {
    if (deleteConfirm.trim().toUpperCase() !== "DELETE") {
      setAccountMsg('Confirmation ke liye box mein "DELETE" likhein.');
      return;
    }
    const r = await api.post<any>("/api/v1/accounts/delete-request/", { confirm: true });
    if (r.success) {
      setAccountMsg(r.data?.message || "Account deletion request submitted.");
      setDeleteConfirm("");
    } else {
      setAccountMsg(r.error?.message || "Could not submit deletion request.");
    }
  };

  const displayName = user.full_name || user.email.split("@")[0];
  const completedTasks = plans.reduce((acc, p) => acc + p.tasks.filter((t) => t.is_completed).length, 0);
  const totalTasks = plans.reduce((acc, p) => acc + p.tasks.length, 0);
  const taskPct = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;
  const unreadNotifs = notifs.filter((n) => !n.is_read).length;

  const avgAccuracy = mastery.length
    ? Math.round(mastery.reduce((acc, m) => acc + Number(m.accuracy_pct || 0), 0) / mastery.length)
    : 0;

  return (
    <div style={{ display: "grid", gridTemplateColumns: "245px minmax(0, 1fr)", minHeight: "100vh" }} className="sv-app-shell">
      <aside style={{ background: "var(--sv-navy)", color: "#E2E8F0", padding: "18px 12px", display: "flex", flexDirection: "column", justifyContent: "space-between", position: "sticky", top: 0, height: "100vh", overflowY: "auto" }} className="sv-app-side">
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "4px 10px 20px" }}>
            <BrandLogoMark size={30} />
            <span style={{ fontFamily: "var(--sv-font-display)", fontWeight: 800, fontSize: 16, color: "#FFF" }}>
              STUDYVERSE <span style={{ color: "#5EEAD4" }}>AI</span>
            </span>
          </div>
          <div className="sv-side-nav" style={{ display: "grid", gap: 3 }}>
            {SIDE_ITEMS.map((it) => {
              const active = section === it.id;
              return (
                <button
                  key={it.id}
                  onClick={() => setSection(it.id)}
                  style={{
                    width: "100%",
                    display: "flex",
                    alignItems: "center",
                    gap: 11,
                    padding: "10px 12px",
                    borderRadius: 11,
                    border: "none",
                    cursor: "pointer",
                    background: active ? "var(--sv-gradient-brand)" : "transparent",
                    color: active ? "#FFFFFF" : "#94A3B8",
                    fontWeight: active ? 700 : 500,
                    fontSize: 13.5,
                    textAlign: "left",
                  }}
                >
                  {it.icon}
                  <span>{it.label}</span>
                </button>
              );
            })}
          </div>
        </div>
        <button
          onClick={onLogout}
          style={{ marginTop: 18, width: "100%", padding: "10px 12px", borderRadius: 11, border: "1px solid rgba(248,113,113,0.35)", background: "rgba(220,38,38,0.12)", color: "#FCA5A5", fontWeight: 700, cursor: "pointer" }}
        >
          Logout
        </button>
      </aside>

      <div style={{ display: "flex", flexDirection: "column", minWidth: 0 }}>
        <header className="sv-portal-header" style={{ minHeight: 62, background: "var(--sv-surface)", borderBottom: "1px solid var(--sv-border)", padding: "8px 20px", display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, position: "sticky", top: 0, zIndex: 40 }}>
          <form onSubmit={(e) => void runSearch(e)} style={{ position: "relative", flex: 1, maxWidth: 460, display: "flex", gap: 8 }}>
            <div style={{ position: "relative", flex: 1 }}>
              <input
                className="sv-input"
                style={{ paddingLeft: 38, borderRadius: 999, background: "var(--sv-surface-2)" }}
                placeholder="Search exams, topics, PYQs (press Enter)..."
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
              />
              <span style={{ position: "absolute", left: 13, top: "50%", transform: "translateY(-50%)", color: "var(--sv-text-muted)" }}>
                <IconSearch size={16} />
              </span>
            </div>
            <button type="submit" className="sv-btn sv-btn-sm sv-btn-primary">Search</button>
          </form>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <button className="sv-btn sv-btn-sm" onClick={onToggleTheme} title="Toggle Theme">
              {theme === "light" ? <IconMoon size={16} /> : <IconSun size={16} />}
            </button>
            <button className="sv-btn sv-btn-sm" onClick={() => setSection("notifications")} style={{ position: "relative" }}>
              <IconBell size={16} />
              {unreadNotifs > 0 && (
                <span style={{ position: "absolute", top: -4, right: -4, background: "#DC2626", color: "#FFF", borderRadius: 999, fontSize: 10, padding: "1px 5px", fontWeight: 700 }}>
                  {unreadNotifs}
                </span>
              )}
            </button>
            <div style={{ display: "flex", alignItems: "center", gap: 8, paddingLeft: 8, borderLeft: "1px solid var(--sv-border)" }}>
              <div style={{ width: 34, height: 34, borderRadius: "50%", background: "var(--sv-gradient-brand)", color: "#FFF", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 800 }}>
                {displayName.charAt(0).toUpperCase()}
              </div>
              <div style={{ lineHeight: 1.2 }}>
                <div style={{ fontWeight: 700, fontSize: 13 }}>{displayName}</div>
                <div style={{ fontSize: 11, color: "var(--sv-text-muted)" }}>Student</div>
              </div>
            </div>
          </div>
        </header>

        <main className="sv-portal-main" style={{ padding: 18, display: "grid", gap: 14 }}>
          {section === "dashboard" && (
            <div className="sv-fade-in sv-grid" style={{ gap: 18 }}>
              <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr) 270px", gap: 16 }} className="sv-dash-top">
                <div className="sv-card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
                  <div>
                    <h2 style={{ fontSize: 24, marginBottom: 4 }}>Good Morning, {displayName}!</h2>
                    <p style={{ margin: "0 0 10px", color: "var(--sv-text-muted)", fontSize: 13.5 }}>Keep learning and achieve your goals!</p>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}><span className="sv-badge sv-badge-amber"><IconFlame size={13} /> Active Study Session</span><button className="sv-btn sv-btn-primary sv-btn-sm" onClick={() => setSection("topper_coach")}>Start AI Topper Coach →</button></div>
                  </div>
                  <ProgressRing percent={taskPct} size={86} stroke={9} color="#6D28D9" label="Goal" />
                </div>

                <div style={{ background: "var(--sv-gradient-brand)", color: "#FFF", borderRadius: "var(--sv-radius-lg)", padding: 20, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: 12, opacity: 0.85, fontWeight: 600 }}>Your Exam</span>
                    <button onClick={() => setShowOnboarding(true)} style={{ background: "rgba(255,255,255,0.2)", color: "#FFF", border: "none", borderRadius: 999, padding: "4px 10px", fontSize: 11.5, cursor: "pointer", fontWeight: 700 }}>
                      Change
                    </button>
                  </div>
                  <div style={{ fontSize: 20, fontWeight: 800, marginTop: 8 }}>{selectedExam}</div>
                </div>
              </div>

              {loading ? (
                <div className="sv-grid-4">{[1, 2, 3, 4].map((i) => <div key={i} className="sv-card"><SkeletonBlock height={68} /></div>)}</div>
              ) : (
                <div className="sv-grid-4">
                  <StatCard label="Saved Notes" value={notes.length} sub="Synced notebooks" icon={<IconFileText size={18} />} accent="blue" />
                  <StatCard label="Study Tasks Done" value={`${completedTasks}/${totalTasks}`} sub={totalTasks ? `${taskPct}% complete` : "Add a study plan"} icon={<IconCalendar size={18} />} accent="teal" />
                  <StatCard label="Wallet Balance" value={`₹${wallet.INR || "0.00"}`} sub="Refer & Earn ₹1,000" icon={<IconWallet size={18} />} accent="amber" />
                  <StatCard label="Avg Accuracy" value={`${avgAccuracy}%`} sub={mastery.length ? `${mastery.length} topics tracked` : "Take a mock test"} icon={<IconChart size={18} />} accent="primary" />
                </div>
              )}

              <div className="sv-card">
                <h3 style={{ fontSize: 16, marginBottom: 14 }}>Quick Access</h3>
                <div className="sv-quick-grid">
                  {[
                    { label: "AI Teacher", icon: <IconSparkles size={18} />, go: "ai_teacher" as Section, bg: "#EFF6FF", fg: "#2563EB" },
                    { label: "Answer Check", icon: <IconCheck size={18} />, go: "answer_checker" as Section, bg: "#FEF3C7", fg: "#D97706" },
                    { label: "Mock Test", icon: <IconClipboard size={18} />, go: "mock_test" as Section, bg: "#ECFDF5", fg: "#059669" },
                    { label: "PYQ Bank", icon: <IconTrophy size={18} />, go: "question_bank" as Section, bg: "#FEF2F2", fg: "#DC2626" },
                    { label: "Notes", icon: <IconFileText size={18} />, go: "notes" as Section, bg: "#F5F3FF", fg: "#6D28D9" },
                    { label: "Planner", icon: <IconCalendar size={18} />, go: "planner" as Section, bg: "#FFF7ED", fg: "#EA580C" },
                    { label: "Affairs", icon: <IconGlobe size={18} />, go: "affairs" as Section, bg: "#ECFEFF", fg: "#0891B2" },
                    { label: "Search", icon: <IconSearch size={18} />, go: "search" as Section, bg: "#EEF2FF", fg: "#4F46E5" },
                  ].map((q) => (
                    <button key={q.label} onClick={() => setSection(q.go)} className="sv-card-subtle sv-card-hover sv-quick-card" style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6, padding: "10px 8px", cursor: "pointer" }}>
                      <span style={{ width: 40, height: 40, borderRadius: 12, background: q.bg, color: q.fg, display: "flex", alignItems: "center", justifyContent: "center" }}>{q.icon}</span>
                      <span style={{ fontSize: 12, fontWeight: 700 }}>{q.label}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="sv-grid-2">
                <div className="sv-card">
                  <SectionHeader title="Your Performance" subtitle="Live topic accuracy from backend" />
                  {mastery.length > 0 ? (
                    <MiniBarChart items={mastery.slice(0, 5).map((m) => ({ label: m.topic_name.slice(0, 10), value: Number(m.accuracy_pct || 0) }))} />
                  ) : (
                    <EmptyState icon={<IconChart size={22} />} title="No test analytics yet" description="Attempt a CBT Mock Test to see your real score ring and subject bars." action={<button className="sv-btn sv-btn-primary sv-btn-sm" onClick={() => setSection("mock_test")}>Start Mock Test</button>} />
                  )}
                </div>

                <div className="sv-card">
                  <SectionHeader title="Recent Current Affairs" subtitle="Verified updates from DB" />
                  {articles.length > 0 ? (
                    <div className="sv-grid" style={{ gap: 8 }}>
                      {articles.slice(0, 3).map((a) => (
                        <div key={a.id} className="sv-card-subtle">
                          <div style={{ fontWeight: 700, fontSize: 13.5 }}>{a.title}</div>
                          <div style={{ fontSize: 12, color: "var(--sv-text-muted)" }}>{a.primary_source_name} • {a.published_date}</div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <EmptyState icon={<IconGlobe size={22} />} title="No current affairs published yet" description="Admin will publish daily verified exam digests here." />
                  )}
                </div>
              </div>
            </div>
          )}

          {section === "search" && (
            <div className="sv-card sv-fade-in">
              <SectionHeader title="Search Exams, Topics & PYQs" subtitle="Live paginated search connected to /api/v1/search/ (PYQs separated from AI questions)" />
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 14 }}>
                {(["all", "exams", "topics", "questions", "pyq"] as const).map((t) => (
                  <button key={t} className={`sv-btn sv-btn-sm ${searchType === t ? "sv-btn-primary" : ""}`} onClick={() => void runSearch(undefined, t)}>
                    {t === "pyq" ? "Verified PYQs" : t.charAt(0).toUpperCase() + t.slice(1)}
                  </button>
                ))}
              </div>
              {searchErr && <div className="sv-alert sv-alert-warn">{searchErr}</div>}
              {searchBusy && <p style={{ color: "var(--sv-text-muted)" }}>Searching database…</p>}
              {!searchBusy && hasSearched && (
                <div className="sv-grid" style={{ gap: 14 }}>
                  {searchResults.exams.length > 0 && (
                    <div>
                      <h4>Exams ({searchResults.exams.length})</h4>
                      <div className="sv-grid-2" style={{ gap: 8 }}>
                        {searchResults.exams.map((ex) => (
                          <div key={ex.id} className="sv-card-subtle">
                            <strong>{ex.name}</strong>
                            <div style={{ fontSize: 12, color: "var(--sv-text-muted)" }}>{ex.name_hi || ex.slug}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {searchResults.topics.length > 0 && (
                    <div>
                      <h4>Topics ({searchResults.topics.length})</h4>
                      <div className="sv-grid-2" style={{ gap: 8 }}>
                        {searchResults.topics.map((tp) => (
                          <div key={tp.id} className="sv-card-subtle">
                            <strong>{tp.name}</strong>
                            <div style={{ fontSize: 12, color: "var(--sv-text-muted)" }}>{tp.subject} · {tp.chapter} · {tp.exam_slug}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {searchResults.questions.length > 0 && (
                    <div>
                      <h4>Questions ({searchResults.questions.length})</h4>
                      <div className="sv-grid" style={{ gap: 8 }}>
                        {searchResults.questions.map((q) => (
                          <div key={q.id} className="sv-card-subtle">
                            <strong>{q.prompt_text}</strong>
                            <div style={{ fontSize: 12, color: "var(--sv-text-muted)" }}>{q.source_type || q.subject_name || ""}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {!searchResults.exams.length && !searchResults.topics.length && !searchResults.questions.length && (
                    <EmptyState title="No matching records found" description="Try another keyword, or ask Admin to publish exams/questions first." />
                  )}
                </div>
              )}
              {!hasSearched && !searchBusy && (
                <EmptyState icon={<IconSearch size={22} />} title="Search across STUDYVERSE" description="Type at least 2 characters in the search bar above and click Search." />
              )}
            </div>
          )}

          {section === "answer_checker" && (
            <div className="sv-grid-2 sv-fade-in">
              <div className="sv-card">
                <SectionHeader title="Descriptive Answer Evaluator" subtitle="Real backend rubric evaluation (AI-estimated feedback with disclaimer)" />
                <form onSubmit={(e) => void evaluateDescriptive(e)} className="sv-grid" style={{ gap: 10 }}>
                  <input className="sv-input" placeholder="Question (e.g. Explain Federalism in India)" value={descPrompt} onChange={(e) => setDescPrompt(e.target.value)} required />
                  <textarea className="sv-textarea" rows={6} placeholder="Apna answer yahan likhein..." value={descAnswer} onChange={(e) => setDescAnswer(e.target.value)} required />
                  <div style={{ display: "flex", gap: 10, alignItems: "end" }}>
                    <div>
                      <label className="sv-label">Max Marks</label>
                      <input className="sv-input" type="number" min={1} max={100} value={descMaxMarks} onChange={(e) => setDescMaxMarks(Number(e.target.value))} />
                    </div>
                    <button className="sv-btn sv-btn-primary" type="submit" disabled={descBusy}>{descBusy ? "Evaluating…" : "Evaluate Answer"}</button>
                  </div>
                </form>
                {descErr && <div className="sv-alert sv-alert-warn" style={{ marginTop: 12 }}>{descErr}</div>}
                {descResult && (
                  <div className="sv-card-subtle" style={{ marginTop: 14 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <strong>Estimated Score: {String(descResult.score_awarded ?? "—")} / {String(descResult.max_score ?? descMaxMarks)}</strong>
                      <span className="sv-badge sv-badge-amber">AI Estimate</span>
                    </div>
                    <p style={{ margin: "8px 0 4px", fontSize: 13, whiteSpace: "pre-wrap" }}>{String(descResult.feedback || "Feedback saved.")}</p>
                    {descResult.disclaimer && <small style={{ color: "var(--sv-text-muted)" }}>{String(descResult.disclaimer)}</small>}
                  </div>
                )}
              </div>

              <div className="sv-card">
                <SectionHeader title="Handwritten OCR Submissions" subtitle="Live records from /api/v1/answer-checker/submissions/" />
                {submissions.length ? submissions.map((s) => (
                  <div key={s.id} className="sv-card-subtle" style={{ marginBottom: 8 }}>
                    <strong>{s.prompt_text || "Handwritten Submission"}</strong>
                    <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 4 }}>
                      Status: {s.status} · OCR: {s.ocr_status}
                    </div>
                    {Array.isArray(s.evaluations) && s.evaluations.length > 0 && (
                      <div style={{ marginTop: 6, fontSize: 12.5 }}>
                        Latest score: <strong>{s.evaluations[0].score_awarded}/{s.evaluations[0].max_score}</strong>
                      </div>
                    )}
                  </div>
                )) : (
                  <EmptyState icon={<IconCheck size={22} />} title="No handwritten submissions yet" description="Typed answers can be evaluated on the left. Uploaded handwritten sheets appear here with OCR confidence gating." />
                )}
              </div>
            </div>
          )}

          {section === "topper_coach" && <TopperCoachPage onOpenOnboarding={() => setShowOnboarding(true)} />}
          {section === "ai_teacher" && <AITeacherPage studentContext={profileForm} />}
          {section === "mock_test" && <CBTMockTest />}
          {section === "rewards" && <ReferAndEarnPage />}
          {section === "my_learning" && <PartBtoFWorkspace initialTab="diagnostic" />}
          {section === "question_bank" && <PartBtoFWorkspace initialTab="questions" />}

          {section === "notes" && (
            <div className="sv-grid-2 sv-fade-in">
              <div className="sv-card">
                <SectionHeader title="Create Note" subtitle="Saves directly to your account" />
                <form onSubmit={saveNote} className="sv-grid" style={{ gap: 12 }}>
                  <input className="sv-input" value={noteTitle} onChange={(e) => setNoteTitle(e.target.value)} placeholder="Title" required />
                  <textarea className="sv-textarea" rows={5} value={noteBody} onChange={(e) => setNoteBody(e.target.value)} placeholder="Write your revision notes..." />
                  {noteMsg && <div className="sv-alert sv-alert-info">{noteMsg}</div>}
                  <button className="sv-btn sv-btn-primary" type="submit">Save Note</button>
                </form>
              </div>
              <div className="sv-card">
                <SectionHeader title={`My Notes (${notes.length})`} />
                {notes.length ? notes.map((n) => (
                  <div key={n.id} className="sv-card-subtle" style={{ marginBottom: 8 }}>
                    <strong>{n.title}</strong>
                    <p style={{ margin: "4px 0 0", fontSize: 13 }}>{n.body}</p>
                  </div>
                )) : <EmptyState title="No notes yet" description="Add your first note from the form." />}
              </div>
            </div>
          )}

          {section === "planner" && <PartBtoFWorkspace initialTab="planner" />}

          {section === "affairs" && (
            <div className="sv-card sv-fade-in">
              <SectionHeader title="Current Affairs" />
              {articles.length ? articles.map((a) => (
                <div key={a.id} className="sv-card-subtle" style={{ marginBottom: 10 }}>
                  <strong>{a.title}</strong>
                  <p style={{ margin: "4px 0 0", fontSize: 13 }}>{a.summary}</p>
                </div>
              )) : <EmptyState title="No current affairs published" description="Admin can publish verified digests from Admin Panel." />}
            </div>
          )}

          {section === "community" && (
            <div className="sv-grid-2 sv-fade-in">
              <div className="sv-card">
                <SectionHeader title="Ask a Doubt" subtitle="Posts directly to your study community" />
                <form onSubmit={(e) => void postDoubt(e)} className="sv-grid" style={{ gap: 10 }}>
                  <input className="sv-input" placeholder="Doubt title (e.g. Article 370 vs 371?)" value={doubtTitle} onChange={(e) => setDoubtTitle(e.target.value)} required />
                  <textarea className="sv-textarea" rows={4} placeholder="Apna sawaal detail mein likhein..." value={doubtBody} onChange={(e) => setDoubtBody(e.target.value)} />
                  {doubtMsg && <div className="sv-alert sv-alert-info">{doubtMsg}</div>}
                  <button className="sv-btn sv-btn-primary" type="submit">Post Doubt</button>
                </form>
              </div>
              <div className="sv-card">
                <SectionHeader title={`Community Discussions (${threads.length})`} />
                {threads.length ? threads.map((t) => (
                  <div key={t.id} className="sv-card-subtle" style={{ marginBottom: 10 }}>
                    <strong>{t.title}</strong>
                    <p style={{ margin: "4px 0 0", fontSize: 13 }}>{t.body}</p>
                    <small style={{ color: "var(--sv-text-muted)" }}>{t.reply_count} replies · {t.is_resolved ? "Resolved" : "Open"}</small>
                  </div>
                )) : <EmptyState title="No discussions yet" description="Post your first doubt using the form on the left." />}
              </div>
            </div>
          )}

          {section === "analytics" && <PartBtoFWorkspace initialTab="performance" />}

          {section === "videos" && (
            <div className="sv-card sv-fade-in">
              <SectionHeader title="Video Learning" />
              <EmptyState icon={<IconPlay size={22} />} title="Video library ready" description="Configure S3 & FFmpeg worker in Admin Panel to stream lessons." />
            </div>
          )}

          {section === "notifications" && <NotificationsPage />}

          {section === "settings" && (
            <div className="sv-grid sv-fade-in" style={{ gap: 16 }}>
              <div className="sv-grid-2">
                <div className="sv-card">
                  <SectionHeader title="Study Profile & Onboarding" subtitle="Personalizes your AI Teacher, Diagnostic & Daily Planner" />
                  <form onSubmit={(e) => void saveProfile(e)} className="sv-grid" style={{ gap: 10 }}>
                    <div>
                      <label className="sv-label">Preferred Language</label>
                      <select className="sv-select" value={profileForm.preferred_language} onChange={(e) => setProfileForm((f) => ({ ...f, preferred_language: e.target.value }))}>
                        <option value="hi">Hindi / Hinglish</option>
                        <option value="en">English</option>
                      </select>
                    </div>
                    <div className="sv-grid-2" style={{ gap: 10 }}>
                      <div>
                        <label className="sv-label">Class / Board</label>
                        <input className="sv-input" placeholder="e.g. Class 10 - Bihar Board / CBSE" value={profileForm.class_or_board} onChange={(e) => setProfileForm((f) => ({ ...f, class_or_board: e.target.value }))} />
                      </div>
                      <div>
                        <label className="sv-label">Target Exam / Goal</label>
                        <input className="sv-input" placeholder="e.g. Board Exam 2026 / BPSC / SSC" value={profileForm.selected_exam} onChange={(e) => setProfileForm((f) => ({ ...f, selected_exam: e.target.value }))} />
                      </div>
                    </div>
                    <div>
                      <label className="sv-label">Subjects</label>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                        {["Maths", "Science", "Social Science", "Hindi", "English", "Sanskrit", "Physics", "Chemistry", "Biology", "GK / GS", "Reasoning"].map((s) => (
                          <button type="button" key={s} className={`sv-btn sv-btn-sm ${profileForm.selected_subjects.includes(s) ? "sv-btn-primary" : ""}`} onClick={() => toggleSubject(s)}>{s}</button>
                        ))}
                      </div>
                    </div>
                    <div className="sv-grid-2" style={{ gap: 10 }}>
                      <div>
                        <label className="sv-label">Daily Study Minutes</label>
                        <input className="sv-input" type="number" min={15} max={720} value={profileForm.daily_study_minutes} onChange={(e) => setProfileForm((f) => ({ ...f, daily_study_minutes: Number(e.target.value) }))} />
                      </div>
                      <div>
                        <label className="sv-label">Target Exam Date</label>
                        <input className="sv-input" type="date" value={profileForm.exam_date} onChange={(e) => setProfileForm((f) => ({ ...f, exam_date: e.target.value }))} />
                      </div>
                    </div>
                    {profileMsg && <div className="sv-alert sv-alert-info">{profileMsg}</div>}
                    <button className="sv-btn sv-btn-primary" type="submit">Save Profile Preferences</button>
                  </form>
                </div>

                <div className="sv-card">
                  <SectionHeader title="Account, Privacy & Data Rights" subtitle="Real backend export & account deletion endpoints" />
                  <div className="sv-grid" style={{ gap: 8, marginBottom: 14 }}>
                    <div className="sv-card-subtle"><strong>Email:</strong> {user.email}</div>
                    <div className="sv-card-subtle"><strong>Role:</strong> {user.roles.join(", ") || "STUDENT"}</div>
                  </div>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
                    <button className="sv-btn sv-btn-sm" onClick={() => void exportMyData()}>Download My Data (JSON)</button>
                    <button className="sv-btn sv-btn-sm" onClick={() => setSection("notifications")}>Notification Preferences</button>
                  </div>
                  <div className="sv-card-subtle" style={{ borderColor: "rgba(220,38,38,0.35)" }}>
                    <strong style={{ color: "#DC2626" }}>Request Account Deletion</strong>
                    <p style={{ margin: "4px 0 8px", fontSize: 12.5, color: "var(--sv-text-muted)" }}>
                      Apna account deletion request bhejne ke liye neeche <code>DELETE</code> likhein.
                    </p>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input className="sv-input" placeholder='Type "DELETE"' value={deleteConfirm} onChange={(e) => setDeleteConfirm(e.target.value)} />
                      <button className="sv-btn sv-btn-sm" style={{ color: "#DC2626" }} onClick={() => void requestDeletion()}>Request</button>
                    </div>
                  </div>
                  {accountMsg && <div className="sv-alert sv-alert-info" style={{ marginTop: 10 }}>{accountMsg}</div>}
                </div>
              </div>

              <div className="sv-card">
                <SectionHeader title="Policies & AI Disclosure" subtitle="Transparency and platform readiness" />
                <div className="sv-grid-3" style={{ gap: 10, fontSize: 13 }}>
                  <div className="sv-card-subtle">
                    <strong>AI Content Disclosure</strong>
                    <p style={{ margin: "4px 0 0", color: "var(--sv-text-muted)" }}>AI-generated explanations and descriptive scores are clearly labelled and kept separate from verified official PYQs.</p>
                  </div>
                  <div className="sv-card-subtle">
                    <strong>Privacy & Data Ownership</strong>
                    <p style={{ margin: "4px 0 0", color: "var(--sv-text-muted)" }}>Your notes, attempts, and profile stay private to your account. You can export or request deletion anytime above.</p>
                  </div>
                  <div className="sv-card-subtle">
                    <strong>Terms & Refunds</strong>
                    <p style={{ margin: "4px 0 0", color: "var(--sv-text-muted)" }}>Paid plans and referral rewards are verified strictly via backend records. SMS notifications stay OFF by default.</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
      {profileLoaded && showOnboarding && (
        <div style={{ position: "fixed", inset: 0, background: "rgba(15,23,42,0.7)", zIndex: 100, display: "flex", alignItems: "center", justifyContent: "center", padding: 16 }}>
          <div className="sv-card" style={{ width: "100%", maxWidth: 560, maxHeight: "90vh", overflowY: "auto" }}>
            <SectionHeader title="Aap kis Class ya Exam ki taiyari kar rahe hain?" subtitle="Ye choose karein taaki AI Teacher aur Planner aapke level ke hisab se padhaye." />
            <form onSubmit={(e) => void saveProfile(e)} className="sv-grid" style={{ gap: 12 }}>
              <div>
                <label className="sv-label">Class / Board</label>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 8 }}>
                  {["Class 8", "Class 9", "Class 10 - Bihar Board", "Class 10 - CBSE", "Class 12 - Science", "Class 12 - Arts", "Competitive Exam"].map((opt) => (
                    <button
                      type="button"
                      key={opt}
                      className={`sv-btn sv-btn-sm ${profileForm.class_or_board === opt ? "sv-btn-primary" : ""}`}
                      onClick={() =>
                        setProfileForm((f) => ({
                          ...f,
                          class_or_board: opt,
                          selected_exam: opt === "Competitive Exam" ? "" : "Board Exam",
                        }))
                      }
                    >
                      {opt}
                    </button>
                  ))}
                </div>
                <input className="sv-input" placeholder="Ya khud likhein (e.g. Class 10 - UP Board)" value={profileForm.class_or_board} onChange={(e) => setProfileForm((f) => ({ ...f, class_or_board: e.target.value, selected_exam: e.target.value.startsWith("Class") ? "Board Exam" : f.selected_exam }))} required />
              </div>
              {!profileForm.class_or_board.toLowerCase().startsWith("class") && (
                <div>
                  <label className="sv-label">Target Exam / Goal</label>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 8 }}>
                    {["Board Exam", "BPSC", "SSC CGL", "Railway", "NEET", "JEE", "UPSC"].map((opt) => (
                      <button type="button" key={opt} className={`sv-btn sv-btn-sm ${profileForm.selected_exam === opt ? "sv-btn-primary" : ""}`} onClick={() => setProfileForm((f) => ({ ...f, selected_exam: opt }))}>{opt}</button>
                    ))}
                  </div>
                  <input className="sv-input" placeholder="Target exam likhein" value={profileForm.selected_exam} onChange={(e) => setProfileForm((f) => ({ ...f, selected_exam: e.target.value }))} required />
                </div>
              )}
              <div>
                <label className="sv-label">Subjects Choose Karein</label>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {["Maths", "Science", "Social Science", "Hindi", "English", "Sanskrit", "Physics", "Chemistry", "Biology", "GK / GS", "Reasoning"].map((s) => (
                    <button type="button" key={s} className={`sv-btn sv-btn-sm ${profileForm.selected_subjects.includes(s) ? "sv-btn-primary" : ""}`} onClick={() => toggleSubject(s)}>{s}</button>
                  ))}
                </div>
              </div>
              <div className="sv-grid-2" style={{ gap: 10 }}>
                <div>
                  <label className="sv-label">Daily Study Minutes</label>
                  <input className="sv-input" type="number" min={15} max={720} value={profileForm.daily_study_minutes} onChange={(e) => setProfileForm((f) => ({ ...f, daily_study_minutes: Number(e.target.value) }))} />
                </div>
                <div>
                  <label className="sv-label">Exam Date (Optional)</label>
                  <input className="sv-input" type="date" value={profileForm.exam_date} onChange={(e) => setProfileForm((f) => ({ ...f, exam_date: e.target.value }))} />
                </div>
              </div>
              {profileMsg && <div className="sv-alert sv-alert-info">{profileMsg}</div>}
              <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                <button type="button" className="sv-btn" onClick={() => setShowOnboarding(false)}>Abhi skip karein</button>
                <button type="submit" className="sv-btn sv-btn-primary">Save & Start Learning</button>
              </div>
            </form>
          </div>
        </div>
      )}
      <style>{`
        @media (max-width: 960px) {
          .sv-app-shell { grid-template-columns: 1fr !important; }
          .sv-app-side { position: static !important; height: auto !important; padding: 10px 10px !important; }
          .sv-side-nav { display: flex !important; overflow-x: auto !important; gap: 6px !important; padding-bottom: 4px; -webkit-overflow-scrolling: touch; }
          .sv-side-nav > button { width: auto !important; white-space: nowrap !important; padding: 7px 11px !important; font-size: 12px !important; flex-shrink: 0; }
          .sv-portal-header { padding: 8px 12px !important; flex-wrap: wrap !important; gap: 8px !important; }
          .sv-portal-main { padding: 12px 10px !important; gap: 12px !important; }
          .sv-dash-top { grid-template-columns: 1fr !important; }
          .sv-quick-card { padding: 8px 6px !important; }
        }
      `}</style>
    </div>
  );
};
