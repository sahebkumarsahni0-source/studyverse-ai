import React, { useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Image,
  Modal,
  SafeAreaView,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { mobileApi } from "./src/api/client";

const SV_LOGO = require("./src/assets/studyverse_logo.png");
const STUDENT_HERO = require("./src/assets/student_hero.png");
const AI_ROBOT = require("./src/assets/ai_robot.png");
const GOLD_TROPHY = require("./src/assets/gold_trophy.png");
const LOGO_SCHOOL_BOARD = require("./src/assets/logos/school_board.png");
const LOGO_CBSE_CREST = require("./src/assets/logos/cbse_crest.png");
const LOGO_POLICE_BADGE = require("./src/assets/logos/police_badge.png");
const LOGO_PSC_SEAL = require("./src/assets/logos/psc_seal.png");
const LOGO_RAILWAY = require("./src/assets/logos/railway_emblem.png");
const LOGO_BANKING = require("./src/assets/logos/banking_emblem.png");
const LOGO_MEDICAL = require("./src/assets/logos/medical_emblem.png");
const LOGO_ENGINEERING = require("./src/assets/logos/engineering_emblem.png");

function getExamLogoSource(ex: { slug?: string; category?: string; logo_url?: string }): any {
  if (ex.logo_url && ex.logo_url.startsWith("http")) {
    return { uri: ex.logo_url };
  }
  const s = (ex.slug || "").toLowerCase();
  const c = (ex.category || "").toLowerCase();
  if (s.includes("police") || s.includes("capf") || c === "defence" || s.includes("nda") || s.includes("cds") || s.includes("agniveer") || s.includes("afcat")) {
    return LOGO_POLICE_BADGE;
  }
  if (c === "railway" || s.includes("rrb") || s.includes("rpf") || s.includes("railway")) {
    return LOGO_RAILWAY;
  }
  if (c === "banking" || s.includes("ibps") || s.includes("sbi") || s.includes("rbi") || s.includes("nabard") || s.includes("sebi") || s.includes("lic") || s.includes("niacl") || s.includes("gic") || s.includes("irdai")) {
    return LOGO_BANKING;
  }
  if (c === "medical" || s.includes("neet") || s.includes("aiims") || s.includes("jipmer") || s.includes("nursing") || s.includes("ini-cet") || s.includes("paramedical") || s.includes("pharmacy")) {
    return LOGO_MEDICAL;
  }
  if (s.includes("jee") || s.includes("bitsat") || s.includes("viteee") || s.includes("srmjeee") || s.includes("comedk") || s.includes("wbjee") || s.includes("mht-cet") || s.includes("kcet") || s.includes("keam") || s.includes("gujcet") || s.includes("ojee") || s.includes("uptac") || s.includes("nata") || s.includes("gate") || s.includes("jam")) {
    return LOGO_ENGINEERING;
  }
  if (c === "upsc-ssc" || c === "state-exams" || s.includes("psc") || s.includes("ssc") || s.includes("upsc")) {
    return LOGO_PSC_SEAL;
  }
  if (s.includes("cbse") || s.includes("icse") || c === "teaching" || c === "college-entrance" || s.includes("ctet") || s.includes("cuet") || s.includes("ugc") || s.includes("csir") || s.includes("cat") || s.includes("clat")) {
    return LOGO_CBSE_CREST;
  }
  return LOGO_SCHOOL_BOARD;
}

function getTimeGreeting(): string {
  const hr = new Date().getHours();
  if (hr >= 5 && hr < 12) return "Good Morning,";
  if (hr >= 12 && hr < 17) return "Good Afternoon,";
  if (hr >= 17 && hr < 21) return "Good Evening,";
  return "Good Night,";
}

type Screen =
  | "splash"
  | "auth"
  | "exam_hub"
  | "home"
  | "learn"
  | "ai"
  | "practice"
  | "diagnostic"
  | "leaderboard"
  | "planner"
  | "notes"
  | "pdfs"
  | "performance"
  | "coach"
  | "refer"
  | "profile"
  | "settings"
  | "subscription"
  | "result";

type UserInfo = {
  id: string;
  email: string;
  full_name: string;
  roles: string[];
};

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  meta?: string;
};

type CatalogState = { code: string; name: string; name_hi?: string; board?: string };
type CatalogCategory = { slug: string; name: string; subtitle: string; icon: string; tint: string; accent: string };
type CatalogExam = {
  slug: string;
  name: string;
  category: string;
  authority: string;
  states: string[];
  subjects: string[];
  badge: string;
  accent: string;
  popular: boolean;
  has_classes: boolean;
  classes: string[];
  logo_url?: string;
  note?: string;
};

const PALETTE = {
  royalDeep: "#071F6E",
  royalMid: "#0E33B5",
  royalBright: "#1D4ED8",
  purple: "#6D28D9",
  purpleDeep: "#4C1D95",
  gold: "#FFD000",
  goldDark: "#EAB308",
  bg: "#EEF3FF",
  white: "#FFFFFF",
  ink: "#0F172A",
  slate: "#475569",
  muted: "#64748B",
  border: "#E2E8F0",
  success: "#16A34A",
  danger: "#DC2626",
};

const QUICK_TOOLS: Array<{
  id: Screen;
  title: string;
  sub: string;
  badge: string;
  bg: string;
  accent: string;
  img?: any;
}> = [
  { id: "ai", title: "AI Teacher", sub: "Ask Anything", badge: "AI", bg: "#DBEAFE", accent: "#1D4ED8", img: AI_ROBOT },
  { id: "practice", title: "Mock Test", sub: "Take Test", badge: "MT", bg: "#D1FAE5", accent: "#047857" },
  { id: "planner", title: "Study Planner", sub: "Plan Your Study", badge: "SP", bg: "#FEF3C7", accent: "#B45309" },
  { id: "diagnostic", title: "Diagnostic Test", sub: "Check Your Level", badge: "DT", bg: "#EDE9FE", accent: "#6D28D9" },
  { id: "notes", title: "My Notes", sub: "Save Notes", badge: "MN", bg: "#CCFBF1", accent: "#0F766E" },
  { id: "performance", title: "Performance", sub: "Track Progress", badge: "PR", bg: "#DBEAFE", accent: "#1E40AF", img: GOLD_TROPHY },
  { id: "pdfs", title: "Class PDFs", sub: "Scoped Notes", badge: "PDF", bg: "#FCE7F3", accent: "#BE185D" },
  { id: "leaderboard", title: "Leaderboard", sub: "Live Top Ranks", badge: "#1", bg: "#E0E7FF", accent: "#4338CA", img: GOLD_TROPHY },
  { id: "coach", title: "Topper Coach", sub: "AI Study Coach", badge: "TC", bg: "#FFEDD5", accent: "#C2410C" },
  { id: "refer", title: "Refer & Earn", sub: "Invite Friends", badge: "RE", bg: "#E0F2FE", accent: "#0369A1" },
];

