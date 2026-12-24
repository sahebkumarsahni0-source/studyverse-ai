import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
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

type Screen =
  | "splash"
  | "onboarding"
  | "auth"
  | "setup"
  | "home"
  | "learn"
  | "ai_teacher"
  | "mock_test"
  | "result"
  | "performance"
  | "planner"
  | "notes"
  | "refer"
  | "profile";

interface MCQ { question_id: string; prompt_text: string; options: any; }
interface MockTemplate { id: string; title: string; test_mode: string; duration_minutes: number; }
const optionEntries = (raw: any): Array<{key:string;text:string}> => {
  if (Array.isArray(raw)) return raw.map((v:any,i:number)=>typeof v === "string" ? {key:String.fromCharCode(65+i),text:v} : {key:String(v.key || v.value || String.fromCharCode(65+i)),text:String(v.text || v.label || v.value || "")});
  if (raw && typeof raw === "object") return Object.entries(raw).map(([key,value])=>({key,text:String((value as any)?.text || value)}));
  return [];
};

const ONBOARD_SLIDES = [
  { title: "Learn with AI Teacher", sub: "Get personalized guidance and step-by-step explanation.", btn: "Next →", tag: "AI TUTOR" },
  { title: "Prepare for Every Exam", sub: "From Class 1 to UPSC, All Exams in One Place.", btn: "Next →", tag: "ALL EXAMS" },
  { title: "Track Your Progress and Achieve More", sub: "Monitor your performance and reach your goals.", btn: "Get Started", tag: "ANALYTICS" },
];

const C = {
  navy: "#070B19",
  navy2: "#131C3E",
  purple: "#6D28D9",
  purpleLight: "#7C3AED",
  teal: "#0D9488",
  bg: "#F4F6FB",
  card: "#FFFFFF",
  text: "#0F172A",
  muted: "#64748B",
  border: "#E2E8F0",
  danger: "#DC2626",
  success: "#059669",
};

export default function App() {
  const [screen, setScreen] = useState<Screen>("splash");
  const [slideIdx, setSlideIdx] = useState(0);

  // Auth State
  const [authTab, setAuthTab] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [authMsg, setAuthMsg] = useState<string | null>(null);
  const [authBusy, setAuthBusy] = useState(false);
  const [userName, setUserName] = useState("Student");

  // Setup State
  const [studentType, setStudentType] = useState("School Student");
  const [studentClass, setStudentClass] = useState("Class 10");
  const [setupMessage, setSetupMessage] = useState("");
  const [board, setBoard] = useState("Bihar Board");
  const [exam, setExam] = useState("BPSC");

  // AI Teacher State
  const [aiInput, setAiInput] = useState("");
  const [aiConvId, setAiConvId] = useState<string | undefined>(undefined);
  const [aiBusy, setAiBusy] = useState(false);
  const [messages, setMessages] = useState<Array<{ role: "user" | "ai"; text: string }>>([
    { role: "ai", text: "Hello! What would you like to learn today? Hindi, English ya Hinglish mein poochho." },
  ]);
  const [guidedSessionId, setGuidedSessionId] = useState("");
  const [guidedQuestion, setGuidedQuestion] = useState<any>(null);
  const [guidedFeedback, setGuidedFeedback] = useState("");
  const [guidedSelected, setGuidedSelected] = useState("");

  // Part B diagnostic baseline — questions and scoring come from Django.
  const [diagnosticId, setDiagnosticId] = useState("");
  const [diagnosticQuestion, setDiagnosticQuestion] = useState<any>(null);
  const [diagnosticSelected, setDiagnosticSelected] = useState("");
  const [diagnosticResult, setDiagnosticResult] = useState<any>(null);
  const [diagnosticMsg, setDiagnosticMsg] = useState("");
  const [diagnosticBusy, setDiagnosticBusy] = useState(false);
  const [diagnosticQuestionStartedAt, setDiagnosticQuestionStartedAt] = useState(Date.now());
  const [liveDashboard, setLiveDashboard] = useState<any>(null);
  const [liveRecommendations, setLiveRecommendations] = useState<any[]>([]);
  const [performanceMsg, setPerformanceMsg] = useState("");
  const [performanceReports, setPerformanceReports] = useState<any[]>([]);
  const [referralInfo, setReferralInfo] = useState<any>(null);
  const [referralMsg, setReferralMsg] = useState("");

  // Mock Test State
  const [qIdx, setQIdx] = useState(0);
  const [mockTemplates, setMockTemplates] = useState<MockTemplate[]>([]);
  const [mockQuestions, setMockQuestions] = useState<MCQ[]>([]);
  const [mockAttemptId, setMockAttemptId] = useState("");
  const [mockResult, setMockResult] = useState<any>(null);
  const [selectedTemplate, setSelectedTemplate] = useState("");
  const [mockMessage, setMockMessage] = useState("");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [marked, setMarked] = useState<Record<number, boolean>>({});
  const [timerSec, setTimerSec] = useState(59 * 60 + 32);
  const [paused, setPaused] = useState(false);

  // Planner State
  const [plannerTab, setPlannerTab] = useState<"today" | "week">("today");
  const [tasks, setTasks] = useState<Array<{ id: string; title: string; done: boolean }>>([]);
  const [plannerMessage, setPlannerMessage] = useState("");
  const [newTask, setNewTask] = useState("");

  // Notes State
  const [noteFilter, setNoteFilter] = useState("All");
  const [notes, setNotes] = useState<Array<{ id: string; title: string; body: string; cat: string }>>([]);
  const [noteTitle, setNoteTitle] = useState("");
  const [noteBody, setNoteBody] = useState("");

  // Performance Tab
  const [perfTab, setPerfTab] = useState<"weekly" | "monthly" | "all">("weekly");

  useEffect(() => {
    if (screen === "splash") {
      const t = setTimeout(() => setScreen("onboarding"), 1500);
      return () => clearTimeout(t);
    }
  }, [screen]);

  useEffect(() => {
    if (screen !== "mock_test" || paused || !mockAttemptId || mockResult) return;
    const t = setInterval(() => setTimerSec((s) => (s > 0 ? s - 1 : 0)), 1000);
    return () => clearInterval(t);
  }, [screen, paused, mockAttemptId, mockResult]);

  useEffect(() => {
    if (screen === "notes") {
      mobileApi.notes().then(r => {
        if (r.success) setNotes(((r.data as any).notes || []).map((n:any)=>({id:String(n.id),title:n.title,body:n.body||"",cat:n.topic_id ? "Linked Topic" : "General"})));
      }).catch(() => {});
    }
  }, [screen]);

  useEffect(() => {
    if (screen === "planner") {
      const load = plannerTab === "today" ? mobileApi.todayPlan() : mobileApi.weeklyPlan();
      load.then(r => {
        if (r.success) {
          const data:any = r.data as any;
          const plans = plannerTab === "today" ? (data.plan ? [data.plan] : []) : (data.plans || []);
          const merged = plans.flatMap((p:any) => (p.tasks || []).map((t:any) => ({ id:String(t.id), title:`${t.scheduled_date || p.plan_date || ""} · ${t.subject_name || "Study"} · ${t.title} (${t.estimated_minutes || 0} min)`, done:t.status === "completed" || t.is_completed })));
          setTasks(merged);
          setPlannerMessage(plannerTab === "today" ? (plans.length ? "Today's adaptive plan loaded from server." : "No plan available yet.") : `${plans.length} saved daily plans loaded for this week.`);
        } else setPlannerMessage(r.error?.message || "Planner unavailable.");
      }).catch(() => setPlannerMessage("Planner backend unavailable."));
    }
  }, [screen, plannerTab]);

  useEffect(() => {
    if (diagnosticQuestion) setDiagnosticQuestionStartedAt(Date.now());
  }, [diagnosticQuestion]);

  useEffect(() => {
    if (screen === "refer") {
      mobileApi.referralDashboard().then(r => { if (r.success) setReferralInfo(r.data); else setReferralMsg(r.error?.message || "Referral wallet unavailable."); }).catch(() => setReferralMsg("Referral service unavailable."));
    }
  }, [screen]);

  useEffect(() => {
    if (screen === "mock_test" && !mockAttemptId && mockTemplates.length === 0) {
      mobileApi.mockTestTemplates().then(r => {
        if (r.success) { const list = (r.data as any).mock_tests || []; setMockTemplates(list); if (list[0]) setSelectedTemplate(list[0].id); }
        else setMockMessage(r.error?.message || "No published tests available.");
      }).catch(() => setMockMessage("Mock Test backend unavailable."));
    }
  }, [screen, mockAttemptId, mockTemplates.length]);

  const submitAuth = async () => {
    setAuthMsg(null);
    if (!email.trim() || !password.trim()) {
      setAuthMsg("Email aur password dono zaroori hain.");
      return;
    }
    setAuthBusy(true);
    try {
      const res = authTab === "register"
        ? await mobileApi.register(fullName || email.split("@")[0], email.trim(), password)
        : await mobileApi.login(email.trim(), password);
      if (res.success && res.data) {
        setUserName(res.data.full_name || res.data.email.split("@")[0]);
        setScreen(authTab === "register" ? "setup" : "home");
      } else {
        setAuthMsg(res.error?.message || "Invalid credentials.");
      }
    } catch {
      setAuthMsg("Backend se connection nahi ho paaya. Django server, API URL aur network connection check karein.");
    } finally {
      setAuthBusy(false);
    }
  };

  const generatePerformanceReport = async (period: "weekly" | "monthly") => {
    setPerformanceMsg(`Generating ${period} report…`);
    try {
      const r = period === "weekly" ? await mobileApi.weeklyReport() : await mobileApi.monthlyReport();
      if (r.success) { const d:any = r.data; setPerformanceReports((prev) => [d, ...prev.filter((x:any) => x.id !== d.id)]); setPerformanceMsg(`${period} report saved successfully.`); }
      else setPerformanceMsg(r.error?.message || "Report generation failed.");
    } catch { setPerformanceMsg("Report service unavailable."); }
  };

  const startDiagnostic = async () => {
    setDiagnosticBusy(true); setDiagnosticMsg(""); setDiagnosticResult(null); setDiagnosticQuestion(null); setDiagnosticSelected("");
    try {
      const r = await mobileApi.startDiagnostic(exam.toLowerCase());
      if (r.success) { const d:any = r.data; setDiagnosticId(String(d.assessment_id)); setDiagnosticQuestion(d.current_question || null); setDiagnosticMsg("Published diagnostic started. Answers are checked by the server."); }
      else setDiagnosticMsg(r.error?.message || "No published diagnostic questions for this exam.");
    } catch { setDiagnosticMsg("Diagnostic backend unavailable. Check server URL and login."); }
    finally { setDiagnosticBusy(false); }
  };
  const submitDiagnostic = async () => {
    if (!diagnosticId || !diagnosticQuestion || !diagnosticSelected) return;
    setDiagnosticBusy(true); setDiagnosticMsg("");
    try {
      const r = await mobileApi.answerDiagnostic(diagnosticId, { question_key: diagnosticQuestion.question_key, answer: diagnosticSelected, time_taken_seconds: Math.max(0, Math.round((Date.now() - diagnosticQuestionStartedAt) / 1000)) });
      if (!r.success) { setDiagnosticMsg(r.error?.message || "Answer submission failed."); return; }
      const d:any = r.data; setDiagnosticSelected(""); setDiagnosticMsg(d.is_correct ? "Correct answer!" : "Answer recorded. Review the explanation after the assessment.");
      if (d.is_complete || !d.next_question) {
        const done = await mobileApi.completeDiagnostic(diagnosticId);
        if (done.success) { setDiagnosticResult(done.data); setDiagnosticQuestion(null); setDiagnosticMsg("Diagnostic completed. Your real mastery baseline is saved."); }
        else setDiagnosticMsg(done.error?.message || "Answers saved, but report generation failed.");
      } else setDiagnosticQuestion(d.next_question);
    } catch { setDiagnosticMsg("Diagnostic answer API unavailable."); }
    finally { setDiagnosticBusy(false); }
  };
  const loadPerformance = async () => {
    setPerformanceMsg("Loading live analytics…");
    try {
      const [d,r,reports] = await Promise.all([mobileApi.studentDashboard(), mobileApi.studentRecommendations(), mobileApi.myReports()]);
      if (d.success) setLiveDashboard((d.data as any).dashboard || d.data);
      else setPerformanceMsg(d.error?.message || "Dashboard unavailable.");
      if (r.success) setLiveRecommendations((r.data as any).recommendations || []);
      if (reports.success) setPerformanceReports((reports.data as any).reports || []);
      if (d.success && r.success && reports.success) setPerformanceMsg("Live student analytics and saved reports loaded from the backend.");
    } catch { setPerformanceMsg("Analytics backend unavailable."); }
  };

  const sendAI = async (customText?: string) => {
    const q = (customText ?? aiInput).trim();
    if (!q || aiBusy) return;
    setAiInput("");
    setMessages((m) => [...m, { role: "user", text: q }]);
    setAiBusy(true);
    try {
      const res = await mobileApi.askAI(q, "hi", aiConvId);
      if (res.success && res.data) {
        setAiConvId(res.data.conversation_id);
        setMessages((m) => [...m, { role: "ai", text: res.data.reply }]);
      } else {
        setMessages((m) => [...m, { role: "ai", text: res.error?.message || "API key Admin Center mein configure karein." }]);
      }
    } catch {
      setMessages((m) => [...m, { role: "ai", text: "Backend connect nahi hua. Django server 10.0.2.2:8000 par run karein." }]);
    } finally {
      setAiBusy(false);
    }
  };

  const startGuidedSession = async () => {
    setGuidedFeedback("");
    try {
      const r = await mobileApi.teachingSessionStart({ exam_slug: exam.toLowerCase(), language: "hi", level: "beginner", total_questions: 5 });
      if (r.success) { const d:any = r.data; setGuidedSessionId(d.session_id); setGuidedQuestion(d.current_question); setGuidedSelected(""); }
      else setGuidedFeedback(r.error?.message || "Is exam ke liye published questions available nahi hain.");
    } catch { setGuidedFeedback("Guided teaching backend unavailable."); }
  };
  const answerGuidedQuestion = async () => {
    if (!guidedSessionId || !guidedSelected) return;
    try {
      const r = await mobileApi.teachingSessionAnswer(guidedSessionId, guidedSelected);
      if (r.success) {
        const d:any = r.data; setGuidedFeedback(d.explanation?.text || "Answer recorded."); setGuidedQuestion(d.next_question || null); setGuidedSelected("");
      } else setGuidedFeedback(r.error?.message || "Answer submit nahi hua.");
    } catch { setGuidedFeedback("Answer API unavailable."); }
  };

  const addNote = async () => {
    if (!noteTitle.trim()) return;
    const cat = "General";
    try {
      const r = await mobileApi.createNote(noteTitle, noteBody);
      if (r.success) {
        const saved:any = r.data;
        setNotes((prev) => [{ id: String(saved.id), title: saved.title || noteTitle, body: saved.body || noteBody, cat }, ...prev]);
        setNoteTitle(""); setNoteBody("");
      }
    } catch {
      // Do not report a local-only note as saved.
    }
  };

  const handleLogout = async () => {
    try { await mobileApi.logout(); } catch {}
    setEmail("");
    setPassword("");
    setScreen("auth");
  };

  const formatTimer = (sec: number) => {
    const h = String(Math.floor(sec / 3600)).padStart(2, "0");
    const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${h}:${m}:${s}`;
  };

  const correctCount = Number(mockResult?.correct_count || 0);
  const wrongCount = Number(mockResult?.wrong_count || 0);
  const pct = Number(mockResult?.percentage || 0);

  const startRealMock = async () => {
    if (!selectedTemplate) return;
    setMockMessage("");
    try {
      const r = await mobileApi.startMockTest(selectedTemplate);
      if (r.success) {
        const d:any = r.data; setMockAttemptId(d.attempt_id); setMockQuestions(d.questions || []); setAnswers({}); setMockResult(null); setQIdx(0); setPaused(false);
        const tpl = mockTemplates.find(x => x.id === selectedTemplate); setTimerSec((tpl?.duration_minutes || 60) * 60);
      } else setMockMessage(r.error?.message || "Published mock test could not start.");
    } catch { setMockMessage("Mock test start failed. Backend check karein."); }
  };
  const submitRealMock = async () => {
    if (!mockAttemptId) return;
    try { const r = await mobileApi.submitMockTest(mockAttemptId, answers); if (r.success) { setMockResult(r.data); setScreen("result"); } else setMockMessage(r.error?.message || "Submit failed."); }
    catch { setMockMessage("Mock test submit failed."); }
  };
  useEffect(() => {
    if (screen === "mock_test" && mockAttemptId && timerSec === 0 && !mockResult) void submitRealMock();
  }, [screen, mockAttemptId, timerSec, mockResult]);

  // 1. SPLASH SCREEN
  if (screen === "splash") {
    return (
      <SafeAreaView style={[styles.fillCenter, { backgroundColor: C.navy }]}>
        <StatusBar barStyle="light-content" backgroundColor={C.navy} />
        <View style={styles.logoMark}><Text style={styles.logoMarkText}>SV</Text></View>
        <Text style={styles.splashTitle}>STUDYVERSE AI</Text>
        <Text style={styles.splashSub}>Learn Smarter. Achieve More.</Text>
        <Text style={[styles.splashSub, { color: "#5EEAD4", marginTop: 6, fontSize: 12.5 }]}>Your Personal AI Teacher for Every Exam</Text>
        <ActivityIndicator color="#5EEAD4" size="large" style={{ marginTop: 32 }} />
      </SafeAreaView>
    );
  }

  // 2–4. ONBOARDING CAROUSEL (3 SCREENS)
  if (screen === "onboarding") {
    const slide = ONBOARD_SLIDES[slideIdx];
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }}>
        <StatusBar barStyle="light-content" backgroundColor={C.navy2} />
        <View style={styles.onboardHero}>
          <View style={styles.pillBadge}><Text style={styles.pillBadgeText}>{slide.tag}</Text></View>
          <View style={[styles.logoMark, { width: 92, height: 92, borderRadius: 28 }]}>
            <Text style={[styles.logoMarkText, { fontSize: 34 }]}>SV</Text>
          </View>
        </View>
        <View style={styles.onboardBody}>
          <Text style={styles.onboardTitle}>{slide.title}</Text>
          <Text style={styles.onboardSub}>{slide.sub}</Text>
          <View style={styles.dotsRow}>
            {ONBOARD_SLIDES.map((_, i) => (
              <View key={i} style={[styles.dot, i === slideIdx ? styles.dotActive : null]} />
            ))}
          </View>
          <TouchableOpacity
            style={styles.primaryBtn}
            onPress={() => (slideIdx < 2 ? setSlideIdx(slideIdx + 1) : setScreen("auth"))}
          >
            <Text style={styles.primaryBtnText}>{slide.btn}</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={() => setScreen("auth")} style={{ marginTop: 14, alignItems: "center" }}>
            <Text style={{ color: C.muted, fontWeight: "600" }}>Skip</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  // 5. LOGIN / REGISTER
  if (screen === "auth") {
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }}>
        <StatusBar barStyle="light-content" backgroundColor={C.navy} />
        <ScrollView contentContainerStyle={{ flexGrow: 1 }}>
          <View style={styles.authHeader}>
            <View style={[styles.logoMark, { width: 58, height: 58, borderRadius: 18 }]}>
              <Text style={[styles.logoMarkText, { fontSize: 22 }]}>SV</Text>
            </View>
            <Text style={{ color: "#FFF", fontSize: 22, fontWeight: "800" }}>STUDYVERSE AI</Text>
            <Text style={{ color: "#CBD5E1", fontSize: 13, marginTop: 4 }}>Welcome Back! Sign in to continue</Text>
          </View>
          <View style={styles.authCard}>
            <View style={styles.segmentRow}>
              <TouchableOpacity style={[styles.segBtn, authTab === "login" && styles.segActive]} onPress={() => setAuthTab("login")}>
                <Text style={[styles.segText, authTab === "login" && styles.segTextActive]}>Login</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[styles.segBtn, authTab === "register" && styles.segActive]} onPress={() => setAuthTab("register")}>
                <Text style={[styles.segText, authTab === "register" && styles.segTextActive]}>Register</Text>
              </TouchableOpacity>
            </View>
            {authTab === "register" && (
              <TextInput style={styles.input} placeholder="Full Name" placeholderTextColor={C.muted} value={fullName} onChangeText={setFullName} />
            )}
            <TextInput style={styles.input} placeholder="Email Address" placeholderTextColor={C.muted} keyboardType="email-address" autoCapitalize="none" value={email} onChangeText={setEmail} />
            <View style={{ flexDirection: "row", alignItems: "center", gap: 8 }}>
              <TextInput style={[styles.input, { flex: 1, marginBottom: 0 }]} placeholder="Password" placeholderTextColor={C.muted} secureTextEntry={!showPass} value={password} onChangeText={setPassword} />
              <TouchableOpacity style={styles.eyeBtn} onPress={() => setShowPass(!showPass)}>
                <Text style={{ color: C.purple, fontWeight: "700", fontSize: 12 }}>{showPass ? "Hide" : "Show"}</Text>
              </TouchableOpacity>
            </View>
            {authMsg && <Text style={{ color: C.danger, fontSize: 12.5, marginTop: 10 }}>{authMsg}</Text>}
            <TouchableOpacity style={[styles.primaryBtn, { marginTop: 16 }]} onPress={submitAuth} disabled={authBusy}>
              <Text style={styles.primaryBtnText}>{authBusy ? "Connecting..." : authTab === "register" ? "Create Account" : "Login"}</Text>
            </TouchableOpacity>
            <TouchableOpacity onPress={() => setScreen("setup")} style={{ marginTop: 14, alignItems: "center" }}>
              <Text style={{ color: C.purple, fontWeight: "700", fontSize: 13 }}>Preview Student Setup (Offline)</Text>
            </TouchableOpacity>
          </View>
        </ScrollView>
      </SafeAreaView>
    );
  }

  // 6. STUDENT SETUP (4-STEP STEPPER)
  if (screen === "setup") {
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }}>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={styles.pageTitle}>Student Setup</Text>
          <Text style={{ color: C.muted, marginBottom: 20 }}>Help us personalize your experience</Text>
          {[
            { num: "1", label: "Student Type", options: ["School Student", "Competitive Aspirant"], value: studentType, set: setStudentType },
            { num: "2", label: "Class / Education", options: ["Class 10", "Class 12", "Graduate"], value: studentClass, set: setStudentClass },
            { num: "3", label: "Board", options: ["Bihar Board", "CBSE", "UP Board", "ICSE"], value: board, set: setBoard },
            { num: "4", label: "Exam Selection", options: ["BPSC", "UPSC", "SSC", "Railway", "Banking"], value: exam, set: setExam },
          ].map((step) => (
            <View key={step.num} style={[styles.card, { marginBottom: 14 }]}>
              <View style={{ flexDirection: "row", alignItems: "center", gap: 10, marginBottom: 10 }}>
                <View style={styles.stepCircle}><Text style={{ color: "#FFF", fontWeight: "800" }}>{step.num}</Text></View>
                <Text style={{ fontWeight: "700", color: C.text, fontSize: 15 }}>{step.label}</Text>
              </View>
              <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
                {step.options.map((opt) => (
                  <TouchableOpacity
                    key={opt}
                    onPress={() => step.set(opt)}
                    style={[styles.chip, step.value === opt && styles.chipActive]}
                  >
                    <Text style={{ color: step.value === opt ? "#FFF" : C.text, fontSize: 12.5, fontWeight: "600" }}>{opt}</Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>
          ))}
          {setupMessage ? <Text style={{color:C.muted,marginBottom:10}}>{setupMessage}</Text> : null}
          <TouchableOpacity style={[styles.primaryBtn, { marginTop: 8 }]} onPress={async () => {
            try {
              const r = await mobileApi.updateProfile({ selected_exam: exam.toLowerCase(), class_or_board: `${studentClass} · ${board}`, daily_study_minutes: 180 });
              if (r.success) { setSetupMessage("Profile saved to your account."); setScreen("home"); }
              else setSetupMessage(r.error?.message || "Profile save failed. Please login again.");
            } catch { setSetupMessage("Profile API unavailable. Check backend connection."); }
          }}>
            <Text style={styles.primaryBtnText}>Save Profile & Continue →</Text>
          </TouchableOpacity>
        </ScrollView>
      </SafeAreaView>
    );
  }

  // 7–14. AUTHENTICATED APP WITH FLOATING BOTTOM NAV
  const showBottomNav = ["home", "learn", "ai_teacher", "mock_test", "performance", "planner", "notes", "refer", "profile"].includes(screen);

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }}>
      <StatusBar barStyle="light-content" backgroundColor={C.navy} />
      {/* TOP BAR */}
      <View style={styles.topBar}>
        <Text style={styles.topBarTitle}>
          {screen === "ai_teacher" ? "AI Teacher" : screen === "learn" ? "Diagnostic Test" : screen === "mock_test" ? "Mock Test" : screen === "notes" ? "My Notes" : screen === "planner" ? "Study Planner" : screen === "performance" ? "My Performance" : screen === "refer" ? "Refer & Earn Wallet" : "STUDYVERSE AI"}
        </Text>
        {screen === "mock_test" ? (
          <TouchableOpacity style={styles.timerPill} onPress={() => setPaused(!paused)}>
            <Text style={{ color: "#5EEAD4", fontWeight: "800", fontSize: 13 }}>{formatTimer(timerSec)} {paused ? "▶" : "❚❚"}</Text>
          </TouchableOpacity>
        ) : (
          <TouchableOpacity onPress={() => setScreen("profile")} style={styles.avatarCircle}>
            <Text style={{ color: "#FFF", fontWeight: "800" }}>{userName.charAt(0).toUpperCase()}</Text>
          </TouchableOpacity>
        )}
      </View>

      <ScrollView contentContainerStyle={{ padding: 16, paddingBottom: 110 }}>
        {/* HOME DASHBOARD */}
        {screen === "home" && (
          <>
            <Text style={{ fontSize: 22, fontWeight: "800", color: C.text, marginBottom: 12 }}>Good Morning, {userName}</Text>
            <View style={styles.heroCard}>
              <Text style={styles.pillBadgeText}>WELCOME BACK</Text>
              <Text style={{ color: "#FFF", fontSize: 20, fontWeight: "800", marginTop: 4 }}>Your AI Learning Journey Starts Here.</Text>
              <Text style={{ color: "#CBD5E1", fontSize: 13, marginTop: 4 }}>Active Track: {exam} • {board}</Text>
            </View>
            <View style={[styles.card, { marginTop: 14, flexDirection: "row", justifyContent: "space-between", alignItems: "center" }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: 16, fontWeight: "800", color: C.text }}>Meet Your AI Teacher</Text>
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>Ask anything. Learn everything.</Text>
              </View>
              <TouchableOpacity style={[styles.primaryBtn, { paddingVertical: 10, paddingHorizontal: 14 }]} onPress={() => setScreen("ai_teacher")}>
                <Text style={styles.primaryBtnText}>Start Chat →</Text>
              </TouchableOpacity>
            </View>
            <Text style={[styles.sectionLabel, { marginTop: 18 }]}>Quick Tools</Text>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 10 }}>
              {[
                { label: "Mock Test", go: "mock_test" as Screen },
                { label: "My Notes", go: "notes" as Screen },
                { label: "Study Planner", go: "planner" as Screen },
                { label: "Performance", go: "performance" as Screen },
                { label: "Diagnostic Test", go: "learn" as Screen },
                { label: "Refer & Earn", go: "refer" as Screen },
              ].map((t) => (
                <TouchableOpacity key={t.label} style={[styles.card, { width: "48%" }]} onPress={() => setScreen(t.go)}>
                  <Text style={{ fontWeight: "700", color: C.text }}>{t.label}</Text>
                  <Text style={{ fontSize: 11.5, color: C.purple, marginTop: 4 }}>Open →</Text>
                </TouchableOpacity>
              ))}
            </View>
          </>
        )}

        {/* PART B DIAGNOSTIC — SERVER-SCORED */}
        {screen === "learn" && (
          <View style={styles.card}>
            <Text style={{fontSize:18,fontWeight:"800",color:C.text,marginBottom:8}}>Diagnostic Baseline</Text>
            <Text style={{color:C.muted,marginBottom:12}}>Exam: {exam} · Questions are taken only from published current-syllabus records.</Text>
            {!diagnosticId && !diagnosticResult ? <TouchableOpacity style={styles.primaryBtn} disabled={diagnosticBusy} onPress={startDiagnostic}><Text style={styles.primaryBtnText}>{diagnosticBusy ? "Starting…" : "Start Diagnostic"}</Text></TouchableOpacity> : null}
            {diagnosticMsg ? <Text style={{color:C.teal,marginVertical:10}}>{diagnosticMsg}</Text> : null}
            {diagnosticQuestion ? <View style={{background:"#F1F5F9",padding:12,borderRadius:12}}><Text style={{fontWeight:"800",color:C.text,marginBottom:12}}>{diagnosticQuestion.prompt_text_hi || diagnosticQuestion.prompt_text}</Text>{optionEntries(diagnosticQuestion.options).map(o=><TouchableOpacity key={o.key} style={[styles.optRow,diagnosticSelected===o.key&&styles.optSel]} onPress={()=>setDiagnosticSelected(o.key)}><Text style={{color:C.text}}>{o.key}. {o.text}</Text></TouchableOpacity>)}<TouchableOpacity style={[styles.primaryBtn,{marginTop:12}]} disabled={diagnosticBusy || !diagnosticSelected} onPress={submitDiagnostic}><Text style={styles.primaryBtnText}>{diagnosticBusy ? "Checking…" : "Submit Answer"}</Text></TouchableOpacity></View> : null}
            {diagnosticResult ? <View style={{marginTop:12}}><Text style={{fontWeight:"800",color:C.text}}>Your Diagnostic Result</Text><Text style={{color:C.text,marginTop:6}}>Accuracy: {String(diagnosticResult.actual_accuracy_pct)}% · Correct: {String(diagnosticResult.correct)}/{String(diagnosticResult.total_questions)}</Text><Text style={{color:C.text,marginTop:6}}>Weak areas: {(diagnosticResult.weak_topics || []).join(", ") || "No confirmed weak area yet"}</Text><Text style={{color:C.text,marginTop:6}}>Strong areas: {(diagnosticResult.strong_topics || []).join(", ") || "Not enough evidence yet"}</Text></View> : null}
          </View>
        )}

        {/* AI TEACHER CHAT */}
        {screen === "ai_teacher" && (
          <View style={styles.card}>
            <TouchableOpacity style={[styles.primaryBtn,{marginBottom:12}]} onPress={startGuidedSession}><Text style={styles.primaryBtnText}>Start One-Question Guided Lesson</Text></TouchableOpacity>
            {guidedFeedback ? <Text style={{color:C.teal,marginBottom:10}}>{guidedFeedback}</Text> : null}
            {guidedQuestion ? <View style={{background:"#F1F5F9",padding:12,borderRadius:12,marginBottom:12}}>
              <Text style={{fontWeight:"800",color:C.text,marginBottom:10}}>{guidedQuestion.prompt_text_hi || guidedQuestion.prompt_text}</Text>
              {optionEntries(guidedQuestion.options).map(o=><TouchableOpacity key={o.key} style={[styles.optRow,guidedSelected===o.key&&styles.optSel]} onPress={()=>setGuidedSelected(o.key)}><Text style={{color:C.text}}>{o.key}. {o.text}</Text></TouchableOpacity>)}
              <TouchableOpacity style={[styles.primaryBtn,{marginTop:10}]} onPress={answerGuidedQuestion}><Text style={styles.primaryBtnText}>Submit Guided Answer</Text></TouchableOpacity>
            </View> : null}
            {messages.map((m, i) => (
              <View key={i} style={[styles.bubble, m.role === "user" ? styles.bubbleUser : styles.bubbleAi]}>
                <Text style={{ color: m.role === "user" ? "#FFF" : C.text, fontSize: 14 }}>{m.text}</Text>
              </View>
            ))}
            {aiBusy && <ActivityIndicator color={C.purple} style={{ marginVertical: 8 }} />}
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 6, marginVertical: 10 }}>
              {["Explain this topic", "Give practice questions", "Solve this doubt", "Prepare for exam"].map((p) => (
                <TouchableOpacity key={p} style={styles.chip} onPress={() => sendAI(p)}>
                  <Text style={{ fontSize: 12, color: C.purple, fontWeight: "600" }}>{p}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <View style={{ flexDirection: "row", gap: 8 }}>
              <TextInput style={[styles.input, { flex: 1, marginBottom: 0 }]} placeholder="Type your message..." placeholderTextColor={C.muted} value={aiInput} onChangeText={setAiInput} />
              <TouchableOpacity style={[styles.primaryBtn, { paddingHorizontal: 16 }]} onPress={() => sendAI()}>
                <Text style={styles.primaryBtnText}>Send</Text>
              </TouchableOpacity>
            </View>
          </View>
        )}

        {/* BACKEND CBT MOCK TEST */}
        {screen === "mock_test" && (
          <View style={styles.card}>
            {!mockAttemptId ? <>
              <Text style={{fontSize:18,fontWeight:"800",color:C.text,marginBottom:10}}>Published Mock Tests</Text>
              {mockMessage ? <Text style={{color:C.danger,marginBottom:10}}>{mockMessage}</Text> : null}
              {mockTemplates.length ? <>
                <View style={styles.input}><TextInput value={selectedTemplate} onChangeText={setSelectedTemplate} placeholder="Paste/select test template ID" placeholderTextColor={C.muted}/></View>
                {mockTemplates.map(t=><TouchableOpacity key={t.id} style={styles.taskRow} onPress={()=>setSelectedTemplate(t.id)}><Text style={{color:C.text,flex:1,fontWeight:"700"}}>{t.title} · {t.test_mode} · {t.duration_minutes} min</Text><Text style={{color:selectedTemplate===t.id?C.teal:C.muted}}>●</Text></TouchableOpacity>)}
                <TouchableOpacity style={styles.primaryBtn} onPress={startRealMock}><Text style={styles.primaryBtnText}>Start Real Test</Text></TouchableOpacity>
              </> : <Text style={{color:C.muted}}>No published test template available. Admin must publish a template with approved questions; demo questions are not used.</Text>}
            </> : mockQuestions.length ? <>
              <View style={{flexDirection:"row",justifyContent:"space-between",marginBottom:12}}><Text style={{fontWeight:"700",color:C.muted}}>Question {qIdx+1} of {mockQuestions.length}</Text><Text style={{fontWeight:"800",color:C.success}}>{formatTimer(timerSec)}</Text></View>
              <Text style={{fontSize:17,fontWeight:"700",color:C.text,marginBottom:16}}>{mockQuestions[qIdx]?.prompt_text}</Text>
              {optionEntries(mockQuestions[qIdx]?.options).map(o=><TouchableOpacity key={o.key} style={[styles.optRow,answers[mockQuestions[qIdx].question_id]===o.key&&styles.optSel]} onPress={()=>setAnswers(a=>({...a,[mockQuestions[qIdx].question_id]:o.key}))}><Text style={{fontWeight:"800",color:C.purple,marginRight:10}}>{o.key}</Text><Text style={{color:C.text,flex:1}}>{o.text}</Text></TouchableOpacity>)}
              <View style={{flexDirection:"row",gap:10,marginTop:16}}><TouchableOpacity style={[styles.secondaryBtn,{flex:1}]} disabled={qIdx===0} onPress={()=>setQIdx(qIdx-1)}><Text style={{color:C.purple,fontWeight:"700"}}>Previous</Text></TouchableOpacity><TouchableOpacity style={[styles.primaryBtn,{flex:1}]} onPress={()=>qIdx<mockQuestions.length-1?setQIdx(qIdx+1):submitRealMock()}><Text style={styles.primaryBtnText}>{qIdx<mockQuestions.length-1?"Next":"Submit"}</Text></TouchableOpacity></View>
            </> : <Text style={{color:C.muted}}>No questions in this attempt.</Text>}
          </View>
        )}

        {/* RESULT SCREEN */}
        {screen === "result" && (
          <View style={[styles.card, { alignItems: "center" }]}>
            <Text style={{ fontSize: 22, fontWeight: "800", color: C.text, marginBottom: 8 }}>Test Completed!</Text>
            <Text style={{ fontSize: 40, fontWeight: "800", color: C.purple }}>{pct}%</Text>
            <Text style={{ color: C.teal, fontWeight: "700", marginBottom: 18 }}>Accuracy</Text>
            <View style={{ width: "100%", gap: 8, marginBottom: 20 }}>
              <View style={styles.statRow}><Text style={{ color: C.success, fontWeight: "700" }}>Correct</Text><Text style={{ fontWeight: "800" }}>{correctCount}</Text></View>
              <View style={styles.statRow}><Text style={{ color: C.danger, fontWeight: "700" }}>Incorrect</Text><Text style={{ fontWeight: "800" }}>{wrongCount}</Text></View>
            </View>
            <TouchableOpacity style={[styles.primaryBtn, { width: "100%" }]} onPress={() => setScreen("performance")}>
              <Text style={styles.primaryBtnText}>View Analysis</Text>
            </TouchableOpacity>
            <TouchableOpacity style={[styles.secondaryBtn, { width: "100%", marginTop: 10 }]} onPress={() => { setAnswers({}); setQIdx(0); setMockAttemptId(""); setMockQuestions([]); setMockResult(null); setScreen("mock_test"); }}>
              <Text style={{ color: C.purple, fontWeight: "700" }}>Back to Tests</Text>
            </TouchableOpacity>
          </View>
        )}

        {/* PERFORMANCE SCREEN */}
        {screen === "performance" && (
          <View style={styles.card}>
            <View style={styles.segmentRow}>{(["weekly","monthly","all"] as const).map((t)=><TouchableOpacity key={t} style={[styles.segBtn,perfTab===t&&styles.segActive]} onPress={()=>setPerfTab(t)}><Text style={[styles.segText,perfTab===t&&styles.segTextActive]}>{t.toUpperCase()}</Text></TouchableOpacity>)}</View>
            <TouchableOpacity style={styles.primaryBtn} onPress={loadPerformance}><Text style={styles.primaryBtnText}>Load Live Dashboard</Text></TouchableOpacity>
            <View style={{flexDirection:"row",gap:8,marginTop:10}}><TouchableOpacity style={[styles.secondaryBtn,{flex:1}]} onPress={()=>generatePerformanceReport("weekly")}><Text style={{color:C.purple,fontWeight:"700"}}>Weekly Report</Text></TouchableOpacity><TouchableOpacity style={[styles.secondaryBtn,{flex:1}]} onPress={()=>generatePerformanceReport("monthly")}><Text style={{color:C.purple,fontWeight:"700"}}>Monthly Report</Text></TouchableOpacity></View>
            {performanceMsg ? <Text style={{color:C.muted,marginTop:10}}>{performanceMsg}</Text> : null}
            {liveDashboard ? <View style={{marginTop:12}}>{Object.entries(liveDashboard).map(([k,v])=><View key={k} style={styles.statRow}><Text style={{color:C.muted,flex:1}}>{k.replace(/_/g," ")}</Text><Text style={{color:C.text,fontWeight:"800",maxWidth:"60%",textAlign:"right"}}>{typeof v==="object"?JSON.stringify(v):String(v ?? "—")}</Text></View>)}</View> : <Text style={{color:C.muted,marginTop:12}}>No dashboard data loaded. Complete real learning activities first.</Text>}
            {liveRecommendations.length ? <View style={{marginTop:16}}><Text style={{fontWeight:"800",color:C.text,marginBottom:8}}>Recommendations</Text>{liveRecommendations.map((r:any,i:number)=><View key={String(r.id||i)} style={styles.taskRow}><Text style={{color:C.text,flex:1}}>{String(r.reason_text || r.title || r.target_type || "Recommendation")}</Text></View>)}</View> : null}
            {performanceReports.length ? <View style={{marginTop:16}}><Text style={{fontWeight:"800",color:C.text,marginBottom:8}}>Saved Reports</Text>{performanceReports.map((r:any,i:number)=><View key={String(r.id||i)} style={styles.taskRow}><Text style={{color:C.text,flex:1,fontWeight:"700"}}>{String(r.report_type || "Report")}</Text><Text style={{color:C.muted,fontSize:11}}>{String(r.created_at || "Saved")}</Text></View>)}</View> : null}
          </View>
        )}

        {/* STUDY PLANNER */}
        {screen === "planner" && (
          <View style={styles.card}>
            <View style={styles.segmentRow}>
              <TouchableOpacity style={[styles.segBtn, plannerTab === "today" && styles.segActive]} onPress={() => setPlannerTab("today")}>
                <Text style={[styles.segText, plannerTab === "today" && styles.segTextActive]}>Today</Text>
              </TouchableOpacity>
              <TouchableOpacity style={[styles.segBtn, plannerTab === "week" && styles.segActive]} onPress={() => setPlannerTab("week")}>
                <Text style={[styles.segText, plannerTab === "week" && styles.segTextActive]}>This Week</Text>
              </TouchableOpacity>
            </View>
            {plannerMessage ? <Text style={{color:C.muted,marginBottom:8}}>{plannerMessage}</Text> : null}
            {tasks.length ? tasks.map((t) => (
              <TouchableOpacity key={t.id} style={styles.taskRow} onPress={async () => {
                const r = await mobileApi.completeTask(t.id);
                if (r.success) setTasks(prev => prev.map(x => x.id === t.id ? {...x,done:true} : x));
                else setPlannerMessage(r.error?.message || "Task update failed.");
              }}>
                <Text style={{ fontSize: 16, marginRight: 10, color: t.done ? C.teal : C.muted }}>{t.done ? "☑" : "☐"}</Text>
                <Text style={{ color: C.text, textDecorationLine: t.done ? "line-through" : "none", flex: 1 }}>{t.title}</Text>
              </TouchableOpacity>
            )) : <Text style={{color:C.muted}}>No plan loaded. Generate your adaptive plan below.</Text>}
            <TouchableOpacity style={[styles.primaryBtn,{marginTop:12}]} onPress={async()=>{
              const r = await mobileApi.generatePlan(180);
              if(r.success){const p:any=(r.data as any).plan;setTasks((p?.tasks||[]).map((t:any)=>({id:String(t.id),title:`${t.subject_name||"Study"} · ${t.title} (${t.estimated_minutes||0} min)`,done:t.status==="completed"||t.is_completed})));setPlannerMessage("Adaptive plan generated and saved.");}
              else setPlannerMessage(r.error?.message||"Could not generate plan.");
            }}><Text style={styles.primaryBtnText}>Generate Adaptive Plan</Text></TouchableOpacity>
          </View>
        )}

        {/* MY NOTES */}
        {screen === "notes" && (
          <View>
            <View style={{ flexDirection: "row", gap: 8, marginBottom: 12, flexWrap: "wrap" }}>
              {["All", "General", "Linked Topic"].map((f) => (
                <TouchableOpacity key={f} style={[styles.chip, noteFilter === f && styles.chipActive]} onPress={() => setNoteFilter(f)}>
                  <Text style={{ color: noteFilter === f ? "#FFF" : C.text, fontWeight: "700", fontSize: 12 }}>{f}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <View style={[styles.card, { marginBottom: 14 }]}>
              <TextInput style={styles.input} placeholder="Note Title" placeholderTextColor={C.muted} value={noteTitle} onChangeText={setNoteTitle} />
              <TextInput style={[styles.input, { height: 70 }]} placeholder="Key formulas / points..." placeholderTextColor={C.muted} multiline value={noteBody} onChangeText={setNoteBody} />
              <TouchableOpacity style={styles.primaryBtn} onPress={addNote}><Text style={styles.primaryBtnText}>+ Create New Note</Text></TouchableOpacity>
            </View>
            {notes.filter((n) => noteFilter === "All" || n.cat === noteFilter).map((n) => (
              <View key={n.id} style={[styles.card, { marginBottom: 10 }]}>
                <Text style={{ fontWeight: "800", color: C.text, fontSize: 15 }}>{n.title}</Text>
                <Text style={{ color: C.muted, marginTop: 4, fontSize: 13 }}>{n.body}</Text>
              </View>
            ))}
          </View>
        )}

        {/* REFER & EARN WALLET */}
        {screen === "refer" && (
          <View style={styles.heroCard}>
            <Text style={styles.pillBadgeText}>REFER &amp; EARN WALLET</Text>
            {referralInfo ? <><Text style={{ color: "#FFF", fontSize: 16, fontWeight: "700", marginVertical: 8 }}>Your referral code</Text><Text selectable style={{ color: "#FFF", fontSize: 28, fontWeight: "800", marginBottom: 14 }}>{String(referralInfo.referral_code || "—")}</Text><Text style={{color:"#CBD5E1",fontSize:13}}>Wallet balance: ₹{String(referralInfo.wallet?.balance_inr || "0.00")}</Text><Text style={{color:"#CBD5E1",fontSize:13,marginTop:4}}>Earned today: ₹{String(referralInfo.wallet?.today_earned_inr || "0.00")}</Text></> : <Text style={{color:"#CBD5E1",fontSize:13}}>{referralMsg || "Loading your real referral wallet…"}</Text>}
          </View>
        )}

        {/* PROFILE / ACCOUNT MENU */}
        {screen === "profile" && (
          <View style={styles.card}>
            <View style={{ flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 18 }}>
              <View style={[styles.avatarCircle, { width: 52, height: 52 }]}>
                <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 20 }}>{userName.charAt(0).toUpperCase()}</Text>
              </View>
              <View>
                <Text style={{ fontSize: 18, fontWeight: "800", color: C.text }}>{userName}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }}>{exam} • {board}</Text>
              </View>
            </View>
            {[
              { label: "My Performance", go: "performance" as Screen },
              { label: "Study Planner", go: "planner" as Screen },
              { label: "My Notes", go: "notes" as Screen },
              { label: "Refer & Earn Wallet", go: "refer" as Screen },
              { label: "Change Exam Setup", go: "setup" as Screen },
            ].map((item) => (
              <TouchableOpacity key={item.label} style={styles.menuRow} onPress={() => setScreen(item.go)}>
                <Text style={{ color: C.text, fontWeight: "600", fontSize: 15 }}>{item.label}</Text>
                <Text style={{ color: C.muted }}>›</Text>
              </TouchableOpacity>
            ))}
            <TouchableOpacity style={[styles.logoutBtn, { marginTop: 18 }]} onPress={handleLogout}>
              <Text style={{ color: C.danger, fontWeight: "800", fontSize: 15 }}>Logout</Text>
            </TouchableOpacity>
          </View>
        )}
      </ScrollView>

      {/* FLOATING 5-TAB BOTTOM NAV (Home | Learn | AI | Practice | Profile) */}
      {showBottomNav && (
        <View style={styles.bottomNav}>
          <TouchableOpacity style={styles.navItem} onPress={() => setScreen("home")}><Text style={[styles.navText, screen === "home" && styles.navActive]}>Home</Text></TouchableOpacity>
          <TouchableOpacity style={styles.navItem} onPress={() => setScreen("learn")}><Text style={[styles.navText, screen === "learn" && styles.navActive]}>Learn</Text></TouchableOpacity>
          <TouchableOpacity style={styles.aiFab} onPress={() => setScreen("ai_teacher")}><Text style={{ color: "#FFF", fontWeight: "900", fontSize: 14 }}>AI</Text></TouchableOpacity>
          <TouchableOpacity style={styles.navItem} onPress={() => setScreen("mock_test")}><Text style={[styles.navText, screen === "mock_test" && styles.navActive]}>Practice</Text></TouchableOpacity>
          <TouchableOpacity style={styles.navItem} onPress={() => setScreen("profile")}><Text style={[styles.navText, screen === "profile" && styles.navActive]}>Profile</Text></TouchableOpacity>
        </View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  fillCenter: { flex: 1, justifyContent: "center", alignItems: "center", padding: 24 },
  logoMark: { width: 76, height: 76, borderRadius: 24, backgroundColor: C.purple, justifyContent: "center", alignItems: "center", marginBottom: 14 },
  logoMarkText: { color: "#FFF", fontSize: 28, fontWeight: "900" },
  splashTitle: { color: "#FFF", fontSize: 28, fontWeight: "900", letterSpacing: 1 },
  splashSub: { color: "#CBD5E1", fontSize: 14, marginTop: 6 },
  onboardHero: { height: "44%", backgroundColor: C.navy2, justifyContent: "center", alignItems: "center", borderBottomLeftRadius: 34, borderBottomRightRadius: 34 },
  onboardBody: { flex: 1, padding: 26, justifyContent: "center" },
  onboardTitle: { fontSize: 26, fontWeight: "900", color: C.text, textAlign: "center", marginBottom: 10 },
  onboardSub: { fontSize: 14.5, color: C.muted, textAlign: "center", marginBottom: 22 },
  dotsRow: { flexDirection: "row", justifyContent: "center", gap: 8, marginBottom: 24 },
  dot: { width: 8, height: 8, borderRadius: 4, backgroundColor: "#CBD5E1" },
  dotActive: { width: 24, backgroundColor: C.purple },
  pillBadge: { backgroundColor: "rgba(94,234,212,0.18)", paddingHorizontal: 12, paddingVertical: 5, borderRadius: 999, marginBottom: 16 },
  pillBadgeText: { color: "#5EEAD4", fontSize: 11, fontWeight: "800", letterSpacing: 0.8 },
  authHeader: { backgroundColor: C.navy, paddingTop: 40, paddingBottom: 30, alignItems: "center", borderBottomLeftRadius: 28, borderBottomRightRadius: 28 },
  authCard: { backgroundColor: C.card, margin: 18, borderRadius: 22, padding: 20, borderWidth: 1, borderColor: C.border },
  segmentRow: { flexDirection: "row", backgroundColor: C.bg, borderRadius: 12, padding: 4, marginBottom: 16 },
  segBtn: { flex: 1, paddingVertical: 10, borderRadius: 9, alignItems: "center" },
  segActive: { backgroundColor: C.purple },
  segText: { fontWeight: "700", color: C.muted, fontSize: 13 },
  segTextActive: { color: "#FFF" },
  input: { borderWidth: 1, borderColor: C.border, borderRadius: 12, paddingHorizontal: 14, paddingVertical: 11, marginBottom: 12, color: C.text, backgroundColor: C.card },
  eyeBtn: { paddingHorizontal: 12, paddingVertical: 11, borderRadius: 12, borderWidth: 1, borderColor: C.border },
  primaryBtn: { backgroundColor: C.purple, borderRadius: 13, paddingVertical: 13, alignItems: "center", justifyContent: "center" },
  primaryBtnText: { color: "#FFF", fontWeight: "800", fontSize: 14.5 },
  secondaryBtn: { borderWidth: 1.5, borderColor: C.purple, borderRadius: 13, paddingVertical: 12, alignItems: "center" },
  pageTitle: { fontSize: 24, fontWeight: "900", color: C.text, marginBottom: 4 },
  stepCircle: { width: 28, height: 28, borderRadius: 14, backgroundColor: C.purple, alignItems: "center", justifyContent: "center" },
  chip: { paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, borderWidth: 1, borderColor: C.border, backgroundColor: C.bg },
  chipActive: { backgroundColor: C.purple, borderColor: C.purple },
  topBar: { backgroundColor: C.navy, paddingHorizontal: 18, paddingVertical: 14, flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  topBarTitle: { color: "#FFF", fontSize: 17, fontWeight: "800" },
  timerPill: { backgroundColor: "rgba(255,255,255,0.12)", paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999 },
  avatarCircle: { width: 34, height: 34, borderRadius: 17, backgroundColor: C.purpleLight, alignItems: "center", justifyContent: "center" },
  heroCard: { backgroundColor: C.navy2, borderRadius: 20, padding: 20 },
  card: { backgroundColor: C.card, borderRadius: 18, padding: 16, borderWidth: 1, borderColor: C.border },
  sectionLabel: { fontSize: 15, fontWeight: "800", color: C.text, marginBottom: 10 },
  bubble: { padding: 12, borderRadius: 14, marginBottom: 8, maxWidth: "86%" },
  bubbleUser: { alignSelf: "flex-end", backgroundColor: C.purple },
  bubbleAi: { alignSelf: "flex-start", backgroundColor: C.bg },
  optRow: { flexDirection: "row", alignItems: "center", padding: 14, borderRadius: 12, borderWidth: 1, borderColor: C.border, marginBottom: 10 },
  optSel: { backgroundColor: C.purple, borderColor: C.purple },
  statRow: { flexDirection: "row", justifyContent: "space-between", padding: 12, borderRadius: 12, backgroundColor: C.bg },
  taskRow: { flexDirection: "row", alignItems: "center", paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: C.border },
  menuRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: C.border },
  logoutBtn: { backgroundColor: "#FEE2E2", paddingVertical: 13, borderRadius: 12, alignItems: "center" },
  bottomNav: { position: "absolute", bottom: 0, left: 0, right: 0, backgroundColor: C.card, borderTopWidth: 1, borderTopColor: C.border, flexDirection: "row", alignItems: "center", justifyContent: "space-around", paddingVertical: 10, paddingHorizontal: 6 },
  navItem: { flex: 1, alignItems: "center", paddingVertical: 4 },
  navText: { fontSize: 12, color: C.muted, fontWeight: "600" },
  navActive: { color: C.purple, fontWeight: "800" },
  aiFab: { width: 52, height: 52, borderRadius: 26, backgroundColor: C.purple, alignItems: "center", justifyContent: "center", marginTop: -24, borderWidth: 3, borderColor: C.card },
});