export default function App() {
  const [screen, setScreen] = useState<Screen>("splash");
  const [user, setUser] = useState<UserInfo | null>(null);
  const [profile, setProfile] = useState<Record<string, any> | null>(null);

  // Auth state
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");
  const [authNotice, setAuthNotice] = useState("");

  // All-India Exam Hub state (1000025127.png)
  const [statesList, setStatesList] = useState<CatalogState[]>([]);
  const [categoriesList, setCategoriesList] = useState<CatalogCategory[]>([]);
  const [catalogExams, setCatalogExams] = useState<CatalogExam[]>([]);
  const [popularExams, setPopularExams] = useState<CatalogExam[]>([]);
  const [selectedStateCode, setSelectedStateCode] = useState("BR");
  const [selectedCategorySlug, setSelectedCategorySlug] = useState("");
  const [catalogSearch, setCatalogSearch] = useState("");
  const [catalogLoading, setCatalogLoading] = useState(false);
  const [stateModalOpen, setStateModalOpen] = useState(false);

  // Cascading Exam -> Class -> Subject Selection Modal
  const [setupExam, setSetupExam] = useState<CatalogExam | null>(null);
  const [setupClass, setSetupClass] = useState("Class 10");
  const [setupStream, setSetupStream] = useState("Science");
  const [setupSubjects, setSetupSubjects] = useState<string[]>([]);
  const [pickedSubjects, setPickedSubjects] = useState<string[]>([]);
  const [setupSaving, setSetupSaving] = useState(false);
  const [setupNotice, setSetupNotice] = useState("");

  // Leaderboard state (1000025129.png + 1000025130.png)
  const [lbPeriod, setLbPeriod] = useState<"all_time" | "month" | "week">("all_time");
  const [lbData, setLbData] = useState<Record<string, any> | null>(null);
  const [lbLoading, setLbLoading] = useState(false);

  // AI Teacher state
  const [aiMessages, setAiMessages] = useState<ChatMessage[]>([]);
  const [aiInput, setAiInput] = useState("");
  const [aiLoading, setAiLoading] = useState(false);
  const [aiConversationId, setAiConversationId] = useState<string | undefined>(undefined);
  const [aiLang, setAiLang] = useState<"hi" | "en">("hi");

  // Mock Tests & Result state
  const [mockTests, setMockTests] = useState<any[]>([]);
  const [activeMock, setActiveMock] = useState<Record<string, any> | null>(null);
  const [mockAnswers, setMockAnswers] = useState<Record<string, string>>({});
  const [mockResult, setMockResult] = useState<Record<string, any> | null>(null);
  const [mockLoading, setMockLoading] = useState(false);
  const [mockStartMs, setMockStartMs] = useState<number>(0);

  // Diagnostic state
  const [diagSession, setDiagSession] = useState<Record<string, any> | null>(null);
  const [diagReport, setDiagReport] = useState<Record<string, any> | null>(null);
  const [diagLoading, setDiagLoading] = useState(false);
  const [diagError, setDiagError] = useState("");

  // Notes, Planner, PDFs, Performance, Coach, Referral state
  const [notesList, setNotesList] = useState<any[]>([]);
  const [noteTitle, setNoteTitle] = useState("");
  const [noteBody, setNoteBody] = useState("");
  const [planData, setPlanData] = useState<Record<string, any> | null>(null);
  const [pdfDocs, setPdfDocs] = useState<any[]>([]);
  const [perfData, setPerfData] = useState<Record<string, any> | null>(null);
  const [coachData, setCoachData] = useState<Record<string, any> | null>(null);
  const [referralData, setReferralData] = useState<Record<string, any> | null>(null);
  const [plansList, setPlansList] = useState<any[]>([]);
  const [mySub, setMySub] = useState<Record<string, any> | null>(null);
  const [paymentHistory, setPaymentHistory] = useState<any[]>([]);
  const [orderNotice, setOrderNotice] = useState("");
  const [reminders, setReminders] = useState<any[]>([]);
  const [phoneInput, setPhoneInput] = useState("");
  const [showPhoneBox, setShowPhoneBox] = useState(false);
  const [upgradeBanner, setUpgradeBanner] = useState("");
  const [busyMsg, setBusyMsg] = useState("");

  // Boot: check session + load catalog
  useEffect(() => {
    let active = true;
    (async () => {
      const [meRes, catRes] = await Promise.all([
        mobileApi.me(),
        mobileApi.allIndiaCatalog("BR", "", ""),
      ]);
      if (!active) return;
      if (catRes.success && catRes.data) {
        setStatesList(catRes.data.states || []);
        setCategoriesList(catRes.data.categories || []);
        setCatalogExams(catRes.data.exams || []);
        setPopularExams(catRes.data.popular_exams || []);
      }
      if (meRes.success && meRes.data?.id) {
        setUser(meRes.data);
        const profRes = await mobileApi.profile();
        if (!active) return;
        const p = profRes.success ? profRes.data : null;
        setProfile(p);
        if (p?.selected_state) setSelectedStateCode(p.selected_state);
        setTimeout(() => {
          if (!active) return;
          if (p?.selected_exam) {
            setScreen("home");
          } else {
            setScreen("exam_hub");
          }
        }, 1200);
      } else {
        setTimeout(() => {
          if (active) setScreen("auth");
        }, 1300);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  // Reload catalog whenever State / Category / Search changes
  useEffect(() => {
    if (screen !== "exam_hub" && screen !== "practice") return;
    let alive = true;
    (async () => {
      setCatalogLoading(true);
      const res = await mobileApi.allIndiaCatalog(selectedStateCode, selectedCategorySlug, catalogSearch);
      if (alive && res.success && res.data) {
        setStatesList(res.data.states || []);
        setCategoriesList(res.data.categories || []);
        setCatalogExams(res.data.exams || []);
        setPopularExams(res.data.popular_exams || []);
      }
      if (alive) setCatalogLoading(false);
    })();
    return () => {
      alive = false;
    };
  }, [screen, selectedStateCode, selectedCategorySlug, catalogSearch]);

  // Load leaderboard whenever Home or Leaderboard screen is active
  useEffect(() => {
    if (!user || (screen !== "home" && screen !== "leaderboard")) return;
    let alive = true;
    (async () => {
      setLbLoading(true);
      const res = await mobileApi.leaderboard(lbPeriod, "");
      if (alive && res.success) {
        setLbData(res.data);
      }
      if (alive) setLbLoading(false);
    })();
    return () => {
      alive = false;
    };
  }, [user, screen, lbPeriod]);

  // Load screen-specific live data
  useEffect(() => {
    if (!user) return;
    if (screen === "practice") {
      mobileApi.mockTestTemplates(profile?.selected_exam || "").then((r) => {
        if (r.success && r.data?.mock_tests) setMockTests(r.data.mock_tests);
      });
    } else if (screen === "notes") {
      mobileApi.notes().then((r) => {
        if (r.success && r.data?.notes) setNotesList(r.data.notes);
      });
    } else if (screen === "planner") {
      mobileApi.todayPlan().then((r) => {
        if (r.success) setPlanData(r.data);
      });
    } else if (screen === "pdfs") {
      mobileApi.scopedPdfs(profile?.class_or_board || "", profile?.selected_exam || "").then((r) => {
        if (r.success && r.data?.documents) setPdfDocs(r.data.documents);
      });
    } else if (screen === "performance") {
      mobileApi.studentDashboard().then((r) => {
        if (r.success) setPerfData(r.data);
      });
    } else if (screen === "coach") {
      mobileApi.coachOverview().then((r) => {
        if (r.success) setCoachData(r.data);
      });
    } else if (screen === "home") {
      mobileApi.studyReminders().then((r) => {
        if (r.success && r.data?.reminders) setReminders(r.data.reminders);
      });
      mobileApi.mySubscription().then((r) => {
        if (r.success && r.data?.subscription) setMySub(r.data.subscription);
      });
    } else if (screen === "subscription") {
      mobileApi.billingPlans().then((r) => {
        if (r.success && r.data?.plans) setPlansList(r.data.plans);
      });
      mobileApi.mySubscription().then((r) => {
        if (r.success && r.data) {
          setMySub(r.data.subscription);
          setPaymentHistory(r.data.payment_history || []);
        }
      });
    } else if (screen === "refer") {
      mobileApi.referralDashboard().then((r) => {
        if (r.success) setReferralData(r.data);
      });
    }
  }, [screen, user, profile?.selected_exam, profile?.class_or_board]);

  const currentStateObj = useMemo(
    () => statesList.find((s) => s.code === selectedStateCode) || { code: selectedStateCode, name: selectedStateCode === "BR" ? "Bihar" : "All India" },
    [statesList, selectedStateCode]
  );

  const displayName = user?.full_name || user?.email?.split("@")[0] || "Student";
  const initials = useMemo(
    () => displayName.split(/\s+/).map((p) => p[0]?.toUpperCase() || "").join("").slice(0, 2) || "S",
    [displayName]
  );

  const activeScopeSummary = useMemo(() => {
    const parts: string[] = [];
    if (profile?.selected_state) {
      const st = statesList.find((s) => s.code === profile.selected_state);
      parts.push(st?.name || profile.selected_state);
    }
    if (profile?.selected_exam) parts.push(profile.selected_exam.toUpperCase().replace(/-/g, " "));
    if (profile?.class_or_board) parts.push(profile.class_or_board);
    return parts.join(" • ");
  }, [profile, statesList]);

  async function openExamSetup(ex: CatalogExam) {
    setSetupExam(ex);
    setSetupNotice("");
    const defaultClass = ex.has_classes ? (profile?.class_or_board || "Class 10") : "";
    setSetupClass(defaultClass);
    const res = await mobileApi.examSubjects(ex.slug, defaultClass, setupStream);
    if (res.success && res.data?.subjects) {
      setSetupSubjects(res.data.subjects);
      setPickedSubjects(res.data.subjects);
    } else {
      setSetupSubjects(ex.subjects || []);
      setPickedSubjects(ex.subjects || []);
    }
  }

  async function refreshSetupSubjects(ex: CatalogExam, cls: string, stm: string) {
    setSetupClass(cls);
    setSetupStream(stm);
    const res = await mobileApi.examSubjects(ex.slug, cls, stm);
    if (res.success && res.data?.subjects) {
      setSetupSubjects(res.data.subjects);
      setPickedSubjects(res.data.subjects);
    }
  }

  async function saveExamSelection() {
    if (!setupExam) return;
    setSetupSaving(true);
    setSetupNotice("");
    const payload = {
      selected_state: selectedStateCode,
      selected_category: setupExam.category,
      selected_exam: setupExam.slug,
      class_or_board: setupExam.has_classes ? setupClass : "",
      selected_subjects: pickedSubjects,
    };
    const res = await mobileApi.updateProfile(payload);
    setSetupSaving(false);
    if (res.success && res.data) {
      setProfile(res.data);
      setSetupExam(null);
      setScreen("home");
    } else {
      setSetupNotice(res.error?.message || "Selection save nahi ho paya. Dubara try karein.");
    }
  }

  async function handleAuthSubmit() {
    setAuthError("");
    setAuthNotice("");
    const cleanEmail = email.trim().toLowerCase();
    if (!cleanEmail || !password) {
      setAuthError("Email aur password dono zaroori hain.");
      return;
    }
    if (authMode === "register" && password.length < 8) {
      setAuthError("Password kam se kam 8 characters ka hona chahiye.");
      return;
    }
    setAuthLoading(true);
    const res =
      authMode === "login"
        ? await mobileApi.login(cleanEmail, password)
        : await mobileApi.register(fullName.trim() || cleanEmail.split("@")[0], cleanEmail, password);
    setAuthLoading(false);
    if (res.success && res.data?.id) {
      setUser(res.data);
      const profRes = await mobileApi.profile();
      const p = profRes.success ? profRes.data : null;
      setProfile(p);
      if (p?.selected_state) setSelectedStateCode(p.selected_state);
      setScreen(p?.selected_exam ? "home" : "exam_hub");
    } else {
      setAuthError(res.error?.message || "Login/Register failed. Apni details check karein.");
    }
  }

  async function handleLogout() {
    await mobileApi.logout();
    setUser(null);
    setProfile(null);
    setScreen("auth");
  }

  async function handleSendAI(customPrompt?: string) {
    const text = (customPrompt ?? aiInput).trim();
    if (!text || aiLoading) return;
    setAiInput("");
    setAiMessages((prev) => [...prev, { id: `u_${Date.now()}`, role: "user", text }]);
    setAiLoading(true);
    const res = await mobileApi.askAI(text, aiLang, aiConversationId);
    setAiLoading(false);
    if (res.success && res.data) {
      setAiConversationId(res.data.conversation_id);
      setAiMessages((prev) => [
        ...prev,
        {
          id: `a_${Date.now()}`,
          role: "assistant",
          text: res.data.reply || "No response.",
          meta: res.data.is_simulated ? "AI Teacher • Setup Gemini Key in Admin for Live AI" : "AI Teacher • Syllabus Scoped",
        },
      ]);
    } else {
      if (res.error?.code === "UPGRADE_REQUIRED") {
        setUpgradeBanner(res.error.message || "Aaj ka Free AI quota poora ho gaya hai. ₹99/month plan se upgrade karein!");
      }
      setAiMessages((prev) => [
        ...prev,
        { id: `e_${Date.now()}`, role: "assistant", text: res.error?.message || "AI Teacher abhi connect nahi ho paya." },
      ]);
    }
  }

  async function handleStartMock(templateId: string, title: string) {
    setMockLoading(true);
    const res = await mobileApi.startMockTest(templateId);
    setMockLoading(false);
    if (res.success && res.data?.attempt_id) {
      setActiveMock({ ...res.data, title });
      setMockAnswers({});
      setMockStartMs(Date.now());
    } else {
      setBusyMsg(res.error?.message || "Mock test start nahi ho paya.");
    }
  }

  async function handleSubmitMock() {
    if (!activeMock?.attempt_id) return;
    setMockLoading(true);
    const res = await mobileApi.submitMockTest(activeMock.attempt_id, mockAnswers);
    setMockLoading(false);
    if (res.success && res.data) {
      const elapsedSec = Math.max(1, Math.round((Date.now() - mockStartMs) / 1000));
      const mm = String(Math.floor(elapsedSec / 60)).padStart(2, "0");
      const ss = String(elapsedSec % 60).padStart(2, "0");
      setMockResult({ ...res.data, elapsedLabel: `${mm}:${ss}`, title: activeMock.title });
      setActiveMock(null);
      setScreen("result");
    } else {
      setBusyMsg(res.error?.message || "Submit error.");
    }
  }

  async function handleStartDiagnostic() {
    setDiagLoading(true);
    setDiagError("");
    setDiagReport(null);
    const res = await mobileApi.startDiagnostic(profile?.selected_exam || "bpsc", profile?.selected_subjects || undefined);
    setDiagLoading(false);
    if (res.success && res.data?.assessment_id) {
      setDiagSession(res.data);
    } else {
      setDiagError(res.error?.message || "Is exam ke published diagnostic questions abhi Admin me add nahi hue hain.");
    }
  }

  async function handleAnswerDiagnostic(optKey: string) {
    if (!diagSession?.assessment_id || !diagSession?.current_question) return;
    setDiagLoading(true);
    const res = await mobileApi.answerDiagnostic(diagSession.assessment_id, {
      question_id: diagSession.current_question.question_id,
      selected_option: optKey,
      time_taken_seconds: 12,
    });
    setDiagLoading(false);
    if (res.success && res.data) {
      if (res.data.next_question) {
        setDiagSession({ ...diagSession, current_question: res.data.next_question });
      } else {
        const comp = await mobileApi.completeDiagnostic(diagSession.assessment_id);
        setDiagSession(null);
        if (comp.success) setDiagReport(comp.data);
      }
    }
  }

  async function handleCreateNote() {
    if (!noteTitle.trim() || !noteBody.trim()) return;
    const res = await mobileApi.createNote(noteTitle.trim(), noteBody.trim());
    if (res.success) {
      setNoteTitle("");
      setNoteBody("");
      const list = await mobileApi.notes();
      if (list.success && list.data?.notes) setNotesList(list.data.notes);
    }
  }

  // ── SHARED BOTTOM NAVIGATION BAR ───────────────────────────────────────────
  const renderBottomNav = () => (
    <View style={styles.bottomNav}>
      {[
        { key: "home" as Screen, label: "Home", icon: "H" },
        { key: "pdfs" as Screen, label: "Learn", icon: "L" },
        { key: "ai" as Screen, label: "AI", icon: "AI", fab: true },
        { key: "practice" as Screen, label: "Practice", icon: "P" },
        { key: "profile" as Screen, label: "Profile", icon: "U" },
      ].map((item) => {
        const active = screen === item.key || (item.key === "home" && screen === "exam_hub");
        if (item.fab) {
          return (
            <TouchableOpacity key={item.key} style={styles.aiFabWrap} onPress={() => setScreen("ai")}>
              <View style={styles.aiFab}>
                <Text style={styles.aiFabText}>AI</Text>
              </View>
            </TouchableOpacity>
          );
        }
        return (
          <TouchableOpacity key={item.key} style={styles.navItem} onPress={() => setScreen(item.key)}>
            <View style={[styles.navIconPill, active && styles.navIconPillActive]}><Text style={[styles.navIconText, active && { color: "#FFF" }]}>{item.icon}</Text></View>
            <Text style={[styles.navLabel, active && styles.navLabelActive]}>{item.label}</Text>
          </TouchableOpacity>
        );
      })}
    </View>
  );

  // ── SCREEN 1: SPLASH ───────────────────────────────────────────────────────
  if (screen === "splash") {
    return (
      <SafeAreaView style={styles.splashRoot}>
        <StatusBar barStyle="light-content" backgroundColor={PALETTE.royalDeep} />
        <View style={styles.splashCenter}>
          <Image source={SV_LOGO} style={styles.splashLogoImg} resizeMode="contain" />
          <Text style={styles.splashTitle}>
            StudyVerse <Text style={{ color: PALETTE.gold }}>AI</Text>
          </Text>
          <Text style={styles.splashTag}>Learn  •  Practice  •  Grow</Text>
        </View>
        <View style={styles.splashBottomWave}>
          <ActivityIndicator color={PALETTE.royalBright} size="large" />
          <Text style={styles.splashBottomTitle}>Welcome Back!</Text>
          <Text style={styles.splashBottomSub}>Connecting to live StudyVerse Cloud...</Text>
        </View>
      </SafeAreaView>
    );
  }

  // ── SCREEN 2: AUTH ─────────────────────────────────────────────────────────
  if (screen === "auth") {
    return (
      <SafeAreaView style={styles.authRoot}>
        <StatusBar barStyle="dark-content" backgroundColor={PALETTE.white} />
        <ScrollView contentContainerStyle={styles.authScroll} keyboardShouldPersistTaps="handled">
          <Image source={SV_LOGO} style={styles.authLogoImg} resizeMode="contain" />
          <Text style={styles.authHeading}>StudyVerse AI</Text>
          <Text style={styles.authSub}>Your All India Exam Partner</Text>

          <View style={styles.authToggle}>
            <TouchableOpacity
              style={[styles.authToggleBtn, authMode === "login" && styles.authToggleActive]}
              onPress={() => { setAuthMode("login"); setAuthError(""); }}
            >
              <Text style={[styles.authToggleText, authMode === "login" && styles.authToggleTextActive]}>Login</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.authToggleBtn, authMode === "register" && styles.authToggleActive]}
              onPress={() => { setAuthMode("register"); setAuthError(""); }}
            >
              <Text style={[styles.authToggleText, authMode === "register" && styles.authToggleTextActive]}>Register</Text>
            </TouchableOpacity>
          </View>

          {authMode === "register" && (
            <TextInput
              style={styles.input}
              placeholder="Full Name"
              placeholderTextColor={PALETTE.muted}
              value={fullName}
              onChangeText={setFullName}
            />
          )}
          <TextInput
            style={styles.input}
            placeholder="Enter Email"
            placeholderTextColor={PALETTE.muted}
            autoCapitalize="none"
            keyboardType="email-address"
            value={email}
            onChangeText={setEmail}
          />
          <View style={styles.passRow}>
            <TextInput
              style={[styles.input, { flex: 1, marginBottom: 0 }]}
              placeholder="Enter Password (min 8 chars)"
              placeholderTextColor={PALETTE.muted}
              secureTextEntry={!showPassword}
              value={password}
              onChangeText={setPassword}
            />
            <TouchableOpacity style={styles.eyeBtn} onPress={() => setShowPassword(!showPassword)}>
              <Text style={{ color: PALETTE.royalBright, fontWeight: "700" }}>{showPassword ? "Hide" : "Show"}</Text>
            </TouchableOpacity>
          </View>

          <View style={styles.authRowBetween}>
            <TouchableOpacity style={styles.rememberRow} onPress={() => setRememberMe(!rememberMe)}>
              <View style={[styles.checkbox, rememberMe && styles.checkboxOn]}>
                {rememberMe && <Text style={{ color: "#FFF", fontSize: 11, fontWeight: "800" }}>✓</Text>}
              </View>
              <Text style={styles.rememberText}>Remember Me</Text>
            </TouchableOpacity>
            <TouchableOpacity onPress={() => setAuthNotice("Password reset ke liye Admin Support ya registered email se contact karein.")}>
              <Text style={styles.forgotText}>Forgot Password?</Text>
            </TouchableOpacity>
          </View>

          {!!authError && <Text style={styles.errorText}>{authError}</Text>}
          {!!authNotice && <Text style={styles.noticeText}>{authNotice}</Text>}

          <TouchableOpacity style={styles.primaryBtn} onPress={handleAuthSubmit} disabled={authLoading}>
            {authLoading ? (
              <ActivityIndicator color="#FFF" />
            ) : (
              <Text style={styles.primaryBtnText}>{authMode === "login" ? "Login →" : "Create Account →"}</Text>
            )}
          </TouchableOpacity>

          <Text style={styles.orText}>or continue with</Text>
          <View style={styles.socialRow}>
            <TouchableOpacity
              style={styles.socialBtn}
              onPress={async () => {
                const g = await mobileApi.googleLogin("");
                setAuthNotice(g.error?.message || "Google Login ready.");
              }}
            >
              <Text style={styles.socialBtnText}>G  Google</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.socialBtn}
              onPress={() => setShowPhoneBox(!showPhoneBox)}
            >
              <Text style={styles.socialBtnText}>📞 Phone OTP</Text>
            </TouchableOpacity>
          </View>
          {showPhoneBox && (
            <View style={{ width: "100%", marginTop: 12 }}>
              <TextInput
                style={styles.input}
                placeholder="10-digit Indian Mobile Number"
                placeholderTextColor={PALETTE.muted}
                keyboardType="phone-pad"
                maxLength={10}
                value={phoneInput}
                onChangeText={setPhoneInput}
              />
              <TouchableOpacity
                style={styles.primaryBtn}
                onPress={async () => {
                  const r = await mobileApi.requestPhoneOtp(phoneInput);
                  setAuthNotice(r.success ? "OTP sent!" : (r.error?.message || "Phone OTP check failed."));
                }}
              >
                <Text style={styles.primaryBtnText}>Send OTP (10-Digit Verified)</Text>
              </TouchableOpacity>
            </View>
          )}
        </ScrollView>
      </SafeAreaView>
    );
  }

  // ── SCREEN 3A: ALL-INDIA EXAM HUB (1000025127.png) ─────────────────────────
  const renderExamHub = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.hubHeader}>
        <View style={styles.hubTopRow}>
          <View style={styles.hubLogoRow}>
            <Image source={SV_LOGO} style={styles.miniLogoImg} resizeMode="contain" />
            <View>
              <Text style={styles.hubBrand}>
                StudyVerse <Text style={{ color: PALETTE.gold }}>AI</Text>
              </Text>
              <Text style={styles.hubBrandSub}>Your All India Exam Partner</Text>
            </View>
          </View>
          {profile?.selected_exam ? (
            <TouchableOpacity style={styles.backDashPill} onPress={() => setScreen("home")}>
              <Text style={styles.backDashText}>My Home →</Text>
            </TouchableOpacity>
          ) : (
            <View style={styles.bellBadge}>
              <Text style={{ fontSize: 16 }}>🔔</Text>
            </View>
          )}
        </View>

        <View style={styles.hubBanner}>
          <Text style={{ fontSize: 34 }}>🏆</Text>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={styles.hubBannerTitle}>
              Choose Your <Text style={{ color: PALETTE.gold }}>Exam</Text>
            </Text>
            <Text style={styles.hubBannerSub}>Let's Start Your Preparation Journey</Text>
          </View>
        </View>
      </View>

      <View style={styles.bodyPad}>
        <View style={styles.searchBar}>
          <Text style={{ fontSize: 16, marginRight: 8 }}>🔍</Text>
          <TextInput
            style={{ flex: 1, color: PALETTE.ink, fontSize: 14, paddingVertical: 8 }}
            placeholder="Search any exam in India..."
            placeholderTextColor={PALETTE.muted}
            value={catalogSearch}
            onChangeText={setCatalogSearch}
          />
          {!!catalogSearch && (
            <TouchableOpacity onPress={() => setCatalogSearch("")}>
              <Text style={{ color: PALETTE.muted, fontWeight: "700", paddingHorizontal: 6 }}>✕</Text>
            </TouchableOpacity>
          )}
        </View>

        {/* Select Your State Bar */}
        <TouchableOpacity style={styles.stateSelectorBar} onPress={() => setStateModalOpen(true)}>
          <View style={{ flexDirection: "row", alignItems: "center", flex: 1 }}>
            <Text style={{ fontSize: 18, marginRight: 8 }}>📍</Text>
            <View>
              <Text style={styles.stateSelectorTitle}>Select Your State</Text>
              <Text style={styles.stateSelectorSub}>Get state-wise exams & syllabus</Text>
            </View>
          </View>
          <View style={styles.statePill}>
            <Text style={styles.statePillText}>🇮🇳 {currentStateObj.name} ▾</Text>
          </View>
        </TouchableOpacity>

        {/* Choose Category (10 Cards) */}
        <View style={styles.secHeader}>
          <Text style={styles.secTitle}>Choose Category</Text>
          {selectedCategorySlug ? (
            <TouchableOpacity onPress={() => setSelectedCategorySlug("")}>
              <Text style={styles.secLink}>Show All →</Text>
            </TouchableOpacity>
          ) : (
            <Text style={styles.secLink}>10 Categories</Text>
          )}
        </View>

        <View style={styles.twoColGrid}>
          {categoriesList.map((cat) => {
            const isSel = selectedCategorySlug === cat.slug;
            return (
              <TouchableOpacity
                key={cat.slug}
                style={[
                  styles.catCard,
                  { backgroundColor: cat.tint, borderColor: isSel ? cat.accent : "transparent" },
                ]}
                onPress={() => setSelectedCategorySlug(isSel ? "" : cat.slug)}
              >
                <Text style={{ fontSize: 22, marginRight: 8 }}>{cat.icon}</Text>
                <View style={{ flex: 1 }}>
                  <Text style={styles.catTitle} numberOfLines={1}>{cat.name}</Text>
                  <Text style={styles.catSub} numberOfLines={1}>{cat.subtitle}</Text>
                </View>
                <Text style={{ color: cat.accent, fontWeight: "800" }}>›</Text>
              </TouchableOpacity>
            );
          })}
        </View>

        {/* Popular Exams Horizontal Strip */}
        <View style={styles.secHeader}>
          <Text style={styles.secTitle}>🔥 Popular Exams ({currentStateObj.name})</Text>
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 14 }}>
          {popularExams.map((ex) => (
            <TouchableOpacity key={ex.slug} style={styles.popCard} onPress={() => openExamSetup(ex)}>
              <Image source={getExamLogoSource(ex)} style={styles.emblemImgLarge} resizeMode="contain" />
              <Text style={styles.popName} numberOfLines={2}>{ex.name}</Text>
              <Text style={styles.popAuth} numberOfLines={1}>{ex.authority}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>

        {/* Filtered Exam Results List */}
        <View style={styles.secHeader}>
          <Text style={styles.secTitle}>
            Available Exams ({catalogExams.length})
          </Text>
        </View>
        {catalogLoading ? (
          <ActivityIndicator color={PALETTE.royalBright} style={{ marginVertical: 20 }} />
        ) : (
          catalogExams.slice(0, 40).map((ex) => (
            <TouchableOpacity key={ex.slug} style={styles.examRowCard} onPress={() => openExamSetup(ex)}>
              <Image source={getExamLogoSource(ex)} style={styles.emblemImgSmall} resizeMode="contain" />
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={styles.examRowTitle}>{ex.name}</Text>
                <Text style={styles.examRowSub}>
                  {ex.authority} • {ex.subjects.length} Subjects
                </Text>
              </View>
              <Text style={{ color: PALETTE.royalBright, fontWeight: "800", fontSize: 18 }}>›</Text>
            </TouchableOpacity>
          ))
        )}
      </View>
    </ScrollView>
  );

  // ── SCREEN 3B: PERSONALIZED HOME + QUICK TOOLS + LIVE LEADERBOARD (1000025129.png) ──
  const renderHome = () => {
    const top3: any[] = lbData?.top_three || [];
    const rest: any[] = (lbData?.entries || []).slice(0, 3);

    return (
      <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
        <View style={styles.homeHeader}>
          <View style={styles.homeTopBar}>
            <TouchableOpacity onPress={() => setScreen("exam_hub")}>
              <Text style={{ color: "#FFF", fontSize: 22, fontWeight: "800" }}>☰</Text>
            </TouchableOpacity>
            <View style={{ flexDirection: "row", alignItems: "center" }}>
              <TouchableOpacity style={styles.bellBadge} onPress={() => setScreen("settings")}>
                <Text style={{ fontSize: 16 }}>⚙️</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.avatarMini} onPress={() => setScreen("profile")}>
                <Text style={styles.avatarMiniText}>{initials}</Text>
              </TouchableOpacity>
            </View>
          </View>

          <Text style={styles.greetingSmall}>{getTimeGreeting()}</Text>
          <Text style={styles.greetingName}>{displayName}</Text>

          {/* Active State + Exam + Class Pill Right at Top */}
          <TouchableOpacity style={styles.activeScopePill} onPress={() => setScreen("exam_hub")}>
            <Text style={styles.activeScopeText} numberOfLines={1}>
              📍 {activeScopeSummary || "Select State & Exam"}
            </Text>
            <Text style={styles.activeScopeChange}>Change ▾</Text>
          </TouchableOpacity>

          <View style={styles.heroCard}>
            <View style={{ flex: 1 }}>
              <Text style={styles.heroTitle}>Your AI Learning Journey Starts Here!</Text>
              <Text style={styles.heroSub}>Study Smart • Score High</Text>
              <TouchableOpacity style={styles.goldCta} onPress={() => setScreen("ai")}>
                <Text style={styles.goldCtaText}>Start Learning →</Text>
              </TouchableOpacity>
            </View>
            <Image source={STUDENT_HERO} style={styles.heroMascotImg} resizeMode="cover" />
          </View>
        </View>

        <View style={styles.bodyPad}>
          {reminders.length > 0 && (
            <TouchableOpacity
              style={[styles.stateSelectorBar, { backgroundColor: "#FEF3C7", borderColor: "#FACC15" }]}
              onPress={() => setScreen((reminders[0].action_screen as Screen) || "ai")}
            >
              <View style={{ flex: 1 }}>
                <Text style={[styles.stateSelectorTitle, { color: "#92400E" }]}>{reminders[0].title}</Text>
                <Text style={[styles.stateSelectorSub, { color: "#78350F", marginTop: 2 }]}>{reminders[0].body}</Text>
              </View>
              <Text style={{ fontWeight: "900", color: "#B45309", marginLeft: 8 }}>Go →</Text>
            </TouchableOpacity>
          )}
          <Text style={styles.secTitle}>Quick Tools</Text>
          <View style={styles.twoColGrid}>
            {QUICK_TOOLS.map((tool) => (
              <TouchableOpacity
                key={tool.id}
                style={[styles.toolCard, { backgroundColor: tool.bg }]}
                onPress={() => setScreen(tool.id)}
              >
                {tool.img ? (
                  <Image source={tool.img} style={styles.toolIconImg} resizeMode="cover" />
                ) : (
                  <View style={[styles.toolBadgeBox, { backgroundColor: tool.accent }]}>
                    <Text style={styles.toolBadgeText}>{tool.badge}</Text>
                  </View>
                )}
                <View style={{ flex: 1 }}>
                  <Text style={styles.toolTitle}>{tool.title}</Text>
                  <Text style={styles.toolSub}>{tool.sub}</Text>
                </View>
              </TouchableOpacity>
            ))}
          </View>

          {/* Live Leaderboard Card Below Quick Tools (1000025129.png) */}
          <View style={styles.lbCard}>
            <View style={styles.lbCardTop}>
              <View style={{ flexDirection: "row", alignItems: "center", flex: 1 }}>
                <Image source={GOLD_TROPHY} style={styles.lbMiniTrophyImg} resizeMode="cover" />
                <View>
                  <Text style={styles.lbCardTitle}>Leaderboard</Text>
                  <Text style={styles.lbCardSub}>Top Performers in Mock Test</Text>
                </View>
              </View>
              <TouchableOpacity style={styles.lbViewAllBtn} onPress={() => setScreen("leaderboard")}>
                <Text style={styles.lbViewAllText}>View All →</Text>
              </TouchableOpacity>
            </View>

            {lbLoading ? (
              <ActivityIndicator color="#FFF" style={{ marginVertical: 20 }} />
            ) : top3.length === 0 ? (
              <View style={styles.lbEmptyBox}>
                <Text style={styles.lbEmptyTitle}>No Mock Test Ranks Yet</Text>
                <Text style={styles.lbEmptySub}>
                  Mock Test submit karte hi highest score wale students Rank 1, 2, 3 par live dikhenge (zero demo data).
                </Text>
                <TouchableOpacity style={styles.goldCta} onPress={() => setScreen("practice")}>
                  <Text style={styles.goldCtaText}>Take First Mock Test →</Text>
                </TouchableOpacity>
              </View>
            ) : (
              <>
                <View style={styles.podiumRow}>
                  {/* Rank 2 */}
                  <View style={styles.podiumCol}>
                    {top3[1] ? (
                      <>
                        <View style={styles.podiumAvatar}><Text style={styles.podiumInit}>{top3[1].initials}</Text></View>
                        <Text style={styles.podiumName} numberOfLines={1}>{top3[1].name}</Text>
                        <Text style={styles.podiumScore}>{top3[1].score_label}</Text>
                        <View style={[styles.podiumBar, { height: 48, backgroundColor: "#60A5FA" }]}>
                          <Text style={styles.podiumRankNum}>2</Text>
                        </View>
                      </>
                    ) : <View style={{ height: 90 }} />}
                  </View>

                  {/* Rank 1 */}
                  <View style={styles.podiumCol}>
                    <Text style={{ fontSize: 18 }}>👑</Text>
                    <View style={[styles.podiumAvatar, { borderColor: PALETTE.gold, borderWidth: 3 }]}>
                      <Text style={styles.podiumInit}>{top3[0].initials}</Text>
                    </View>
                    <Text style={styles.podiumName} numberOfLines={1}>{top3[0].name}</Text>
                    <Text style={[styles.podiumScore, { color: PALETTE.gold }]}>{top3[0].score_label}</Text>
                    <View style={[styles.podiumBar, { height: 64, backgroundColor: PALETTE.gold }]}>
                      <Text style={[styles.podiumRankNum, { color: PALETTE.royalDeep }]}>1</Text>
                    </View>
                  </View>

                  {/* Rank 3 */}
                  <View style={styles.podiumCol}>
                    {top3[2] ? (
                      <>
                        <View style={styles.podiumAvatar}><Text style={styles.podiumInit}>{top3[2].initials}</Text></View>
                        <Text style={styles.podiumName} numberOfLines={1}>{top3[2].name}</Text>
                        <Text style={styles.podiumScore}>{top3[2].score_label}</Text>
                        <View style={[styles.podiumBar, { height: 40, backgroundColor: "#EA580C" }]}>
                          <Text style={styles.podiumRankNum}>3</Text>
                        </View>
                      </>
                    ) : <View style={{ height: 90 }} />}
                  </View>
                </View>

                {rest.length > 0 && (
                  <View style={styles.lbMiniList}>
                    {rest.map((r) => (
                      <View key={r.rank} style={styles.lbMiniRow}>
                        <View style={styles.rankBadge}><Text style={styles.rankBadgeText}>{r.rank}</Text></View>
                        <Text style={styles.lbMiniName} numberOfLines={1}>{r.name}</Text>
                        <Text style={styles.lbMiniScore}>{r.score_label}</Text>
                      </View>
                    ))}
                  </View>
                )}
              </>
            )}
          </View>
        </View>
      </ScrollView>
    );
  };

  // ── SCREEN 4: FULL LEADERBOARD (1000025130.png) ────────────────────────────
  const renderLeaderboardScreen = () => {
    const top3: any[] = lbData?.top_three || [];
    const rest: any[] = lbData?.entries || [];
    const myRank = lbData?.my_rank;

    return (
      <View style={{ flex: 1, backgroundColor: PALETTE.bg }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}>
            <Text style={styles.subHeaderBack}>←</Text>
          </TouchableOpacity>
          <Text style={styles.subHeaderTitle}>Leaderboard</Text>
          <TouchableOpacity onPress={() => setScreen("home")}>
            <Text style={{ fontSize: 18 }}>🏠</Text>
          </TouchableOpacity>
        </View>

        <ScrollView contentContainerStyle={{ paddingBottom: 110 }}>
          <View style={styles.lbHeroBanner}>
            <Image source={GOLD_TROPHY} style={styles.lbHeroTrophyImg} resizeMode="cover" />
            <View style={{ flex: 1, marginLeft: 14 }}>
              <Text style={styles.lbHeroTitle}>Top Performers in Mock Test</Text>
              <Text style={styles.lbHeroSub}>Keep Learning, Keep Winning!</Text>
            </View>
          </View>

          <View style={styles.filterPillsRow}>
            {[
              { id: "all_time" as const, label: "★ All Time" },
              { id: "month" as const, label: "📅 This Month" },
              { id: "week" as const, label: "📅 This Week" },
            ].map((p) => (
              <TouchableOpacity
                key={p.id}
                style={[styles.filterPill, lbPeriod === p.id && styles.filterPillActive]}
                onPress={() => setLbPeriod(p.id)}
              >
                <Text style={[styles.filterPillText, lbPeriod === p.id && styles.filterPillTextActive]}>{p.label}</Text>
              </TouchableOpacity>
            ))}
          </View>

          {lbLoading ? (
            <ActivityIndicator color={PALETTE.royalBright} style={{ marginTop: 30 }} />
          ) : top3.length === 0 ? (
            <View style={[styles.card, { margin: 16, alignItems: "center" }]}>
              <Text style={{ fontSize: 38 }}>🎯</Text>
              <Text style={[styles.secTitle, { marginTop: 8 }]}>No Submissions Yet</Text>
              <Text style={{ color: PALETTE.slate, textAlign: "center", marginTop: 6 }}>
                Is period me abhi kisi student ka Mock Test submit nahi hua hai. Pehla test dekar Rank 1 ban sakte ho!
              </Text>
            </View>
          ) : (
            <View style={{ paddingHorizontal: 16 }}>
              <View style={[styles.lbCard, { marginTop: 0 }]}>
                <View style={styles.podiumRow}>
                  <View style={styles.podiumCol}>
                    {top3[1] && (
                      <>
                        <View style={styles.podiumAvatar}><Text style={styles.podiumInit}>{top3[1].initials}</Text></View>
                        <Text style={styles.podiumName} numberOfLines={1}>{top3[1].name}</Text>
                        <Text style={styles.podiumScore}>{top3[1].score_label}</Text>
                        <View style={[styles.podiumBar, { height: 52, backgroundColor: "#60A5FA" }]}>
                          <Text style={styles.podiumRankNum}>2</Text>
                        </View>
                      </>
                    )}
                  </View>
                  <View style={styles.podiumCol}>
                    <Text style={{ fontSize: 20 }}>👑</Text>
                    <View style={[styles.podiumAvatar, { borderColor: PALETTE.gold, borderWidth: 3 }]}>
                      <Text style={styles.podiumInit}>{top3[0].initials}</Text>
                    </View>
                    <Text style={styles.podiumName} numberOfLines={1}>{top3[0].name}</Text>
                    <Text style={[styles.podiumScore, { color: PALETTE.gold }]}>{top3[0].score_label}</Text>
                    <View style={[styles.podiumBar, { height: 70, backgroundColor: PALETTE.gold }]}>
                      <Text style={[styles.podiumRankNum, { color: PALETTE.royalDeep }]}>1</Text>
                    </View>
                  </View>
                  <View style={styles.podiumCol}>
                    {top3[2] && (
                      <>
                        <View style={styles.podiumAvatar}><Text style={styles.podiumInit}>{top3[2].initials}</Text></View>
                        <Text style={styles.podiumName} numberOfLines={1}>{top3[2].name}</Text>
                        <Text style={styles.podiumScore}>{top3[2].score_label}</Text>
                        <View style={[styles.podiumBar, { height: 42, backgroundColor: "#EA580C" }]}>
                          <Text style={styles.podiumRankNum}>3</Text>
                        </View>
                      </>
                    )}
                  </View>
                </View>
              </View>

              {rest.length > 0 && (
                <View style={[styles.card, { marginTop: 12 }]}>
                  <View style={styles.tableHeadRow}>
                    <Text style={styles.tableHeadText}>Rank</Text>
                    <Text style={[styles.tableHeadText, { flex: 1, marginLeft: 16 }]}>Student Name</Text>
                    <Text style={styles.tableHeadText}>Score</Text>
                  </View>
                  {rest.map((r) => (
                    <View key={r.rank} style={styles.lbMiniRow}>
                      <View style={styles.rankBadge}><Text style={styles.rankBadgeText}>{r.rank}</Text></View>
                      <Text style={styles.lbMiniName} numberOfLines={1}>
                        {r.name} {r.is_me ? "(You)" : ""}
                      </Text>
                      <Text style={styles.lbMiniScore}>{r.score_label}</Text>
                    </View>
                  ))}
                </View>
              )}
            </View>
          )}
        </ScrollView>

        {/* Sticky Bottom Your Rank Banner (1000025130.png) */}
        <View style={styles.myRankSticky}>
          <View style={{ flex: 1 }}>
            <Text style={styles.myRankLabel}>Your Rank</Text>
            <Text style={styles.myRankValue}>
              {myRank?.ranked ? `#${myRank.rank} (${myRank.score_label})` : "Not in Top 10 Yet!"}
            </Text>
          </View>
          <TouchableOpacity style={styles.myRankBtn} onPress={() => setScreen("practice")}>
            <Text style={styles.myRankBtnText}>🏆 Take Mock Test & Improve</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  };

  // ── SCREEN 5: AI TEACHER ───────────────────────────────────────────────────
  const renderAITeacher = () => (
    <View style={{ flex: 1 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>AI Teacher</Text>
        <TouchableOpacity onPress={() => setAiLang(aiLang === "hi" ? "en" : "hi")}>
          <Text style={{ color: PALETTE.gold, fontWeight: "800" }}>{aiLang.toUpperCase()}</Text>
        </TouchableOpacity>
      </View>
      <ScrollView style={{ flex: 1 }} contentContainerStyle={{ padding: 16, paddingBottom: 90 }}>
        <View style={styles.aiHeroBox}>
          <Image source={AI_ROBOT} style={styles.aiRobotHeroImg} resizeMode="cover" />
          <View style={{ flex: 1, marginLeft: 14 }}>
            <Text style={styles.aiHeroTitle}>Hello {displayName}!</Text>
            <Text style={styles.aiHeroSub}>What would you like to learn today?</Text>
            <View style={styles.aiScopeChip}>
              <Text style={styles.aiScopeChipText} numberOfLines={1}>
                {activeScopeSummary || "Select Exam from Home"}
              </Text>
            </View>
          </View>
        </View>

        {aiMessages.length === 0 && (
          <View style={{ marginTop: 10 }}>
            {[
              "Explain today's important chapter step-by-step",
              "Solve my doubt with simple examples",
              "Ask me a practice question from my syllabus",
              "Give 5 AI-Generated Practice questions (Not Official PYQ)",
            ].map((prompt) => (
              <TouchableOpacity key={prompt} style={styles.promptChip} onPress={() => handleSendAI(prompt)}>
                <Text style={styles.promptChipText}>{prompt}</Text>
              </TouchableOpacity>
            ))}
          </View>
        )}

        {aiMessages.map((m) => (
          <View key={m.id} style={[styles.chatBubble, m.role === "user" ? styles.chatUser : styles.chatBot]}>
            <Text style={{ color: m.role === "user" ? "#FFF" : PALETTE.ink, fontSize: 14, lineHeight: 20 }}>{m.text}</Text>
            {!!m.meta && <Text style={{ color: PALETTE.muted, fontSize: 11, marginTop: 4 }}>{m.meta}</Text>}
          </View>
        ))}
        {aiLoading && <ActivityIndicator color={PALETTE.purple} style={{ marginVertical: 12 }} />}
        {!!upgradeBanner && (
          <View style={[styles.card, { borderColor: PALETTE.gold, backgroundColor: "#FEF9C3" }]}>
            <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 14 }}>⚡ Upgrade Your Plan</Text>
            <Text style={{ color: PALETTE.ink, marginVertical: 6, fontSize: 13 }}>{upgradeBanner}</Text>
            <TouchableOpacity style={styles.primaryBtn} onPress={() => { setUpgradeBanner(""); setScreen("subscription"); }}>
              <Text style={styles.primaryBtnText}>View Plans (Starts ₹99) →</Text>
            </TouchableOpacity>
          </View>
        )}
      </ScrollView>

      <View style={styles.chatInputBar}>
        <TextInput
          style={styles.chatInput}
          placeholder="Type your question..."
          placeholderTextColor={PALETTE.muted}
          value={aiInput}
          onChangeText={setAiInput}
        />
        <TouchableOpacity style={styles.chatSendBtn} onPress={() => handleSendAI()}>
          <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 16 }}>➤</Text>
        </TouchableOpacity>
      </View>
    </View>
  );

  // ── SCREEN 6: PRACTICE & LIVE CBT MOCK TEST ────────────────────────────────
  const renderPractice = () => {
    if (activeMock) {
      const qs: any[] = activeMock.questions || [];
      return (
        <View style={{ flex: 1 }}>
          <View style={styles.subHeader}>
            <TouchableOpacity onPress={() => setActiveMock(null)}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
            <Text style={styles.subHeaderTitle} numberOfLines={1}>{activeMock.title}</Text>
            <Text style={{ color: PALETTE.gold, fontWeight: "800" }}>{qs.length} Qs</Text>
          </View>
          <ScrollView contentContainerStyle={{ padding: 16, paddingBottom: 100 }}>
            {qs.map((q, idx) => (
              <View key={q.question_id} style={styles.card}>
                <Text style={styles.qTitle}>Q{idx + 1}. {q.prompt_text}</Text>
                {(q.options || []).map((opt: any) => {
                  const key = opt.key || opt.label || String(opt);
                  const val = opt.text || opt.value || String(opt);
                  const sel = mockAnswers[q.question_id] === key;
                  return (
                    <TouchableOpacity
                      key={key}
                      style={[styles.optBtn, sel && styles.optBtnSel]}
                      onPress={() => setMockAnswers({ ...mockAnswers, [q.question_id]: key })}
                    >
                      <Text style={[styles.optText, sel && { color: "#FFF" }]}>{key}. {val}</Text>
                    </TouchableOpacity>
                  );
                })}
              </View>
            ))}
            <TouchableOpacity style={styles.primaryBtn} onPress={handleSubmitMock} disabled={mockLoading}>
              <Text style={styles.primaryBtnText}>{mockLoading ? "Scoring on Server..." : "Submit Mock Test →"}</Text>
            </TouchableOpacity>
          </ScrollView>
        </View>
      );
    }

    return (
      <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>🎯 Practice & Mock Tests</Text>
          <TouchableOpacity onPress={() => setScreen("exam_hub")}>
            <Text style={{ color: PALETTE.gold, fontWeight: "700" }}>Switch</Text>
          </TouchableOpacity>
        </View>
        <View style={styles.bodyPad}>
          <View style={styles.card}>
            <Text style={styles.secTitle}>Active Exam Scope</Text>
            <Text style={{ color: PALETTE.slate, marginTop: 4 }}>{activeScopeSummary || "All Exams"}</Text>
          </View>

          {!!busyMsg && <Text style={styles.errorText}>{busyMsg}</Text>}

          <Text style={[styles.secTitle, { marginTop: 12 }]}>Published CBT Mock Tests ({mockTests.length})</Text>
          {mockTests.length === 0 ? (
            <View style={styles.card}>
              <Text style={{ color: PALETTE.slate }}>
                Is exam ke liye abhi koi published Mock Test nahi hai. Admin Panel se test publish hote hi yahan live dikhega.
              </Text>
            </View>
          ) : (
            mockTests.map((t) => (
              <TouchableOpacity key={t.id} style={styles.examRowCard} onPress={() => handleStartMock(t.id, t.title)}>
                <View style={[styles.emblemCircleSmall, { backgroundColor: PALETTE.purple }]}>
                  <Text style={styles.emblemTextSmall}>CBT</Text>
                </View>
                <View style={{ flex: 1, marginLeft: 12 }}>
                  <Text style={styles.examRowTitle}>{t.title}</Text>
                  <Text style={styles.examRowSub}>
                    {t.duration_minutes} mins • +{t.marks_per_correct} / -{t.negative_marks}
                  </Text>
                </View>
                <Text style={{ color: PALETTE.purple, fontWeight: "800" }}>Start →</Text>
              </TouchableOpacity>
            ))
          )}
        </View>
      </ScrollView>
    );
  };

  // ── SCREEN 7: DIAGNOSTIC TEST ──────────────────────────────────────────────
  const renderDiagnostic = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>📊 Diagnostic Test</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.diagHero}>
          <Text style={{ fontSize: 36 }}>📈</Text>
          <Text style={styles.diagHeroTitle}>Find Your Learning Level</Text>
          <Text style={styles.diagHeroSub}>Take a quick server-scored test and get a personalized study plan.</Text>
          <TouchableOpacity style={styles.goldCta} onPress={handleStartDiagnostic} disabled={diagLoading}>
            <Text style={styles.goldCtaText}>{diagLoading ? "Starting..." : "Start Diagnostic →"}</Text>
          </TouchableOpacity>
        </View>

        {!!diagError && <Text style={styles.errorText}>{diagError}</Text>}

        {diagSession?.current_question && (
          <View style={styles.card}>
            <Text style={styles.qTitle}>{diagSession.current_question.prompt_text}</Text>
            {(diagSession.current_question.options || []).map((opt: any) => {
              const key = opt.key || String(opt);
              const val = opt.text || String(opt);
              return (
                <TouchableOpacity key={key} style={styles.optBtn} onPress={() => handleAnswerDiagnostic(key)}>
                  <Text style={styles.optText}>{key}. {val}</Text>
                </TouchableOpacity>
              );
            })}
          </View>
        )}

        {diagReport && (
          <View style={styles.card}>
            <Text style={styles.secTitle}>Diagnostic Report Ready ✅</Text>
            <Text style={{ color: PALETTE.slate, marginTop: 6 }}>{JSON.stringify(diagReport, null, 2)}</Text>
          </View>
        )}

        <View style={styles.card}>
          <Text style={styles.secTitle}>What You'll Get?</Text>
          {["Your current level", "Personalized study plan", "Recommended weak topics"].map((x) => (
            <Text key={x} style={{ color: PALETTE.slate, marginTop: 6, fontSize: 14 }}>✅  {x}</Text>
          ))}
        </View>
      </View>
    </ScrollView>
  );

  // ── SCREEN 8: SCOPED CLASS PDFs ────────────────────────────────────────────
  const renderPdfs = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>📄 Class & Exam PDFs</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.card}>
          <Text style={styles.secTitle}>Strict Syllabus Filter Active</Text>
          <Text style={{ color: PALETTE.slate, marginTop: 4 }}>
            Sirf {activeScopeSummary || "selected class/exam"} ke hi PDFs yahan dikhenge (zero mixing).
          </Text>
        </View>
        {pdfDocs.length === 0 ? (
          <View style={styles.card}>
            <Text style={{ color: PALETTE.slate }}>
              Abhi is class/exam ke liye koi published PDF upload nahi hua hai. Admin Panel se PDF publish hote hi yahan dikhega.
            </Text>
          </View>
        ) : (
          pdfDocs.map((d) => (
            <View key={d.id} style={styles.examRowCard}>
              <View style={[styles.emblemCircleSmall, { backgroundColor: "#BE185D" }]}>
                <Text style={styles.emblemTextSmall}>PDF</Text>
              </View>
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={styles.examRowTitle}>{d.title}</Text>
                <Text style={styles.examRowSub}>
                  {d.class_or_level || "General"} • {d.subject_name || "All"} • {d.total_pages} pages
                </Text>
              </View>
            </View>
          ))
        )}
      </View>
    </ScrollView>
  );

  // ── SCREEN 9: PROFILE & MODULAR SETTINGS ───────────────────────────────────
  const renderProfile = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.profileArc}>
        <TouchableOpacity style={styles.profileGear} onPress={() => setScreen("settings")}>
          <Text style={{ fontSize: 20 }}>⚙️</Text>
        </TouchableOpacity>
      </View>
      <View style={styles.profileAvatarWrap}>
        <View style={styles.profileAvatarCircle}>
          <Text style={styles.profileAvatarText}>{initials}</Text>
        </View>
        <Text style={styles.profileName}>{displayName}</Text>
        <Text style={styles.profileSub}>{activeScopeSummary || user?.email}</Text>
        <View style={styles.goldBadge}>
          <Text style={styles.goldBadgeText}>👑 StudyVerse Learner</Text>
        </View>
      </View>

      <View style={[styles.card, { marginHorizontal: 16 }]}>
        {[
          { label: "💎 Subscription & Plans (₹99–₹1999)", target: "subscription" as Screen },
          { label: "🏆 Leaderboard", target: "leaderboard" as Screen },
          { label: "📈 My Performance", target: "performance" as Screen },
          { label: "📅 Study Planner", target: "planner" as Screen },
          { label: "📝 My Notes", target: "notes" as Screen },
          { label: "📄 Scoped Class PDFs", target: "pdfs" as Screen },
          { label: "🎁 Refer & Earn", target: "refer" as Screen },
          { label: "🗺️ Change State / Exam Setup", target: "exam_hub" as Screen },
          { label: "⚙️ Settings & Security", target: "settings" as Screen },
        ].map((item) => (
          <TouchableOpacity key={item.label} style={styles.menuRow} onPress={() => setScreen(item.target)}>
            <Text style={styles.menuRowText}>{item.label}</Text>
            <Text style={{ color: PALETTE.muted, fontSize: 18 }}>›</Text>
          </TouchableOpacity>
        ))}
        <TouchableOpacity style={[styles.menuRow, { borderBottomWidth: 0 }]} onPress={handleLogout}>
          <Text style={[styles.menuRowText, { color: PALETTE.danger }]}>🚪 Logout</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );

  const renderSettings = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("profile")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>⚙️ Settings</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.card}>
          <Text style={styles.secTitle}>Account & Syllabus</Text>
          <TouchableOpacity style={styles.menuRow} onPress={() => setScreen("exam_hub")}>
            <Text style={styles.menuRowText}>📍 State / Exam / Subjects</Text>
            <Text style={{ color: PALETTE.royalBright, fontWeight: "700" }}>Change ›</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.menuRow} onPress={() => setAiLang(aiLang === "hi" ? "en" : "hi")}>
            <Text style={styles.menuRowText}>🌐 AI Language</Text>
            <Text style={{ color: PALETTE.purple, fontWeight: "700" }}>{aiLang === "hi" ? "Hindi" : "English"}</Text>
          </TouchableOpacity>
          <View style={[styles.menuRow, { borderBottomWidth: 0 }]}>
            <Text style={styles.menuRowText}>🛡️ Anti-Hacker Security Shield</Text>
            <Text style={{ color: PALETTE.success, fontWeight: "800" }}>ACTIVE</Text>
          </View>
        </View>
      </View>
    </ScrollView>
  );

  // ── SCREEN 10: TROPHY RESULT SCREEN ────────────────────────────────────────
  const renderResult = () => (
    <SafeAreaView style={styles.resultRoot}>
      <Image source={GOLD_TROPHY} style={styles.resultTrophyImg} resizeMode="cover" />
      <Text style={styles.resultTitle}>Excellent!</Text>
      <Text style={styles.resultSub}>You have completed {mockResult?.title || "the test"}</Text>

      <View style={styles.resultStatsCard}>
        <View style={styles.resultStatCol}>
          <Text style={styles.resultStatLabel}>Score</Text>
          <Text style={styles.resultStatVal}>{Math.round(Number(mockResult?.percentage || 0))}%</Text>
        </View>
        <View style={styles.resultStatCol}>
          <Text style={styles.resultStatLabel}>Correct</Text>
          <Text style={styles.resultStatVal}>
            {mockResult?.correct_count || 0}/{mockResult?.total_questions || 0}
          </Text>
        </View>
        <View style={styles.resultStatCol}>
          <Text style={styles.resultStatLabel}>Time</Text>
          <Text style={styles.resultStatVal}>{mockResult?.elapsedLabel || "00:00"}</Text>
        </View>
      </View>

      <TouchableOpacity style={[styles.primaryBtn, { width: "86%" }]} onPress={() => setScreen("leaderboard")}>
        <Text style={styles.primaryBtnText}>View Leaderboard Rank →</Text>
      </TouchableOpacity>
      <TouchableOpacity style={[styles.whiteOutlineBtn, { width: "86%", marginTop: 12 }]} onPress={() => setScreen("home")}>
        <Text style={{ color: PALETTE.royalDeep, fontWeight: "800" }}>Back to Home</Text>
      </TouchableOpacity>
    </SafeAreaView>
  );

  // ── SIMPLE LIVE DATA SCREENS (NOTES / PLANNER / PERFORMANCE / COACH / REFER) ──
  const renderNotes = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>📝 My Notes</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.card}>
          <TextInput style={styles.input} placeholder="Note title..." value={noteTitle} onChangeText={setNoteTitle} />
          <TextInput style={[styles.input, { height: 80 }]} placeholder="Write note..." multiline value={noteBody} onChangeText={setNoteBody} />
          <TouchableOpacity style={styles.primaryBtn} onPress={handleCreateNote}>
            <Text style={styles.primaryBtnText}>Save Note</Text>
          </TouchableOpacity>
        </View>
        {notesList.map((n) => (
          <View key={n.id} style={styles.card}>
            <Text style={styles.examRowTitle}>{n.title}</Text>
            <Text style={{ color: PALETTE.slate, marginTop: 4 }}>{n.body}</Text>
          </View>
        ))}
      </View>
    </ScrollView>
  );

  const renderGenericDataScreen = (title: string, data: Record<string, any> | null, emptyText: string) => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>{title}</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.card}>
          <Text style={{ color: PALETTE.slate, lineHeight: 20 }}>
            {data ? JSON.stringify(data, null, 2) : emptyText}
          </Text>
        </View>
      </View>
    </ScrollView>
  );

  const renderSubscription = () => (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("profile")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>💎 Subscription & Plans</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={[styles.card, { backgroundColor: PALETTE.royalDeep, borderColor: PALETTE.gold }]}>
          <Text style={{ color: PALETTE.gold, fontWeight: "900", fontSize: 13 }}>ACTIVE PLAN</Text>
          <Text style={{ color: "#FFF", fontSize: 22, fontWeight: "900", marginTop: 4 }}>
            {mySub?.plan_name || "Free Starter"}
          </Text>
          <Text style={{ color: "#DBEAFE", fontSize: 13, marginTop: 4 }}>
            Today's AI Tickets: {mySub?.daily_ai_tickets_remaining ?? 5} / {mySub?.daily_ai_tickets_limit ?? 5} left
          </Text>
        </View>

        {!!orderNotice && <Text style={styles.noticeText}>{orderNotice}</Text>}

        <Text style={[styles.secTitle, { marginBottom: 10 }]}>Choose Your Study Plan</Text>
        {plansList.filter((p) => Number(p.price_inr) > 0).map((p) => (
          <View key={p.slug} style={styles.card}>
            <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
              <Text style={styles.examRowTitle}>{p.name}</Text>
              <Text style={{ color: PALETTE.purple, fontWeight: "900", fontSize: 18 }}>₹{Math.round(Number(p.price_inr))}</Text>
            </View>
            <Text style={{ color: PALETTE.slate, fontSize: 12, marginTop: 4 }}>
              {p.quotas?.tagline || `${p.quotas?.daily_ai_tickets || 15} AI tickets/day • ${p.duration_days} days`}
            </Text>
            <TouchableOpacity
              style={[styles.primaryBtn, { marginTop: 10, paddingVertical: 10 }]}
              onPress={async () => {
                setOrderNotice("Creating secure Razorpay order...");
                const r = await mobileApi.createRazorpayOrder(p.slug);
                setOrderNotice(r.success ? (r.data?.notice || "Order created!") : (r.error?.message || "Order error."));
              }}
            >
              <Text style={styles.primaryBtnText}>Activate {p.name} →</Text>
            </TouchableOpacity>
          </View>
        ))}

        {paymentHistory.length > 0 && (
          <View style={styles.card}>
            <Text style={styles.secTitle}>Payment History</Text>
            {paymentHistory.map((o) => (
              <View key={o.id} style={styles.menuRow}>
                <Text style={styles.menuRowText}>{o.plan_name} (₹{o.amount_inr})</Text>
                <Text style={{ color: o.backend_verified ? PALETTE.success : PALETTE.muted, fontWeight: "700" }}>{o.status}</Text>
              </View>
            ))}
          </View>
        )}
      </View>
    </ScrollView>
  );

  if (screen === "result") return renderResult();

  return (
    <SafeAreaView style={styles.root}>
      <StatusBar barStyle="light-content" backgroundColor={PALETTE.royalDeep} />
      {screen === "exam_hub" && renderExamHub()}
      {screen === "home" && renderHome()}
      {screen === "leaderboard" && renderLeaderboardScreen()}
      {screen === "ai" && renderAITeacher()}
      {screen === "practice" && renderPractice()}
      {screen === "diagnostic" && renderDiagnostic()}
      {screen === "pdfs" && renderPdfs()}
      {screen === "notes" && renderNotes()}
      {screen === "profile" && renderProfile()}
      {screen === "settings" && renderSettings()}
      {screen === "subscription" && renderSubscription()}
      {screen === "planner" && renderGenericDataScreen("📅 Study Planner", planData, "Today's plan load ho raha hai...")}
      {screen === "performance" && renderGenericDataScreen("🏆 Performance", perfData, "Performance analytics load ho raha hai...")}
      {screen === "coach" && renderGenericDataScreen("🎯 AI Topper Coach", coachData, "AI Coach overview load ho raha hai...")}
      {screen === "refer" && renderGenericDataScreen("🎁 Refer & Earn", referralData, "Referral dashboard load ho raha hai...")}

      {screen !== "leaderboard" && renderBottomNav()}

      {/* STATE PICKER MODAL (ALL 28 STATES + 8 UTs) */}
      <Modal visible={stateModalOpen} animationType="slide" transparent>
        <View style={styles.modalBackdrop}>
          <View style={styles.modalSheet}>
            <View style={styles.secHeader}>
              <Text style={styles.secTitle}>🇮🇳 Select Your State / UT</Text>
              <TouchableOpacity onPress={() => setStateModalOpen(false)}>
                <Text style={{ color: PALETTE.danger, fontWeight: "800" }}>Close</Text>
              </TouchableOpacity>
            </View>
            <ScrollView style={{ maxHeight: 420 }}>
              {statesList.map((st) => (
                <TouchableOpacity
                  key={st.code}
                  style={[styles.menuRow, selectedStateCode === st.code && { backgroundColor: "#EFF6FF" }]}
                  onPress={() => {
                    setSelectedStateCode(st.code);
                    setStateModalOpen(false);
                  }}
                >
                  <View>
                    <Text style={styles.menuRowText}>{st.name}</Text>
                    {!!st.board && <Text style={{ color: PALETTE.muted, fontSize: 12 }}>{st.board}</Text>}
                  </View>
                  {selectedStateCode === st.code && <Text style={{ color: PALETTE.royalBright, fontWeight: "800" }}>✓</Text>}
                </TouchableOpacity>
              ))}
            </ScrollView>
          </View>
        </View>
      </Modal>

      {/* CASCADING EXAM -> CLASS -> SUBJECT SETUP MODAL */}
      <Modal visible={!!setupExam} animationType="slide" transparent>
        <View style={styles.modalBackdrop}>
          <View style={styles.modalSheet}>
            <View style={styles.secHeader}>
              <Text style={styles.secTitle} numberOfLines={1}>{setupExam?.name}</Text>
              <TouchableOpacity onPress={() => setSetupExam(null)}>
                <Text style={{ color: PALETTE.danger, fontWeight: "800" }}>Close</Text>
              </TouchableOpacity>
            </View>
            <Text style={{ color: PALETTE.muted, fontSize: 12, marginBottom: 10 }}>
              {setupExam?.authority} • State: {currentStateObj.name}
            </Text>

            {setupExam?.has_classes && (
              <>
                <Text style={{ fontWeight: "700", color: PALETTE.ink, marginBottom: 6 }}>Select Class</Text>
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }}>
                  {(setupExam.classes || []).map((cls) => (
                    <TouchableOpacity
                      key={cls}
                      style={[styles.chipBtn, setupClass === cls && styles.chipBtnActive]}
                      onPress={() => refreshSetupSubjects(setupExam, cls, setupStream)}
                    >
                      <Text style={[styles.chipText, setupClass === cls && { color: "#FFF" }]}>{cls}</Text>
                    </TouchableOpacity>
                  ))}
                </ScrollView>
                {(setupClass === "Class 11" || setupClass === "Class 12") && (
                  <View style={{ flexDirection: "row", marginBottom: 10 }}>
                    {["Science", "Commerce", "Arts"].map((stm) => (
                      <TouchableOpacity
                        key={stm}
                        style={[styles.chipBtn, setupStream === stm && styles.chipBtnActive]}
                        onPress={() => refreshSetupSubjects(setupExam, setupClass, stm)}
                      >
                        <Text style={[styles.chipText, setupStream === stm && { color: "#FFF" }]}>{stm}</Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                )}
              </>
            )}

            <Text style={{ fontWeight: "700", color: PALETTE.ink, marginBottom: 6 }}>
              Subjects for this Exam ({pickedSubjects.length} selected)
            </Text>
            <ScrollView style={{ maxHeight: 220, marginBottom: 12 }}>
              {setupSubjects.map((sub) => {
                const on = pickedSubjects.includes(sub);
                return (
                  <TouchableOpacity
                    key={sub}
                    style={[styles.subjectRow, on && styles.subjectRowOn]}
                    onPress={() =>
                      setPickedSubjects(on ? pickedSubjects.filter((x) => x !== sub) : [...pickedSubjects, sub])
                    }
                  >
                    <Text style={{ color: PALETTE.ink, flex: 1 }}>{sub}</Text>
                    <Text style={{ color: on ? PALETTE.success : PALETTE.muted, fontWeight: "800" }}>
                      {on ? "✓" : "+"}
                    </Text>
                  </TouchableOpacity>
                );
              })}
            </ScrollView>

            {!!setupNotice && <Text style={styles.errorText}>{setupNotice}</Text>}
            <TouchableOpacity style={styles.primaryBtn} onPress={saveExamSelection} disabled={setupSaving}>
              <Text style={styles.primaryBtnText}>
                {setupSaving ? "Saving..." : "Lock Exam & Start Learning →"}
              </Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: PALETTE.bg },
  bodyPad: { padding: 16 },
  // Splash
  splashRoot: { flex: 1, backgroundColor: PALETTE.royalDeep, justifyContent: "space-between" },
  splashCenter: { flex: 1, alignItems: "center", justifyContent: "center" },
  splashLogoImg: { width: 170, height: 170, borderRadius: 34 },
  heroMascotImg: { width: 108, height: 120, borderRadius: 20, marginLeft: 8, borderWidth: 2, borderColor: "rgba(255,208,0,0.65)" },
  toolIconImg: { width: 42, height: 42, borderRadius: 12, marginRight: 10 },
  toolBadgeBox: { width: 40, height: 40, borderRadius: 12, alignItems: "center", justifyContent: "center", marginRight: 10 },
  toolBadgeText: { color: "#FFF", fontWeight: "900", fontSize: 12 },
  aiRobotHeroImg: { width: 88, height: 88, borderRadius: 22, borderWidth: 2, borderColor: "#FFFFFF" },
  aiScopeChip: { backgroundColor: "#1D4ED8", borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4, marginTop: 6, alignSelf: "flex-start" },
  aiScopeChipText: { color: "#FFF", fontSize: 11, fontWeight: "800" },
  lbMiniTrophyImg: { width: 42, height: 42, borderRadius: 12, marginRight: 10 },
  lbHeroTrophyImg: { width: 76, height: 76, borderRadius: 20, borderWidth: 2, borderColor: "#FFD000" },
  resultTrophyImg: { width: 132, height: 132, borderRadius: 28, borderWidth: 3, borderColor: "#FFD000" },
  navIconPill: { width: 28, height: 28, borderRadius: 10, backgroundColor: "#E2E8F0", alignItems: "center", justifyContent: "center" },
  navIconPillActive: { backgroundColor: "#1D4ED8" },
  navIconText: { fontSize: 12, fontWeight: "900", color: "#334155" },
  authLogoImg: { width: 96, height: 96, borderRadius: 22, marginTop: 12 },
  miniLogoImg: { width: 44, height: 44, borderRadius: 10, marginRight: 10 },
  splashLogoBox: {
    width: 112, height: 112, borderRadius: 28, backgroundColor: PALETTE.royalMid,
    borderWidth: 3, borderColor: PALETTE.gold, alignItems: "center", justifyContent: "center",
  },
  splashCap: { fontSize: 30 },
  splashSV: { fontSize: 36, fontWeight: "900", color: "#FFF", marginTop: -4 },
  splashTitle: { fontSize: 32, fontWeight: "900", color: "#FFF", marginTop: 18 },
  splashTag: { color: "#DBEAFE", fontSize: 15, marginTop: 6, letterSpacing: 1 },
  splashBottomWave: {
    backgroundColor: "#FFF", borderTopLeftRadius: 36, borderTopRightRadius: 36,
    paddingVertical: 28, alignItems: "center", borderTopWidth: 5, borderTopColor: PALETTE.gold,
  },
  splashBottomTitle: { fontSize: 18, fontWeight: "800", color: PALETTE.ink, marginTop: 10 },
  splashBottomSub: { fontSize: 13, color: PALETTE.muted, marginTop: 4 },
  // Auth
  authRoot: { flex: 1, backgroundColor: "#FFF" },
  authScroll: { padding: 24, paddingBottom: 56, alignItems: "center" },
  authLogoTile: {
    width: 78, height: 78, borderRadius: 22, backgroundColor: PALETTE.royalDeep,
    borderWidth: 2, borderColor: PALETTE.gold, alignItems: "center", justifyContent: "center", marginTop: 16,
  },
  authLogoSV: { color: "#FFF", fontSize: 22, fontWeight: "900" },
  authHeading: { fontSize: 26, fontWeight: "900", color: PALETTE.ink, marginTop: 12 },
  authSub: { fontSize: 14, color: PALETTE.muted, marginBottom: 20 },
  authToggle: {
    flexDirection: "row", backgroundColor: "#F1F5F9", borderRadius: 999, padding: 4, width: "100%", marginBottom: 16,
  },
  authToggleBtn: { flex: 1, paddingVertical: 11, borderRadius: 999, alignItems: "center" },
  authToggleActive: { backgroundColor: PALETTE.purple },
  authToggleText: { fontWeight: "700", color: PALETTE.slate },
  authToggleTextActive: { color: "#FFF" },
  input: {
    width: "100%", backgroundColor: "#F8FAFC", borderWidth: 1, borderColor: PALETTE.border,
    borderRadius: 14, paddingHorizontal: 14, paddingVertical: 12, fontSize: 14, color: PALETTE.ink, marginBottom: 12,
  },
  passRow: { flexDirection: "row", alignItems: "center", width: "100%", marginBottom: 12 },
  eyeBtn: { paddingHorizontal: 12, paddingVertical: 12 },
  authRowBetween: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", width: "100%", marginBottom: 14 },
  rememberRow: { flexDirection: "row", alignItems: "center" },
  checkbox: { width: 18, height: 18, borderRadius: 5, borderWidth: 1.5, borderColor: PALETTE.purple, alignItems: "center", justifyContent: "center", marginRight: 8 },
  checkboxOn: { backgroundColor: PALETTE.purple },
  rememberText: { color: PALETTE.slate, fontSize: 13 },
  forgotText: { color: PALETTE.royalBright, fontWeight: "700", fontSize: 13 },
  primaryBtn: {
    width: "100%", backgroundColor: PALETTE.purple, borderRadius: 999, paddingVertical: 14, alignItems: "center",
  },
  primaryBtnText: { color: "#FFF", fontWeight: "800", fontSize: 15 },
  orText: { color: PALETTE.muted, marginVertical: 14, fontSize: 13 },
  socialRow: { flexDirection: "row", width: "100%", justifyContent: "space-between" },
  socialBtn: {
    flex: 1, borderWidth: 1, borderColor: PALETTE.border, borderRadius: 999,
    paddingVertical: 11, alignItems: "center", marginHorizontal: 5, backgroundColor: "#FFF",
  },
  socialBtnText: { fontWeight: "700", color: PALETTE.ink },
  errorText: { color: PALETTE.danger, fontSize: 13, marginBottom: 10, textAlign: "center" },
  noticeText: { color: PALETTE.royalBright, fontSize: 13, marginBottom: 10, textAlign: "center" },
  // Exam Hub (1000025127.png)
  hubHeader: {
    backgroundColor: PALETTE.royalDeep, paddingHorizontal: 16, paddingTop: 14, paddingBottom: 18,
    borderBottomLeftRadius: 28, borderBottomRightRadius: 28,
  },
  hubTopRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  hubLogoRow: { flexDirection: "row", alignItems: "center" },
  miniSvBox: {
    width: 42, height: 42, borderRadius: 12, backgroundColor: PALETTE.royalMid,
    borderWidth: 2, borderColor: PALETTE.gold, alignItems: "center", justifyContent: "center", marginRight: 10,
  },
  miniSvText: { color: "#FFF", fontWeight: "900", fontSize: 16 },
  hubBrand: { color: "#FFF", fontSize: 20, fontWeight: "900" },
  hubBrandSub: { color: "#BFDBFE", fontSize: 12 },
  backDashPill: { backgroundColor: PALETTE.gold, paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999 },
  backDashText: { color: PALETTE.royalDeep, fontWeight: "800", fontSize: 12 },
  hubBanner: {
    marginTop: 14, backgroundColor: PALETTE.royalMid, borderRadius: 20, padding: 14,
    flexDirection: "row", alignItems: "center", borderWidth: 1.5, borderColor: PALETTE.gold,
  },
  hubBannerTitle: { color: "#FFF", fontSize: 19, fontWeight: "900" },
  hubBannerSub: { color: "#DBEAFE", fontSize: 12, marginTop: 2 },
  searchBar: {
    flexDirection: "row", alignItems: "center", backgroundColor: "#FFF", borderRadius: 999,
    paddingHorizontal: 14, borderWidth: 1, borderColor: PALETTE.border, marginBottom: 12,
  },
  stateSelectorBar: {
    flexDirection: "row", alignItems: "center", backgroundColor: "#DBEAFE", borderRadius: 16,
    padding: 12, marginBottom: 14, borderWidth: 1, borderColor: "#93C5FD",
  },
  stateSelectorTitle: { fontWeight: "800", color: PALETTE.royalDeep, fontSize: 14 },
  stateSelectorSub: { color: PALETTE.slate, fontSize: 11 },
  statePill: { backgroundColor: "#FFF", paddingHorizontal: 12, paddingVertical: 7, borderRadius: 999 },
  statePillText: { fontWeight: "800", color: PALETTE.royalDeep, fontSize: 12 },
  secHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 10 },
  secTitle: { fontSize: 17, fontWeight: "800", color: PALETTE.ink },
  secLink: { fontSize: 13, fontWeight: "700", color: PALETTE.royalBright },
  twoColGrid: { flexDirection: "row", flexWrap: "wrap", justifyContent: "space-between", marginBottom: 10 },
  catCard: {
    width: "48.5%", borderRadius: 16, padding: 12, flexDirection: "row", alignItems: "center",
    marginBottom: 10, borderWidth: 2,
  },
  catTitle: { fontWeight: "800", color: PALETTE.ink, fontSize: 13 },
  catSub: { color: PALETTE.slate, fontSize: 11, marginTop: 1 },
  popCard: {
    width: 110, backgroundColor: "#FFF", borderRadius: 16, padding: 10, marginRight: 10,
    alignItems: "center", borderWidth: 1, borderColor: PALETTE.border,
  },
  emblemImgLarge: { width: 52, height: 52, borderRadius: 26, marginBottom: 6, backgroundColor: "#FFF", borderWidth: 1, borderColor: "#E2E8F0" },
  emblemImgSmall: { width: 48, height: 48, borderRadius: 24, backgroundColor: "#FFF", borderWidth: 1, borderColor: "#E2E8F0" },
  emblemCircle: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", marginBottom: 6 },
  emblemText: { color: "#FFF", fontWeight: "900", fontSize: 11 },
  popName: { fontWeight: "800", color: PALETTE.ink, fontSize: 12, textAlign: "center" },
  popAuth: { color: PALETTE.muted, fontSize: 10, marginTop: 2 },
  examRowCard: {
    flexDirection: "row", alignItems: "center", backgroundColor: "#FFF", borderRadius: 16,
    padding: 12, marginBottom: 10, borderWidth: 1, borderColor: PALETTE.border,
  },
  emblemCircleSmall: { width: 42, height: 42, borderRadius: 12, alignItems: "center", justifyContent: "center" },
  emblemTextSmall: { color: "#FFF", fontWeight: "900", fontSize: 11 },
  examRowTitle: { fontWeight: "800", color: PALETTE.ink, fontSize: 14 },
  examRowSub: { color: PALETTE.muted, fontSize: 12, marginTop: 2 },
  // Personalized Home (1000025129.png)
  homeHeader: {
    backgroundColor: PALETTE.royalDeep, paddingHorizontal: 16, paddingTop: 12, paddingBottom: 20,
    borderBottomLeftRadius: 30, borderBottomRightRadius: 30,
  },
  homeTopBar: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  bellBadge: { width: 36, height: 36, borderRadius: 18, backgroundColor: "rgba(255,255,255,0.16)", alignItems: "center", justifyContent: "center", marginRight: 8 },
  avatarMini: { width: 36, height: 36, borderRadius: 18, backgroundColor: PALETTE.purple, alignItems: "center", justifyContent: "center" },
  avatarMiniText: { color: "#FFF", fontWeight: "900", fontSize: 14 },
  greetingSmall: { color: "#BFDBFE", fontSize: 14, marginTop: 10 },
  greetingName: { color: "#FFF", fontSize: 22, fontWeight: "900" },
  activeScopePill: {
    marginTop: 10, flexDirection: "row", justifyContent: "space-between", alignItems: "center",
    backgroundColor: "rgba(255,255,255,0.15)", borderRadius: 999, paddingHorizontal: 14, paddingVertical: 8,
    borderWidth: 1, borderColor: "rgba(250,204,21,0.6)",
  },
  activeScopeText: { color: "#FFF", fontWeight: "700", fontSize: 12, flex: 1 },
  activeScopeChange: { color: PALETTE.gold, fontWeight: "800", fontSize: 12, marginLeft: 8 },
  heroCard: {
    marginTop: 14, backgroundColor: PALETTE.royalBright, borderRadius: 22, padding: 16,
    flexDirection: "row", alignItems: "center",
  },
  heroTitle: { color: "#FFF", fontSize: 17, fontWeight: "900" },
  heroSub: { color: "#DBEAFE", fontSize: 12, marginTop: 4, marginBottom: 12 },
  goldCta: { backgroundColor: PALETTE.gold, paddingHorizontal: 16, paddingVertical: 9, borderRadius: 999, alignSelf: "flex-start" },
  goldCtaText: { color: PALETTE.royalDeep, fontWeight: "900", fontSize: 13 },
  toolCard: {
    width: "48.5%", borderRadius: 18, padding: 12, flexDirection: "row", alignItems: "center", marginBottom: 10,
    borderWidth: 1, borderColor: "rgba(15,23,42,0.06)", elevation: 2,
  },
  toolTitle: { fontWeight: "800", color: PALETTE.ink, fontSize: 13 },
  toolSub: { color: PALETTE.slate, fontSize: 11, marginTop: 2 },
  // Leaderboard Card & Screen (1000025129.png + 1000025130.png)
  lbCard: {
    backgroundColor: PALETTE.purple, borderRadius: 22, padding: 14, marginTop: 8, overflow: "hidden",
  },
  lbCardTop: { flexDirection: "row", alignItems: "center", marginBottom: 12 },
  lbCardTitle: { color: "#FFF", fontSize: 18, fontWeight: "900" },
  lbCardSub: { color: "#EDE9FE", fontSize: 12 },
  lbViewAllBtn: { backgroundColor: "#FFF", paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999 },
  lbViewAllText: { color: PALETTE.purpleDeep, fontWeight: "800", fontSize: 12 },
  lbEmptyBox: { backgroundColor: "rgba(255,255,255,0.14)", borderRadius: 16, padding: 14, alignItems: "center" },
  lbEmptyTitle: { color: "#FFF", fontWeight: "800", fontSize: 15 },
  lbEmptySub: { color: "#EDE9FE", fontSize: 12, textAlign: "center", marginVertical: 8 },
  podiumRow: { flexDirection: "row", alignItems: "flex-end", justifyContent: "space-around", marginTop: 6 },
  podiumCol: { alignItems: "center", width: "31%" },
  podiumAvatar: { width: 46, height: 46, borderRadius: 23, backgroundColor: "#FFF", alignItems: "center", justifyContent: "center" },
  podiumInit: { color: PALETTE.royalDeep, fontWeight: "900", fontSize: 16 },
  podiumName: { color: "#FFF", fontWeight: "800", fontSize: 12, marginTop: 4 },
  podiumScore: { color: "#E0E7FF", fontWeight: "800", fontSize: 12, marginBottom: 4 },
  podiumBar: { width: "100%", borderTopLeftRadius: 12, borderTopRightRadius: 12, alignItems: "center", justifyContent: "center" },
  podiumRankNum: { color: "#FFF", fontWeight: "900", fontSize: 20 },
  lbMiniList: { backgroundColor: "#FFF", borderRadius: 16, padding: 10, marginTop: 10 },
  lbMiniRow: { flexDirection: "row", alignItems: "center", paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: "#F1F5F9" },
  rankBadge: { width: 26, height: 26, borderRadius: 13, backgroundColor: "#EDE9FE", alignItems: "center", justifyContent: "center", marginRight: 10 },
  rankBadgeText: { color: PALETTE.purpleDeep, fontWeight: "800", fontSize: 12 },
  lbMiniName: { flex: 1, color: PALETTE.ink, fontWeight: "700", fontSize: 14 },
  lbMiniScore: { color: PALETTE.purple, fontWeight: "900", fontSize: 14 },
  lbHeroBanner: {
    backgroundColor: PALETTE.royalMid, padding: 18, flexDirection: "row", alignItems: "center",
    borderBottomLeftRadius: 28, borderBottomRightRadius: 28,
  },
  lbHeroTitle: { color: "#FFF", fontSize: 19, fontWeight: "900" },
  lbHeroSub: { color: "#DBEAFE", fontSize: 13, marginTop: 3 },
  filterPillsRow: { flexDirection: "row", justifyContent: "space-around", padding: 14 },
  filterPill: { paddingHorizontal: 14, paddingVertical: 9, borderRadius: 999, backgroundColor: "#FFF", borderWidth: 1, borderColor: PALETTE.border },
  filterPillActive: { backgroundColor: PALETTE.purple, borderColor: PALETTE.purple },
  filterPillText: { fontWeight: "700", color: PALETTE.slate, fontSize: 12 },
  filterPillTextActive: { color: "#FFF" },
  tableHeadRow: { flexDirection: "row", paddingBottom: 8, borderBottomWidth: 1, borderBottomColor: PALETTE.border },
  tableHeadText: { fontWeight: "800", color: PALETTE.muted, fontSize: 12 },
  myRankSticky: {
    position: "absolute", left: 14, right: 14, bottom: 14, backgroundColor: PALETTE.purple,
    borderRadius: 20, padding: 14, flexDirection: "row", alignItems: "center", elevation: 6,
  },
  myRankLabel: { color: "#EDE9FE", fontSize: 12, fontWeight: "700" },
  myRankValue: { color: "#FFF", fontSize: 16, fontWeight: "900" },
  myRankBtn: { backgroundColor: "#FFF", paddingHorizontal: 12, paddingVertical: 9, borderRadius: 999 },
  myRankBtnText: { color: PALETTE.purpleDeep, fontWeight: "800", fontSize: 12 },
  // Common headers & cards
  subHeader: {
    backgroundColor: PALETTE.royalDeep, paddingHorizontal: 16, paddingVertical: 14,
    flexDirection: "row", alignItems: "center", justifyContent: "space-between",
  },
  subHeaderBack: { color: "#FFF", fontSize: 22, fontWeight: "800" },
  subHeaderTitle: { color: "#FFF", fontSize: 17, fontWeight: "900", flex: 1, textAlign: "center" },
  card: { backgroundColor: "#FFF", borderRadius: 18, padding: 14, marginBottom: 12, borderWidth: 1, borderColor: PALETTE.border },
  // AI Teacher
  aiHeroBox: { flexDirection: "row", alignItems: "center", backgroundColor: "#E0ECFF", borderRadius: 18, padding: 14, marginBottom: 10 },
  aiHeroTitle: { fontSize: 16, fontWeight: "900", color: PALETTE.royalDeep },
  aiHeroSub: { fontSize: 12, color: PALETTE.slate, marginTop: 2 },
  promptChip: { backgroundColor: "#FFF", borderRadius: 14, padding: 13, marginBottom: 8, borderWidth: 1, borderColor: PALETTE.border },
  promptChipText: { color: PALETTE.ink, fontWeight: "700", fontSize: 13 },
  chatBubble: { borderRadius: 16, padding: 12, marginBottom: 8, maxWidth: "88%" },
  chatUser: { backgroundColor: PALETTE.royalBright, alignSelf: "flex-end" },
  chatBot: { backgroundColor: "#FFF", alignSelf: "flex-start", borderWidth: 1, borderColor: PALETTE.border },
  chatInputBar: {
    flexDirection: "row", alignItems: "center", backgroundColor: "#FFF",
    paddingHorizontal: 12, paddingVertical: 8, borderTopWidth: 1, borderTopColor: PALETTE.border, marginBottom: 64,
  },
  chatInput: { flex: 1, backgroundColor: "#F1F5F9", borderRadius: 999, paddingHorizontal: 14, paddingVertical: 10, color: PALETTE.ink },
  chatSendBtn: { width: 42, height: 42, borderRadius: 21, backgroundColor: PALETTE.purple, alignItems: "center", justifyContent: "center", marginLeft: 8 },
  // Diagnostic & Mock
  diagHero: { backgroundColor: PALETTE.purple, borderRadius: 22, padding: 20, alignItems: "center", marginBottom: 14 },
  diagHeroTitle: { color: "#FFF", fontSize: 20, fontWeight: "900", marginTop: 8 },
  diagHeroSub: { color: "#EDE9FE", textAlign: "center", marginVertical: 8, fontSize: 13 },
  qTitle: { fontWeight: "800", color: PALETTE.ink, fontSize: 15, marginBottom: 10 },
  optBtn: { borderWidth: 1, borderColor: PALETTE.border, borderRadius: 12, padding: 12, marginBottom: 8, backgroundColor: "#F8FAFC" },
  optBtnSel: { backgroundColor: PALETTE.purple, borderColor: PALETTE.purple },
  optText: { color: PALETTE.ink, fontWeight: "600" },
  // Profile
  profileArc: { backgroundColor: PALETTE.royalDeep, height: 110, borderBottomLeftRadius: 60, borderBottomRightRadius: 60, alignItems: "flex-end", padding: 16 },
  profileGear: { padding: 6 },
  profileAvatarWrap: { alignItems: "center", marginTop: -42, marginBottom: 16 },
  profileAvatarCircle: {
    width: 82, height: 82, borderRadius: 41, backgroundColor: PALETTE.purple,
    borderWidth: 4, borderColor: "#FFF", alignItems: "center", justifyContent: "center",
  },
  profileAvatarText: { color: "#FFF", fontSize: 30, fontWeight: "900" },
  profileName: { fontSize: 20, fontWeight: "900", color: PALETTE.ink, marginTop: 8 },
  profileSub: { color: PALETTE.muted, fontSize: 12, marginTop: 2 },
  goldBadge: { backgroundColor: PALETTE.gold, paddingHorizontal: 16, paddingVertical: 6, borderRadius: 999, marginTop: 8 },
  goldBadgeText: { color: PALETTE.royalDeep, fontWeight: "900", fontSize: 12 },
  menuRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 13, borderBottomWidth: 1, borderBottomColor: "#F1F5F9" },
  menuRowText: { fontSize: 15, fontWeight: "700", color: PALETTE.ink },
  // Result
  resultRoot: { flex: 1, backgroundColor: PALETTE.royalDeep, alignItems: "center", justifyContent: "center", padding: 20 },
  resultTitle: { color: PALETTE.gold, fontSize: 32, fontWeight: "900", marginTop: 10 },
  resultSub: { color: "#DBEAFE", fontSize: 15, marginTop: 4, marginBottom: 20, textAlign: "center" },
  resultStatsCard: {
    flexDirection: "row", backgroundColor: "#FFF", borderRadius: 20, paddingVertical: 18,
    width: "90%", justifyContent: "space-around", marginBottom: 22,
  },
  resultStatCol: { alignItems: "center" },
  resultStatLabel: { color: PALETTE.muted, fontSize: 12, fontWeight: "700" },
  resultStatVal: { color: PALETTE.ink, fontSize: 22, fontWeight: "900", marginTop: 4 },
  whiteOutlineBtn: { backgroundColor: "#FFF", borderRadius: 999, paddingVertical: 14, alignItems: "center" },
  // Bottom Nav
  bottomNav: {
    position: "absolute", left: 0, right: 0, bottom: 0, height: 66, backgroundColor: "#FFF",
    borderTopWidth: 1, borderTopColor: PALETTE.border, flexDirection: "row", alignItems: "center", justifyContent: "space-around",
  },
  navItem: { alignItems: "center", justifyContent: "center", flex: 1 },
  navIcon: { fontSize: 19 },
  navLabel: { fontSize: 11, color: PALETTE.muted, fontWeight: "700", marginTop: 2 },
  navLabelActive: { color: PALETTE.royalBright },
  aiFabWrap: { alignItems: "center", justifyContent: "center", marginTop: -24 },
  aiFab: {
    width: 56, height: 56, borderRadius: 28, backgroundColor: PALETTE.purple,
    alignItems: "center", justifyContent: "center", borderWidth: 4, borderColor: "#FFF", elevation: 5,
  },
  aiFabText: { color: "#FFF", fontWeight: "900", fontSize: 16 },
  // Modals
  modalBackdrop: { flex: 1, backgroundColor: "rgba(15,23,42,0.55)", justifyContent: "flex-end" },
  modalSheet: { backgroundColor: "#FFF", borderTopLeftRadius: 26, borderTopRightRadius: 26, padding: 18, maxHeight: "86%" },
  chipBtn: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: "#F1F5F9", marginRight: 8 },
  chipBtnActive: { backgroundColor: PALETTE.royalBright },
  chipText: { fontWeight: "700", color: PALETTE.ink, fontSize: 12 },
  subjectRow: {
    flexDirection: "row", alignItems: "center", padding: 11, borderRadius: 12,
    borderWidth: 1, borderColor: PALETTE.border, marginBottom: 6, backgroundColor: "#F8FAFC",
  },
  subjectRowOn: { borderColor: PALETTE.success, backgroundColor: "#F0FDF4" },
});
