import React, { useEffect, useMemo, useRef, useState } from "react";
import {
  ActivityIndicator,
  BackHandler,
  Dimensions,
  ToastAndroid,
  Image,
  Linking,
  Modal,
  PermissionsAndroid,
  Platform,
  SafeAreaView,
  Share,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { API_ORIGIN, getLocalPref, initAuthToken, mobileApi, pickDoubtPhoto, saveAuthToken, setLocalPref, showPhoneNotification, speakText, startVoiceInput, stopSpeaking } from "./src/api/client";
import { ALL_INDIA_LANGUAGES, tr } from "./src/i18n/translations";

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

// Crisp Transparent Vector UI Icons (Zero Emojis, Zero Letter Boxes)
const CAT_ICONS: Record<string, any> = {
  school: require("./src/assets/icons/cat_school.png"),
  "college-entrance": require("./src/assets/icons/cat_college.png"),
  "upsc-ssc": require("./src/assets/icons/cat_upsc.png"),
  railway: require("./src/assets/icons/cat_railway.png"),
  banking: require("./src/assets/icons/cat_banking.png"),
  defence: require("./src/assets/icons/cat_defence.png"),
  teaching: require("./src/assets/icons/cat_teaching.png"),
  "state-exams": require("./src/assets/icons/cat_state.png"),
  medical: require("./src/assets/icons/cat_medical.png"),
  professional: require("./src/assets/icons/cat_professional.png"),
};

const ICON_TOOL_AI = require("./src/assets/icons/tool_ai.png");
const ICON_TOOL_MOCK = require("./src/assets/icons/tool_mock.png");
const ICON_TOOL_PLANNER = require("./src/assets/icons/tool_planner.png");
const ICON_TOOL_DIAGNOSTIC = require("./src/assets/icons/tool_diagnostic.png");
const ICON_TOOL_NOTES = require("./src/assets/icons/tool_notes.png");
const ICON_TOOL_PERFORMANCE = require("./src/assets/icons/tool_performance.png");
const ICON_TOOL_PDFS = require("./src/assets/icons/tool_pdfs.png");
const ICON_TOOL_LEADERBOARD = require("./src/assets/icons/tool_leaderboard.png");
const ICON_TOOL_COACH = require("./src/assets/icons/tool_coach.png");
const ICON_TOOL_REFER = require("./src/assets/icons/tool_refer.png");
// 16 Unique Dedicated Exam Seals + 5 Profile/Settings UI Icons
const SEAL_LOGOS: Record<string, any> = {
  bseb: require("./src/assets/logos/bseb.png"),
  cbse: require("./src/assets/logos/cbse.png"),
  icse: require("./src/assets/logos/icse.png"),
  bihar_police: require("./src/assets/logos/bihar_police.png"),
  up_police: require("./src/assets/logos/up_police.png"),
  delhi_police: require("./src/assets/logos/delhi_police.png"),
  bpsc: require("./src/assets/logos/bpsc.png"),
  upsc: require("./src/assets/logos/upsc.png"),
  ssc: require("./src/assets/logos/ssc.png"),
  rrb: require("./src/assets/logos/rrb.png"),
  sbi: require("./src/assets/logos/sbi.png"),
  ibps: require("./src/assets/logos/ibps.png"),
  rbi: require("./src/assets/logos/rbi.png"),
  neet: require("./src/assets/logos/neet.png"),
  jee: require("./src/assets/logos/jee.png"),
  defence: require("./src/assets/logos/defence.png"),
};
const ICON_UI_CROWN = require("./src/assets/icons/ui_crown.png");
const ICON_UI_SETTINGS = require("./src/assets/icons/ui_settings.png");
const ICON_UI_LOGOUT = require("./src/assets/icons/ui_logout.png");
const ICON_UI_GLOBE = require("./src/assets/icons/ui_globe.png");
const ICON_UI_MAP_PIN = require("./src/assets/icons/ui_map_pin.png");
const ICON_TOOL_LIVE = require("./src/assets/icons/tool_live.png");
const BANNER_LEADERBOARD_REWARDS = require("./src/assets/banner_leaderboard_rewards.png");
const HOME_BANNER_W = Math.max(280, Dimensions.get("window").width - 36);
const AVATARS_3D = [
  require("./src/assets/avatars/avatar_1.png"),
  require("./src/assets/avatars/avatar_2.png"),
  require("./src/assets/avatars/avatar_3.png"),
  require("./src/assets/avatars/avatar_4.png"),
];



const NAV_ICONS = {
  home: { on: require("./src/assets/icons/nav_home_on.png"), off: require("./src/assets/icons/nav_home_off.png") },
  pdfs: { on: require("./src/assets/icons/nav_learn_on.png"), off: require("./src/assets/icons/nav_learn_off.png") },
  practice: { on: require("./src/assets/icons/nav_practice_on.png"), off: require("./src/assets/icons/nav_practice_off.png") },
  profile: { on: require("./src/assets/icons/nav_profile_on.png"), off: require("./src/assets/icons/nav_profile_off.png") },
};

function getExamLogoSource(ex: { slug?: string; name?: string; category?: string; logo_url?: string }): any {
  if (ex.logo_url && ex.logo_url.startsWith("http")) {
    return { uri: ex.logo_url };
  }
  const s = `${ex.slug || ""} ${ex.name || ""}`.toLowerCase();
  if (s.includes("bseb") || s.includes("bihar board")) return SEAL_LOGOS.bseb;
  if (s.includes("cbse")) return SEAL_LOGOS.cbse;
  if (s.includes("icse") || s.includes("isc") || s.includes("cisce")) return SEAL_LOGOS.icse;
  if (s.includes("bihar police") || s.includes("csbc") || s.includes("bpssc")) return SEAL_LOGOS.bihar_police;
  if (s.includes("up police") || s.includes("uppbpb")) return SEAL_LOGOS.up_police;
  if (s.includes("delhi police")) return SEAL_LOGOS.delhi_police;
  if (s.includes("bpsc")) return SEAL_LOGOS.bpsc;
  if (s.includes("upsc") || s.includes("ias") || s.includes("ese") || s.includes("ies")) return SEAL_LOGOS.upsc;
  if (s.includes("ssc")) return SEAL_LOGOS.ssc;
  if (s.includes("rrb") || s.includes("rpf") || s.includes("railway")) return SEAL_LOGOS.rrb;
  if (s.includes("sbi")) return SEAL_LOGOS.sbi;
  if (s.includes("rbi")) return SEAL_LOGOS.rbi;
  if (s.includes("ibps") || s.includes("nabard") || s.includes("sebi")) return SEAL_LOGOS.ibps;
  if (s.includes("neet") || s.includes("aiims") || s.includes("ini-cet")) return SEAL_LOGOS.neet;
  if (s.includes("jee")) return SEAL_LOGOS.jee;
  if (s.includes("nda") || s.includes("cds") || s.includes("capf") || s.includes("agniveer") || s.includes("afcat")) return SEAL_LOGOS.defence;
  return null;
}

function ExamCrestBadge({ ex, size = 48 }: { ex: { slug?: string; name?: string; category?: string; logo_url?: string; emblem_code?: string; badge?: string; color?: string }; size?: number }) {
  const src = getExamLogoSource(ex);
  if (src) {
    return <Image source={src} style={{ width: size, height: size, borderRadius: size / 2 }} resizeMode="contain" />;
  }
  const rawCode = (ex.emblem_code || ex.badge || (ex.name || "EX").split(" ")[0]).toUpperCase().slice(0, 5);
  const bg = ex.color || "#1E3A8A";
  return (
    <View
      style={{
        width: size,
        height: size,
        borderRadius: size / 2,
        backgroundColor: bg,
        borderWidth: 2.5,
        borderColor: "#FACC15",
        alignItems: "center",
        justifyContent: "center",
        padding: 2,
      }}
    >
      <View
        style={{
          width: size - 9,
          height: size - 9,
          borderRadius: (size - 9) / 2,
          borderWidth: 1,
          borderColor: "rgba(255,255,255,0.45)",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <Text style={{ color: "#FFFFFF", fontWeight: "900", fontSize: rawCode.length <= 3 ? 11 : 9, letterSpacing: 0.3 }} numberOfLines={1}>
          {rawCode}
        </Text>
      </View>
    </View>
  );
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
  | "live_class"
  | "fee_refund"
  | "monthly_live"
  | "offline_vault"
  | "support"
  | "skills"
  | "achievements"
  | "current_affairs"
  | "community"
  | "important_qs"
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
  bg: string;
  accent: string;
  img: any;
}> = [
  { id: "ai", title: "AI Teacher", sub: "Ask Anything", bg: "#E0ECFF", accent: "#1D4ED8", img: ICON_TOOL_AI },
  { id: "live_class", title: "Live Class", sub: "VIP ₹2,999 Batch", bg: "#FEE2E2", accent: "#DC2626", img: ICON_TOOL_LIVE },
  { id: "practice", title: "Mock Test", sub: "Take Test", bg: "#DCFCE7", accent: "#15803D", img: ICON_TOOL_MOCK },
  { id: "planner", title: "Study Planner", sub: "Plan Your Study", bg: "#FEF3C7", accent: "#D97706", img: ICON_TOOL_PLANNER },
  { id: "diagnostic", title: "Diagnostic Test", sub: "Check Your Level", bg: "#EDE9FE", accent: "#7C3AED", img: ICON_TOOL_DIAGNOSTIC },
  { id: "notes", title: "My Notes", sub: "Save Notes", bg: "#DCFCE7", accent: "#15803D", img: ICON_TOOL_NOTES },
  { id: "performance", title: "Performance", sub: "Track Progress", bg: "#E0ECFF", accent: "#1D4ED8", img: ICON_TOOL_PERFORMANCE },
  { id: "pdfs", title: "Class PDFs", sub: "Scoped Notes", bg: "#FCE7F3", accent: "#BE185D", img: ICON_TOOL_PDFS },
  { id: "leaderboard", title: "Leaderboard", sub: "Live Top Ranks", bg: "#FEF3C7", accent: "#D97706", img: ICON_TOOL_LEADERBOARD },
  { id: "coach", title: "Topper Coach", sub: "AI Study Coach", bg: "#FFEDD5", accent: "#EA580C", img: ICON_TOOL_COACH },
  { id: "refer", title: "Refer & Earn", sub: "Invite Friends", bg: "#E0F2FE", accent: "#0284C7", img: ICON_TOOL_REFER },
  { id: "fee_refund", title: "100% Fee-Back", sub: "Exam Nikalo, Fees Wapas", bg: "#FEF3C7", accent: "#B45309", img: ICON_UI_CROWN },
  { id: "offline_vault", title: "Offline Vault", sub: "No-Net Revision", bg: "#E0E7FF", accent: "#3730A3", img: ICON_TOOL_NOTES },
  { id: "support", title: "Direct Support", sub: "WhatsApp + Help", bg: "#DCFCE7", accent: "#15803D", img: ICON_UI_SETTINGS },
  { id: "skills", title: "English & Skills", sub: "Speak, Type, Interview", bg: "#DBEAFE", accent: "#1D4ED8", img: ICON_UI_GLOBE },
  { id: "achievements", title: "Achievements", sub: "Certificates & Badges", bg: "#FEF3C7", accent: "#B45309", img: ICON_UI_CROWN },
  { id: "current_affairs", title: "Current Affairs", sub: "GK Quiz & Govt Alerts", bg: "#FEE2E2", accent: "#DC2626", img: ICON_TOOL_PDFS },
  { id: "community", title: "Community", sub: "Doubts & Study Groups", bg: "#EDE9FE", accent: "#7C3AED", img: ICON_TOOL_REFER },
  { id: "important_qs", title: "Important Qs", sub: "PYQ + AI Practice", bg: "#DCFCE7", accent: "#15803D", img: ICON_TOOL_MOCK },
];

export default function App() {
  const [screen, setScreenRaw] = useState<Screen>("splash");
  const navStackRef = useRef<Screen[]>([]);
  const lastBackPressRef = useRef<number>(0);

  const setScreen = (next: Screen) => {
    setScreenRaw((prev) => {
      if (prev !== next && prev !== "splash" && prev !== "auth") {
        navStackRef.current = [...navStackRef.current.slice(-12), prev];
      }
      return next;
    });
  };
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

  // Night Study Dark Mode, Photo Doubt Scanner, Offline Revision Vault & 1-Tap Direct Support
  const [darkMode, setDarkMode] = useState(false);
  const [photoDoubtLoading, setPhotoDoubtLoading] = useState(false);
  const [photoDoubtCaption, setPhotoDoubtCaption] = useState("");
  const [offlineItems, setOfflineItems] = useState<Array<Record<string, any>>>([]);
  const [offlineFilter, setOfflineFilter] = useState<string>("all");
  const [offlineNoteTitle, setOfflineNoteTitle] = useState("");
  const [offlineNoteBody, setOfflineNoteBody] = useState("");
  const [offlineMsg, setOfflineMsg] = useState("");
  const [supportCfg, setSupportCfg] = useState<Record<string, any> | null>(null);
  const [supportTickets, setSupportTickets] = useState<Array<Record<string, any>>>([]);
  const [supportCat, setSupportCat] = useState("payment");
  const [supportSubject, setSupportSubject] = useState("");
  const [supportMessage, setSupportMessage] = useState("");
  const [supportBusy, setSupportBusy] = useState(false);
  const [supportNotice, setSupportNotice] = useState("");

  // All-India 12-Language Engine + 5 Complete Student Modules
  const [appLang, setAppLang] = useState("hi");
  const [langModalOpen, setLangModalOpen] = useState(false);
  const [skillsTab, setSkillsTab] = useState<"english" | "speaking" | "grammar" | "typing" | "computer" | "interview">("english");
  const [skillsData, setSkillsData] = useState<Record<string, any> | null>(null);
  const [speakInput, setSpeakInput] = useState("");
  const [speakLog, setSpeakLog] = useState<Array<{ who: string; text: string; speakable?: string }>>([]);
  const [speakBusy, setSpeakBusy] = useState(false);
  const [aiAutoSpeak, setAiAutoSpeak] = useState(true);
  const [aiListening, setAiListening] = useState(false);
  const [speakScenario, setSpeakScenario] = useState("job_interview");
  const [speakConfidence, setSpeakConfidence] = useState<{ score: number; level: string } | null>(null);
  const [speakListening, setSpeakListening] = useState(false);
  const [lessonScores, setLessonScores] = useState<Record<string, { score: number; spoken: string; feedback: string }>>({});
  const [typingInput, setTypingInput] = useState("");
  const [typingStartMs, setTypingStartMs] = useState<number | null>(null);
  const [compAnswers, setCompAnswers] = useState<Record<string, number>>({});
  const [achData, setAchData] = useState<Record<string, any> | null>(null);
  const [caTab, setCaTab] = useState<"news" | "quiz" | "updates">("updates");
  const [caData, setCaData] = useState<Record<string, any> | null>(null);
  const [gkAnswers, setGkAnswers] = useState<Record<string, number>>({});
  const [commTab, setCommTab] = useState<"doubts" | "groups" | "partners" | "tips">("doubts");
  const [commHub, setCommHub] = useState<Record<string, any> | null>(null);
  const [commThreads, setCommThreads] = useState<Array<Record<string, any>>>([]);
  const [newDoubtTitle, setNewDoubtTitle] = useState("");
  const [newDoubtBody, setNewDoubtBody] = useState("");
  const [commNotice, setCommNotice] = useState("");
  const [iqDiff, setIqDiff] = useState("");
  const [iqType, setIqType] = useState("");
  const [iqData, setIqData] = useState<Record<string, any> | null>(null);
  const [lbScope, setLbScope] = useState("india");
  const [lbScopedRows, setLbScopedRows] = useState<Array<Record<string, any>>>([]);
  const [reschedMsg, setReschedMsg] = useState("");

  useEffect(() => {
    async function handleDeepLinkUrl(url: string | null) {
      if (!url || !url.startsWith("studyverseai://auth")) return;
      const match = url.match(/[?&]token=([^&]+)/i);
      const token = match ? decodeURIComponent(match[1]) : "";
      if (!token) return;
      await saveAuthToken(token);
      const meRes = await mobileApi.me();
      if (meRes.success && meRes.data?.id) {
        setUser(meRes.data);
        const profRes = await mobileApi.profile();
        const p = profRes.success ? profRes.data : null;
        setProfile(p);
        if (p?.selected_state) setSelectedStateCode(p.selected_state);
        setScreen(p?.selected_exam ? "home" : "exam_hub");
      }
    }
    Linking.getInitialURL().then((u) => handleDeepLinkUrl(u)).catch(() => {});
    const sub = Linking.addEventListener("url", (ev) => {
      handleDeepLinkUrl(ev?.url || null);
    });
    return () => {
      try {
        sub.remove();
      } catch {
        // ignore
      }
    };
  }, []);

  useEffect(() => {
    getLocalPref("studyverse_app_lang").then((code) => {
      if (code) {
        setAppLang(code);
        setAiLang(code === "en" ? "en" : "hi");
      }
    });
  }, []);

  const selectAppLanguage = async (code: string) => {
    setAppLang(code);
    setAiLang(code === "en" ? "en" : "hi");
    setLangModalOpen(false);
    await setLocalPref("studyverse_app_lang", code);
    const meta = ALL_INDIA_LANGUAGES.find((l) => l.code === code);
    ToastAndroid.show(`Language changed: ${meta ? meta.native : code.toUpperCase()}`, ToastAndroid.SHORT);
  };

  useEffect(() => {
    getLocalPref("studyverse_dark_mode").then((v) => {
      if (v === "1") setDarkMode(true);
    });
    getLocalPref("studyverse_offline_vault").then((raw) => {
      if (raw) {
        try {
          const parsed = JSON.parse(raw);
          if (Array.isArray(parsed)) setOfflineItems(parsed);
        } catch {}
      }
    });
  }, []);

  const toggleDarkMode = async () => {
    const next = !darkMode;
    setDarkMode(next);
    await setLocalPref("studyverse_dark_mode", next ? "1" : "0");
    ToastAndroid.show(next ? "Night Study Dark Mode ON" : "Light Mode ON", ToastAndroid.SHORT);
  };

  const persistOfflineLocal = async (items: Array<Record<string, any>>) => {
    setOfflineItems(items);
    await setLocalPref("studyverse_offline_vault", JSON.stringify(items.slice(0, 80)));
  };

  const saveToOfflineVault = async (payload: {
    item_type: "note" | "doubt" | "wrong_mcq" | "pdf_bookmark";
    title: string;
    subject?: string;
    content_text: string;
  }) => {
    const localItem = {
      id: `local-${Date.now()}`,
      item_type: payload.item_type,
      title: payload.title,
      subject: payload.subject || (profile?.selected_exam || "General"),
      content_text: payload.content_text,
      is_mastered: false,
      created_at: new Date().toISOString(),
    };
    const merged = [localItem, ...offlineItems];
    await persistOfflineLocal(merged);
    ToastAndroid.show("Offline Vault me save ho gaya (Bina internet bhi padhein)!", ToastAndroid.SHORT);
    const res = await mobileApi.offlineVaultSave(payload);
    if (res.success && res.data?.item) {
      const synced = [res.data.item, ...merged.filter((x) => x.id !== localItem.id)];
      await persistOfflineLocal(synced);
    }
  };

  const handlePickAndSolvePhotoDoubt = async (source: "camera" | "gallery") => {
    if (source === "camera" && Platform.OS === "android") {
      try {
        const granted = await PermissionsAndroid.request(PermissionsAndroid.PERMISSIONS.CAMERA);
        if (granted !== PermissionsAndroid.RESULTS.GRANTED) {
          ToastAndroid.show("Camera permission zaroori hai (ya Gallery se photo chunein).", ToastAndroid.SHORT);
          return;
        }
      } catch {}
    }
    const picked = await pickDoubtPhoto(source);
    if (!picked) return;
    setPhotoDoubtLoading(true);
    const userPromptText = photoDoubtCaption.trim() || "Photo Doubt Scan";
    setAiMessages((prev) => [
      ...prev,
      { id: `u-photo-${Date.now()}`, role: "user", text: `[Photo Doubt] ${userPromptText}` },
    ]);
    const res = await mobileApi.solvePhotoDoubt({
      image_base64: picked.base64,
      question_text: photoDoubtCaption.trim(),
      language: aiLang,
      subject: profile?.selected_exam || "",
    });
    setPhotoDoubtLoading(false);
    setPhotoDoubtCaption("");
    if (res.success && res.data?.reply) {
      setAiMessages((prev) => [
        ...prev,
        {
          id: `b-photo-${Date.now()}`,
          role: "bot",
          text: String(res.data.reply),
          meta: res.data.served_from_cache ? "Instant Cache • Photo Doubt" : `Photo Doubt • ${res.data.vision_status || "Solved"}`,
        },
      ]);
    } else if (res.error?.code === "UPGRADE_REQUIRED") {
      setUpgradeBanner(res.error.message || "Daily AI quota complete. Upgrade plan for unlimited Photo Doubts.");
    } else {
      ToastAndroid.show(res.error?.message || "Photo doubt scan failed. Dobara try karein.", ToastAndroid.SHORT);
    }
  };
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
  // Auto 3D Avatar + Editable Profile Name/Phone
  const [avatarIdx, setAvatarIdx] = useState<number>(0);
  const [adminBanners, setAdminBanners] = useState<Array<{ id: string; title: string; image_url: string; target_screen?: string }>>([]);
  const [activeBannerIdx, setActiveBannerIdx] = useState<number>(0);
  const [editProfileOpen, setEditProfileOpen] = useState(false);
  const [editNameInput, setEditNameInput] = useState("");
  const [editPhoneInput, setEditPhoneInput] = useState("");
  const [editProfileSaving, setEditProfileSaving] = useState(false);
  const [editProfileMsg, setEditProfileMsg] = useState("");

  useEffect(() => {
    if (user?.email || user?.id) {
      const seed = String(user.id || user.email || "0");
      let sum = 0;
      for (let i = 0; i < seed.length; i++) sum += seed.charCodeAt(i);
      setAvatarIdx(sum % AVATARS_3D.length);
    }
  }, [user?.id, user?.email]);

  const activeAvatar3D = AVATARS_3D[avatarIdx % AVATARS_3D.length];

  async function handleSaveProfileEdit() {
    const cleanName = editNameInput.trim();
    if (!cleanName) {
      setEditProfileMsg("Naam khali nahi ho sakta.");
      return;
    }
    setEditProfileSaving(true);
    setEditProfileMsg("");
    const res = await mobileApi.updateAccountProfile({
      full_name: cleanName,
      phone: editPhoneInput.trim(),
    });
    setEditProfileSaving(false);
    if (res.success && res.data) {
      setUser(res.data);
      setEditProfileOpen(false);
      ToastAndroid.show("Profile update ho gaya!", ToastAndroid.SHORT);
    } else {
      setEditProfileMsg(res.error?.message || "Update fail hua, dobara try karein.");
    }
  }

  // Android Hardware Back Button: never abruptly close app on sub-screens
  useEffect(() => {
    const sub = BackHandler.addEventListener("hardwareBackPress", () => {
      if (stateModalOpen) {
        setStateModalOpen(false);
        return true;
      }
      if (editProfileOpen) {
        setEditProfileOpen(false);
        return true;
      }
      if (setupExam) {
        setSetupExam(null);
        return true;
      }
      if (screen !== "home" && screen !== "auth" && screen !== "splash") {
        const stack = navStackRef.current;
        if (stack.length > 0) {
          const prev = stack[stack.length - 1];
          navStackRef.current = stack.slice(0, -1);
          setScreenRaw(prev);
        } else {
          setScreenRaw("home");
        }
        return true;
      }
      if (screen === "home") {
        const now = Date.now();
        if (now - lastBackPressRef.current < 2000) {
          return false; // allow exit on double back press
        }
        lastBackPressRef.current = now;
        ToastAndroid.show("App band karne ke liye dobara Back dabayein", ToastAndroid.SHORT);
        return true;
      }
      return false;
    });
    return () => sub.remove();
  }, [screen, stateModalOpen, setupExam, editProfileOpen]);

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
  const [feeRefundData, setFeeRefundData] = useState<Record<string, any> | null>(null);
  const [refundExamName, setRefundExamName] = useState("");
  const [refundExamType, setRefundExamType] = useState<"competitive" | "board">("competitive");
  const [refundRollNo, setRefundRollNo] = useState("");
  const [refundScoreRank, setRefundScoreRank] = useState("");
  const [refundUpi, setRefundUpi] = useState("");
  const [refundProofUrl, setRefundProofUrl] = useState("");
  const [refundQuote, setRefundQuote] = useState("");
  const [refundMsg, setRefundMsg] = useState("");
  const [refundSubmitting, setRefundSubmitting] = useState(false);
  // Monthly Live Mega Prize Test state (1-day advance form gate + live CBT)
  const [mlData, setMlData] = useState<Record<string, any> | null>(null);
  const [mlLoading, setMlLoading] = useState(false);
  const [mlRegName, setMlRegName] = useState("");
  const [mlRegPhone, setMlRegPhone] = useState("");
  const [mlRegExam, setMlRegExam] = useState("");
  const [mlRegDistrict, setMlRegDistrict] = useState("");
  const [mlMsg, setMlMsg] = useState("");
  const [mlSubmitting, setMlSubmitting] = useState(false);
  const [mlActiveQuestions, setMlActiveQuestions] = useState<any[]>([]);
  const [mlCurrentIdx, setMlCurrentIdx] = useState(0);
  const [mlAnswers, setMlAnswers] = useState<Record<string, string>>({});
  const [mlSecondsLeft, setMlSecondsLeft] = useState(0);
  const [plansList, setPlansList] = useState<any[]>([]);
  const [mySub, setMySub] = useState<Record<string, any> | null>(null);
  const [paymentHistory, setPaymentHistory] = useState<any[]>([]);
  const [orderNotice, setOrderNotice] = useState("");
  const [reminders, setReminders] = useState<any[]>([]);
  const [phoneInput, setPhoneInput] = useState("");
  const [otpInput, setOtpInput] = useState("");
  const [otpSessionToken, setOtpSessionToken] = useState("");
  const [otpBusy, setOtpBusy] = useState(false);
  const [showPhoneBox, setShowPhoneBox] = useState(false);
  const [upgradeBanner, setUpgradeBanner] = useState("");
  const [busyMsg, setBusyMsg] = useState("");
  const [notifPermission, setNotifPermission] = useState<"unknown" | "granted" | "denied">("unknown");
  const sentReminderNotifRef = useRef(false);

  async function requestPhoneNotifPermission(showToast = false): Promise<boolean> {
    if (Platform.OS !== "android") return true;
    if (Number(Platform.Version) < 33) {
      setNotifPermission("granted");
      return true;
    }
    try {
      const perm = PermissionsAndroid.PERMISSIONS.POST_NOTIFICATIONS;
      if (!perm) {
        setNotifPermission("granted");
        return true;
      }
      const already = await PermissionsAndroid.check(perm);
      if (already) {
        setNotifPermission("granted");
        return true;
      }
      const granted = await PermissionsAndroid.request(perm, {
        title: "STUDYVERSE AI Notifications",
        message: "Daily study reminders, mock test alerts aur VIP Live Class updates phone ke upar notification me paane ke liye Allow karein.",
        buttonPositive: "Allow",
        buttonNegative: "Later",
      });
      const ok = granted === PermissionsAndroid.RESULTS.GRANTED;
      setNotifPermission(ok ? "granted" : "denied");
      if (showToast) {
        ToastAndroid.show(ok ? "Phone Notifications ON ho gaya!" : "Notification permission denied.", ToastAndroid.SHORT);
      }
      return ok;
    } catch {
      return false;
    }
  }

  async function handleStartPlanPurchase(planSlug: string) {
    setOrderNotice("Creating secure Razorpay order...");
    const r = await mobileApi.createRazorpayOrder(planSlug);
    if (r.success) {
      setOrderNotice(r.data?.notice || "Order created! Payment complete hote hi plan activate ho jayega.");
      const subRes = await mobileApi.mySubscription();
      if (subRes.success && subRes.data) {
        setMySub(subRes.data.subscription || null);
        setPaymentHistory(subRes.data.payment_history || []);
      }
    } else {
      setOrderNotice(r.error?.message || "Order create nahi ho paya. Dubara try karein.");
    }
  }

  async function handleSubmitFeeRefund() {
    setRefundMsg("");
    if (!refundExamName.trim() || !refundRollNo.trim() || !refundScoreRank.trim() || !refundUpi.trim()) {
      setRefundMsg("Exam Name, Roll Number, Rank/Percentage aur UPI ID sabhi bharna zaroori hai.");
      return;
    }
    setRefundSubmitting(true);
    const r = await mobileApi.submitFeeRefundClaim({
      exam_name: refundExamName.trim(),
      exam_type: refundExamType,
      roll_number: refundRollNo.trim(),
      score_or_rank: refundScoreRank.trim(),
      upi_id: refundUpi.trim(),
      proof_url: refundProofUrl.trim(),
      testimonial_quote: refundQuote.trim(),
      testimonial_consent: true,
    });
    setRefundSubmitting(false);
    if (r.success && r.data) {
      setRefundMsg(r.data.message || "Claim submit ho gaya! Admin verification ke baad UPI refund hoga.");
      setRefundRollNo("");
      setRefundScoreRank("");
      setRefundProofUrl("");
      const st = await mobileApi.feeRefundStatus();
      if (st.success && st.data) setFeeRefundData(st.data);
    } else {
      setRefundMsg(r.error?.message || "Claim submit nahi ho paya. Details check karein.");
    }
  }

  async function handleShareSelectionPledge() {
    const examLabel = activeScopeSummary || "Apna Target Exam";
    try {
      await Share.share({
        message: `Main STUDYVERSE AI se ${examLabel} ki taiyari kar raha/rahi hoon! Agar exam nikla ya 90%+ aaye to 100% Subscription Fees Wapas (T&C Applied). Tum bhi join karo: https://studyverse-ai-six.vercel.app`,
      });
    } catch {
      // ignore cancelled share
    }
  }

  function formatNiceDateTime(iso?: string): string {
    if (!iso) return "-";
    try {
      const d = new Date(iso);
      return d.toLocaleString("en-IN", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
    } catch {
      return iso;
    }
  }

  async function handleMonthlyLiveRegister() {
    const testId = mlData?.live_test?.id;
    if (!testId) return;
    setMlMsg("");
    if (!mlRegName.trim() || !mlRegPhone.trim() || !mlRegExam.trim()) {
      setMlMsg("Poora Naam, 10-digit Mobile Number aur Target Exam bharna zaroori hai.");
      return;
    }
    setMlSubmitting(true);
    const r = await mobileApi.monthlyLiveRegister(testId, {
      full_name: mlRegName.trim(),
      phone: mlRegPhone.trim(),
      target_exam: mlRegExam.trim(),
      state_district: mlRegDistrict.trim(),
    });
    setMlSubmitting(false);
    if (r.success && r.data) {
      setMlData(r.data);
      setMlMsg(r.data.message || "Registration successful! Aapka Admit Card ready hai.");
      ToastAndroid.show("Monthly Live Test Form Submitted!", ToastAndroid.SHORT);
    } else {
      setMlMsg(r.error?.message || "Registration submit nahi ho paya.");
    }
  }

  async function handleMonthlyLiveJoin() {
    const testId = mlData?.live_test?.id;
    if (!testId) return;
    setMlMsg("");
    setMlSubmitting(true);
    const r = await mobileApi.monthlyLiveJoin(testId);
    setMlSubmitting(false);
    if (r.success && r.data?.questions) {
      setMlActiveQuestions(r.data.questions);
      setMlCurrentIdx(0);
      setMlAnswers({});
      setMlSecondsLeft(Number(r.data.duration_minutes || 20) * 60);
    } else {
      setMlMsg(r.error?.message || "Live Test join nahi ho paya.");
    }
  }

  async function handleMonthlyLiveSubmit() {
    const testId = mlData?.live_test?.id;
    if (!testId) return;
    setMlSubmitting(true);
    const r = await mobileApi.monthlyLiveSubmit(testId, mlAnswers);
    setMlSubmitting(false);
    if (r.success && r.data) {
      setMlActiveQuestions([]);
      setMlData(r.data);
      setMlMsg("Live Test successfully submit ho gaya! Apna Live Rank niche dekhein.");
      ToastAndroid.show("Live Test Submitted!", ToastAndroid.SHORT);
    } else {
      setMlMsg(r.error?.message || "Submit error aaya. Dubara try karein.");
    }
  }

  // Boot: restore persistent 30-day auth token + check session + load catalog
  useEffect(() => {
    let active = true;
    (async () => {
      await initAuthToken();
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
      requestPhoneNotifPermission(false).then((allowed) => {
        mobileApi.studyReminders().then((r) => {
          if (r.success && r.data?.reminders) {
            setReminders(r.data.reminders);
            if (allowed && !sentReminderNotifRef.current && r.data.reminders.length > 0) {
              sentReminderNotifRef.current = true;
              const topRem = r.data.reminders[0];
              showPhoneNotification(
                topRem.title || "STUDYVERSE AI — Padhai ka samay!",
                topRem.body || "Aaj ka study goal aur mock test complete karein.",
                1001
              );
            }
          }
        });
      });
      mobileApi.mySubscription().then((r) => {
        if (r.success && r.data?.subscription) setMySub(r.data.subscription);
      });
      mobileApi.monthlyLiveCurrent().then((r) => {
        if (r.success && r.data) setMlData(r.data);
      });
    } else if (screen === "live_class") {
      setOrderNotice("");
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
    } else if (screen === "fee_refund") {
      setRefundMsg("");
      mobileApi.feeRefundStatus().then((r) => {
        if (r.success && r.data) setFeeRefundData(r.data);
      });
      if (!refundExamName && profile?.selected_exam) {
        setRefundExamName(String(profile.selected_exam).toUpperCase().replace(/-/g, " "));
      }
    } else if (screen === "offline_vault") {
      setOfflineMsg("");
      mobileApi.offlineVaultList().then((r) => {
        if (r.success && r.data?.items) {
          persistOfflineLocal(r.data.items);
        }
      });
    } else if (screen === "support") {
      setSupportNotice("");
      mobileApi.supportConfig().then((r) => {
        if (r.success && r.data) setSupportCfg(r.data);
      });
      mobileApi.supportTickets().then((r) => {
        if (r.success && r.data) setSupportTickets(r.data.tickets || []);
      });
    } else if (screen === "skills") {
      mobileApi.skillsHub().then((r) => { if (r.success && r.data) setSkillsData(r.data); });
    } else if (screen === "achievements") {
      mobileApi.achievementsCenter().then((r) => { if (r.success && r.data) setAchData(r.data); });
    } else if (screen === "current_affairs") {
      mobileApi.currentAffairsHub(appLang).then((r) => { if (r.success && r.data) setCaData(r.data); });
    } else if (screen === "community") {
      mobileApi.communityHub().then((r) => { if (r.success && r.data) setCommHub(r.data); });
      mobileApi.communityThreads().then((r) => { if (r.success && r.data) setCommThreads(r.data.threads || []); });
    } else if (screen === "important_qs") {
      mobileApi.importantQuestionsHub(iqDiff, iqType).then((r) => { if (r.success && r.data) setIqData(r.data); });
    } else if (screen === "leaderboard") {
      mobileApi.leaderboardScopes(lbScope).then((r) => { if (r.success && r.data) setLbScopedRows(r.data.rankings || []); });
    } else if (screen === "monthly_live") {
      setMlMsg("");
      setMlLoading(true);
      mobileApi.monthlyLiveCurrent().then((r) => {
        setMlLoading(false);
        if (r.success && r.data) setMlData(r.data);
      });
      if (!mlRegName && (user?.full_name || displayName)) setMlRegName(user?.full_name || displayName);
      if (!mlRegPhone && (user as any)?.phone) setMlRegPhone(String((user as any).phone));
      if (!mlRegExam && profile?.selected_exam) setMlRegExam(String(profile.selected_exam).toUpperCase().replace(/-/g, " "));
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
      const replyText = res.data.reply || "No response.";
      setAiConversationId(res.data.conversation_id);
      setAiMessages((prev) => [
        ...prev,
        {
          id: `a_${Date.now()}`,
          role: "assistant",
          text: replyText,
          meta: res.data.is_simulated ? "AI Teacher • Setup Gemini Key in Admin for Live AI" : "AI Teacher • Syllabus Scoped",
        },
      ]);
      if (aiAutoSpeak) {
        speakText(replyText, aiLang === "en" ? "en-IN" : "hi-IN");
      }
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

  async function handleVoiceAskAI() {
    if (aiListening || aiLoading) return;
    stopSpeaking();
    setAiListening(true);
    const voiceLang = aiLang === "en" ? "en-IN" : "hi-IN";
    const spoken = await startVoiceInput(voiceLang, "Apna sawaal boliye — AI Teacher sun raha hai...");
    setAiListening(false);
    if (spoken?.text) {
      await handleSendAI(spoken.text);
    } else if (Platform.OS === "android") {
      ToastAndroid.show("Aawaz sunai nahi di — Mic dabakar phir se bolein.", ToastAndroid.SHORT);
    }
  }

  async function runSpeakingPractice(rawSentence: string) {
    const sent = rawSentence.trim();
    if (!sent || speakBusy) return;
    const roleplays: any[] = skillsData?.speaking_roleplays || [];
    const activeRp = roleplays.find((r) => r.id === speakScenario);
    setSpeakLog((p) => [...p, { who: "you", text: sent }]);
    setSpeakInput("");
    setSpeakBusy(true);
    const r = await mobileApi.speakingPartner(sent, activeRp?.title || "Daily Conversation", {
      scenario: speakScenario,
      preferred_language: appLang,
    });
    setSpeakBusy(false);
    if (r.success && r.data) {
      const replyFull = String(r.data.partner_reply || r.data.ai_reply || "Great effort! Keep practicing.");
      const voicePart = String(r.data.ai_reply || r.data.corrected_english || replyFull);
      setSpeakLog((p) => [...p, { who: "ai", text: replyFull, speakable: voicePart }]);
      if (typeof r.data.confidence_score === "number") {
        setSpeakConfidence({
          score: r.data.confidence_score,
          level: String(r.data.confidence_level || "Good"),
        });
      }
      if (aiAutoSpeak) {
        speakText(voicePart, "en-IN");
      }
    } else if (r.error?.message && Platform.OS === "android") {
      ToastAndroid.show(r.error.message, ToastAndroid.SHORT);
    }
  }

  async function handleVoiceSpeakingTap() {
    if (speakListening || speakBusy) return;
    stopSpeaking();
    setSpeakListening(true);
    const spoken = await startVoiceInput("en-IN", "English me bolein — AI Coach sun raha hai...");
    setSpeakListening(false);
    if (spoken?.text) {
      await runSpeakingPractice(spoken.text);
    } else if (Platform.OS === "android") {
      ToastAndroid.show("Aawaz capture nahi hui — dobara Mic dabayein.", ToastAndroid.SHORT);
    }
  }

  async function handleListenRepeatLesson(lesson: any) {
    if (speakListening || speakBusy) return;
    stopSpeaking();
    setSpeakListening(true);
    const spoken = await startVoiceInput("en-IN", `Bolein: ${lesson.english}`);
    setSpeakListening(false);
    if (!spoken?.text) {
      if (Platform.OS === "android") {
        ToastAndroid.show("Boliye aur dobara try karein.", ToastAndroid.SHORT);
      }
      return;
    }
    setSpeakBusy(true);
    const r = await mobileApi.speakingPartner(spoken.text, lesson.title || "Listen & Repeat", {
      scenario: "listen_repeat",
      target_sentence: lesson.english,
      preferred_language: appLang,
    });
    setSpeakBusy(false);
    if (r.success && r.data) {
      const score = Number(r.data.match_accuracy_pct ?? r.data.confidence_score ?? 0);
      const fb = String(r.data.hindi_feedback || "Achha prayas!");
      setLessonScores((prev) => ({ ...prev, [lesson.id]: { score, spoken: spoken.text, feedback: fb } }));
      if (aiAutoSpeak && r.data.ai_reply) {
        speakText(String(r.data.ai_reply), "en-IN");
      }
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
        { key: "home" as Screen, label: "Home", icons: NAV_ICONS.home },
        { key: "pdfs" as Screen, label: "Learn", icons: NAV_ICONS.pdfs },
        { key: "ai" as Screen, label: "AI", fab: true },
        { key: "practice" as Screen, label: "Practice", icons: NAV_ICONS.practice },
        { key: "profile" as Screen, label: "Profile", icons: NAV_ICONS.profile },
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
            <Image
              source={active ? item.icons!.on : item.icons!.off}
              style={styles.navVectorIcon}
              resizeMode="contain"
            />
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
                setAuthError("");
                setAuthNotice("");
                const cfg = await mobileApi.googleConfig();
                if (cfg.success && cfg.data?.browser_oauth_ready) {
                  setAuthNotice("Google Login browser me khul raha hai...");
                  Linking.openURL(`${API_ORIGIN}/api/v1/accounts/google/start/?source=app`);
                } else {
                  setAuthNotice("Google Login active karne ke liye Render Environment me GOOGLE_OAUTH_CLIENT_ID aur GOOGLE_OAUTH_CLIENT_SECRET add karein.");
                }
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
                onChangeText={(txt) => {
                  setPhoneInput(txt);
                  if (otpSessionToken) {
                    setOtpSessionToken("");
                    setOtpInput("");
                  }
                }}
              />
              {!otpSessionToken ? (
                <TouchableOpacity
                  style={styles.primaryBtn}
                  disabled={otpBusy}
                  onPress={async () => {
                    const clean10 = phoneInput.replace(/\D/g, "").slice(-10);
                    if (clean10.length !== 10) {
                      setAuthError("Kripya sahi 10-digit mobile number dalein.");
                      return;
                    }
                    setAuthError("");
                    setAuthNotice("");
                    setOtpBusy(true);
                    const savedTrust = await getLocalPref(`sv_trust_${clean10}`);
                    if (savedTrust) {
                      const instant = await mobileApi.phoneInstantLogin(clean10, "android-sv-v1", savedTrust);
                      if (instant.success && instant.data?.id) {
                        setOtpBusy(false);
                        setUser(instant.data);
                        const profRes = await mobileApi.profile();
                        const p = profRes.success ? profRes.data : null;
                        setProfile(p);
                        if (p?.selected_state) setSelectedStateCode(p.selected_state);
                        setScreen(p?.selected_exam ? "home" : "exam_hub");
                        return;
                      }
                    }
                    const r = await mobileApi.requestPhoneOtp(clean10);
                    setOtpBusy(false);
                    if (r.success && r.data?.otp_session_token) {
                      setOtpSessionToken(String(r.data.otp_session_token));
                      setAuthNotice(String(r.data.message || "6-digit OTP aapke phone par bhej diya gaya hai!"));
                    } else {
                      setAuthError(r.error?.message || "OTP bhejne me dikkat aayi.");
                    }
                  }}
                >
                  <Text style={styles.primaryBtnText}>{otpBusy ? "Sending OTP..." : "Send OTP (SMS)"}</Text>
                </TouchableOpacity>
              ) : (
                <View>
                  <TextInput
                    style={styles.input}
                    placeholder="Enter 6-digit OTP"
                    placeholderTextColor={PALETTE.muted}
                    keyboardType="number-pad"
                    maxLength={6}
                    value={otpInput}
                    onChangeText={setOtpInput}
                  />
                  <TouchableOpacity
                    style={[styles.primaryBtn, { backgroundColor: "#16A34A" }]}
                    disabled={otpBusy || otpInput.trim().length < 4}
                    onPress={async () => {
                      const clean10 = phoneInput.replace(/\D/g, "").slice(-10);
                      setAuthError("");
                      setAuthNotice("");
                      setOtpBusy(true);
                      const v = await mobileApi.verifyPhoneOtp(clean10, otpInput.trim(), otpSessionToken, "android-sv-v1");
                      setOtpBusy(false);
                      if (v.success && v.data?.id) {
                        if (v.data.trusted_device_token) {
                          await setLocalPref(`sv_trust_${clean10}`, String(v.data.trusted_device_token));
                        }
                        setOtpSessionToken("");
                        setOtpInput("");
                        setUser(v.data);
                        const profRes = await mobileApi.profile();
                        const p = profRes.success ? profRes.data : null;
                        setProfile(p);
                        if (p?.selected_state) setSelectedStateCode(p.selected_state);
                        setScreen(p?.selected_exam ? "home" : "exam_hub");
                      } else {
                        setAuthError(v.error?.message || "Galat OTP. Dobara check karein.");
                      }
                    }}
                  >
                    <Text style={styles.primaryBtnText}>{otpBusy ? "Verifying..." : "Verify OTP & Login →"}</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={{ marginTop: 8, alignItems: "center" }}
                    onPress={() => {
                      setOtpSessionToken("");
                      setOtpInput("");
                      setAuthNotice("");
                    }}
                  >
                    <Text style={{ color: PALETTE.royalBright, fontWeight: "700", fontSize: 12 }}>Resend / Change Number</Text>
                  </TouchableOpacity>
                </View>
              )}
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
                <Image source={CAT_ICONS[cat.slug] || CAT_ICONS.school} style={styles.catVectorIcon} resizeMode="contain" />
                <View style={{ flex: 1 }}>
                  <Text style={styles.catTitle} numberOfLines={1}>{cat.name}</Text>
                  <Text style={styles.catSub} numberOfLines={1}>{cat.subtitle}</Text>
                </View>
                <View style={styles.catChevronCircle}><Text style={{ color: "#1E293B", fontWeight: "900", fontSize: 15, marginTop: -1 }}>›</Text></View>
              </TouchableOpacity>
            );
          })}
        </View>

        {/* Popular Exams Horizontal Strip */}
        <View style={styles.secHeader}>
          <Text style={styles.secTitle}>Popular Exams ({currentStateObj.name})</Text>
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 14 }}>
          {popularExams.map((ex) => (
            <TouchableOpacity key={ex.slug} style={styles.popCard} onPress={() => openExamSetup(ex)}>
              <ExamCrestBadge ex={ex} size={54} />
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
              <ExamCrestBadge ex={ex} size={44} />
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
            <View style={{ flexDirection: "row", alignItems: "center", flex: 1 }}>
              <Image source={ICON_UI_MAP_PIN} style={{ width: 16, height: 16, marginRight: 6, tintColor: PALETTE.gold }} resizeMode="contain" />
              <Text style={styles.activeScopeText} numberOfLines={1}>
                {activeScopeSummary || "Select State & Exam"}
              </Text>
            </View>
            <Text style={styles.activeScopeChange}>Change ▾</Text>
          </TouchableOpacity>

          {/* Swipeable Home Hero Banner Carousel (Slide 1: 3D Student | Slide 2: Leaderboard Rewards | Slide 3+: Admin Banners) */}
          <View style={{ marginTop: 12 }}>
            <ScrollView
              horizontal
              pagingEnabled
              showsHorizontalScrollIndicator={false}
              decelerationRate="fast"
              snapToInterval={HOME_BANNER_W + 12}
              snapToAlignment="start"
              contentContainerStyle={{ paddingRight: 4 }}
              onMomentumScrollEnd={(e) => {
                const idx = Math.round(e.nativeEvent.contentOffset.x / (HOME_BANNER_W + 12));
                setActiveBannerIdx(Math.max(0, idx));
              }}
            >
              {/* Slide 1: Smart 3D Student AI Learning Banner */}
              <View style={[styles.heroCard, { width: HOME_BANNER_W, marginTop: 0, marginRight: 12 }]}>
                <View style={{ flex: 1 }}>
                  <Text style={styles.heroTitle}>Your AI Learning Journey Starts Here!</Text>
                  <Text style={styles.heroSub}>Study Smart • Score High</Text>
                  <TouchableOpacity style={styles.goldCta} onPress={() => setScreen("ai")}>
                    <Text style={styles.goldCtaText}>Start Learning →</Text>
                  </TouchableOpacity>
                </View>
                <Image source={STUDENT_HERO} style={styles.heroMascotImg} resizeMode="cover" />
              </View>

              {/* Slide 2: Premium Mock Test Leaderboard Rewards Banner (Swipe Right) */}
              <TouchableOpacity
                activeOpacity={0.92}
                style={[styles.promoBannerSlide, { width: HOME_BANNER_W, marginRight: adminBanners.length > 0 ? 12 : 0 }]}
                onPress={() => setScreen("monthly_live")}
              >
                <Image source={BANNER_LEADERBOARD_REWARDS} style={styles.promoBannerImg} resizeMode="cover" />
              </TouchableOpacity>

              {/* Slide 3+: Dynamic Admin-Managed Banners (Live via /api/v1/admin-center/banners/) */}
              {adminBanners.map((b, i) => (
                <TouchableOpacity
                  key={b.id}
                  activeOpacity={0.92}
                  style={[styles.promoBannerSlide, { width: HOME_BANNER_W, marginRight: i < adminBanners.length - 1 ? 12 : 0 }]}
                  onPress={() => setScreen((b.target_screen as Screen) || "leaderboard")}
                >
                  <Image source={{ uri: b.image_url }} style={styles.promoBannerImg} resizeMode="cover" />
                </TouchableOpacity>
              ))}
            </ScrollView>

            {/* Carousel Pagination Dots */}
            <View style={styles.bannerDotsRow}>
              {Array.from({ length: 2 + adminBanners.length }).map((_, idx) => (
                <View
                  key={idx}
                  style={[styles.bannerDot, activeBannerIdx === idx && styles.bannerDotActive]}
                />
              ))}
            </View>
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
                <Image source={tool.img} style={styles.toolVectorIcon} resizeMode="contain" />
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
                <Image source={ICON_TOOL_LEADERBOARD} style={{ width: 36, height: 36, marginRight: 10 }} resizeMode="contain" />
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
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ paddingHorizontal: 14, paddingTop: 10, maxHeight: 48 }}>
          {[
            { id: "india", label: "All India" },
            { id: "state", label: "State-Wise" },
            { id: "district", label: "District" },
            { id: "exam", label: "Exam-Wise" },
            { id: "daily", label: "Daily" },
            { id: "weekly", label: "Weekly" },
            { id: "friends", label: "Friends" },
          ].map((sc) => (
            <TouchableOpacity
              key={sc.id}
              style={[styles.pillBtn, lbScope === sc.id && styles.pillBtnActive, { marginRight: 8 }]}
              onPress={() => {
                setLbScope(sc.id);
                mobileApi.leaderboardScopes(sc.id).then((r) => {
                  if (r.success && r.data) setLbScopedRows(r.data.rankings || []);
                });
              }}
            >
              <Text style={{ color: lbScope === sc.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 11.5 }}>{sc.label}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
        {lbScopedRows.length > 0 && (
          <View style={{ paddingHorizontal: 16, paddingTop: 8 }}>
            {lbScopedRows.slice(0, 10).map((row: any) => (
              <View key={`${row.rank}-${row.name}`} style={[styles.card, { marginBottom: 6, flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 10 }]}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep }}>#{row.rank} {row.name} {row.is_me ? "(You)" : ""}</Text>
                <Text style={{ fontWeight: "800", color: "#15803D" }}>{row.total_score} pts ({row.state})</Text>
              </View>
            ))}
          </View>
        )}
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
        <View style={{ flexDirection: "row", alignItems: "center" }}>
          <TouchableOpacity
            onPress={() => {
              const next = !aiAutoSpeak;
              setAiAutoSpeak(next);
              if (!next) stopSpeaking();
            }}
            style={{ marginRight: 10, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 8, backgroundColor: aiAutoSpeak ? "#15803D" : "#475569" }}
          >
            <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 11 }}>{aiAutoSpeak ? "Voice: ON" : "Voice: OFF"}</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={() => setAiLang(aiLang === "hi" ? "en" : "hi")}>
            <Text style={{ color: PALETTE.gold, fontWeight: "800" }}>{aiLang.toUpperCase()}</Text>
          </TouchableOpacity>
        </View>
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

        <View style={[styles.card, { marginTop: 10, backgroundColor: darkMode ? "#131C31" : "#EFF6FF", borderColor: darkMode ? "#334155" : "#BFDBFE" }]}>
          <Text style={{ fontWeight: "900", fontSize: 13.5, color: darkMode ? "#F1F5F9" : PALETTE.royalDeep }}>
            Photo-Click Doubt Scanner (Copy / Book se Seedha Scan)
          </Text>
          <Text style={{ fontSize: 11.5, color: darkMode ? "#94A3B8" : PALETTE.muted, marginTop: 2, marginBottom: 8 }}>
            Sawaal ki photo khichein ya gallery se chunein — turant Hindi/English step-by-step hal paayein.
          </Text>
          <TextInput
            style={[styles.input, { marginBottom: 8, backgroundColor: darkMode ? "#0F172A" : "#FFF", color: darkMode ? "#F1F5F9" : PALETTE.ink }]}
            placeholder="Optional: Sawaal ke baare me 1 line likhein (e.g. Solve Q.4)"
            placeholderTextColor={PALETTE.muted}
            value={photoDoubtCaption}
            onChangeText={setPhotoDoubtCaption}
          />
          <View style={{ flexDirection: "row" }}>
            <TouchableOpacity
              style={[styles.primaryBtn, { flex: 1, marginRight: 8, paddingVertical: 10 }]}
              onPress={() => handlePickAndSolvePhotoDoubt("camera")}
              disabled={photoDoubtLoading}
            >
              <Text style={styles.primaryBtnText}>{photoDoubtLoading ? "Scanning..." : "Camera Scan"}</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.whiteOutlineBtn, { flex: 1, paddingVertical: 10 }]}
              onPress={() => handlePickAndSolvePhotoDoubt("gallery")}
              disabled={photoDoubtLoading}
            >
              <Text style={{ color: PALETTE.royalDeep, fontWeight: "800" }}>Gallery Photo</Text>
            </TouchableOpacity>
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
            {m.role !== "user" && (
              <View style={{ flexDirection: "row", flexWrap: "wrap", marginTop: 6 }}>
                <TouchableOpacity
                  style={{ marginRight: 8, marginBottom: 4, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 8, backgroundColor: "#DCFCE7" }}
                  onPress={() => speakText(m.text, aiLang === "en" ? "en-IN" : "hi-IN")}
                >
                  <Text style={{ color: "#166534", fontSize: 11, fontWeight: "800" }}>Sunen (Listen)</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={{ marginRight: 8, marginBottom: 4, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 8, backgroundColor: "#FEE2E2" }}
                  onPress={() => stopSpeaking()}
                >
                  <Text style={{ color: "#991B1B", fontSize: 11, fontWeight: "800" }}>Stop</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={{ marginBottom: 4, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 8, backgroundColor: "#E0E7FF" }}
                  onPress={() =>
                    saveToOfflineVault({
                      item_type: "doubt",
                      title: m.text.slice(0, 60) || "AI Teacher Solution",
                      content_text: m.text,
                    })
                  }
                >
                  <Text style={{ color: "#3730A3", fontSize: 11, fontWeight: "800" }}>Save Offline</Text>
                </TouchableOpacity>
              </View>
            )}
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
        <TouchableOpacity
          style={[styles.chatSendBtn, { backgroundColor: aiListening ? "#DC2626" : "#16A34A", marginRight: 8, paddingHorizontal: 12, width: "auto" }]}
          onPress={() => handleVoiceAskAI()}
          disabled={aiListening || aiLoading}
        >
          <Text style={{ color: "#FFF", fontWeight: "900", fontSize: 12 }}>{aiListening ? "Sun raha..." : "Mic"}</Text>
        </TouchableOpacity>
        <TextInput
          style={styles.chatInput}
          placeholder="Bolkar ya likhkar sawaal poochein..."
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
        <Text style={styles.subHeaderTitle}>Diagnostic Test</Text>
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
            <View style={{ marginTop: 8 }}>
              <Text style={{ color: PALETTE.ink, fontWeight: "800", fontSize: 15 }}>
                Level: {diagReport.estimated_level || diagReport.level || "Assessed"} • Accuracy: {Math.round(Number(diagReport.accuracy_percentage || diagReport.score_percentage || 0))}%
              </Text>
              {!!diagReport.summary && <Text style={{ color: PALETTE.slate, marginTop: 4 }}>{String(diagReport.summary)}</Text>}
              <TouchableOpacity style={[styles.primaryBtn, { marginTop: 12 }]} onPress={() => setScreen("planner")}>
                <Text style={styles.primaryBtnText}>Open Personalized Study Plan →</Text>
              </TouchableOpacity>
            </View>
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
        <Text style={styles.subHeaderTitle}>Class & Exam PDFs</Text>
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
            <TouchableOpacity
              key={d.id}
              activeOpacity={0.85}
              style={styles.examRowCard}
              onPress={() => {
                if (d.pdf_url) {
                  Linking.openURL(String(d.pdf_url)).catch(() => {
                    ToastAndroid.show("PDF link open nahi ho paya.", ToastAndroid.SHORT);
                  });
                } else {
                  ToastAndroid.show("Ye PDF abhi processing me hai.", ToastAndroid.SHORT);
                }
              }}
            >
              <View style={[styles.emblemCircleSmall, { backgroundColor: "#BE185D" }]}>
                <Text style={styles.emblemTextSmall}>PDF</Text>
              </View>
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={styles.examRowTitle}>{d.title}</Text>
                <Text style={styles.examRowSub}>
                  {d.class_or_level || "General"} • {d.subject_name || "All"} • {d.source_authority || `${d.total_pages || ""} pages`}
                </Text>
              </View>
              {!!d.pdf_url && (
                <View style={{ backgroundColor: "#EFF6FF", paddingHorizontal: 10, paddingVertical: 6, borderRadius: 10 }}>
                  <Text style={{ color: PALETTE.royalBright, fontWeight: "900", fontSize: 11 }}>Open →</Text>
                </View>
              )}
            </TouchableOpacity>
          ))
        )}
      </View>
    </ScrollView>
  );

  // ── SCREEN 9: PREMIUM PROFILE & MODULAR SETTINGS (ZERO EMOJIS) ─────────────
  const renderProfile = () => {
    const activePlanName = mySub?.plan_name || mySub?.plan_slug?.toUpperCase() || "Free Starter";
    const ticketsLeft = mySub?.remaining_ai_tickets ?? mySub?.daily_ai_tickets ?? "Active";
    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        {/* Premium Royal Blue Profile Header */}
        <View style={styles.profHeroHeader}>
          <View style={styles.profTopBar}>
            <Text style={styles.profTopTitle}>My Profile</Text>
            <TouchableOpacity style={styles.profGearBtn} onPress={() => setScreen("settings")}>
              <Image source={ICON_UI_SETTINGS} style={{ width: 22, height: 22, tintColor: "#FFFFFF" }} resizeMode="contain" />
            </TouchableOpacity>
          </View>

          <View style={styles.profIdentityRow}>
            <Image source={activeAvatar3D} style={styles.profAvatarImg} resizeMode="cover" />
            <View style={{ flex: 1, marginLeft: 14 }}>
              <View style={{ flexDirection: "row", alignItems: "center" }}>
                <Text style={[styles.profUserName, { flexShrink: 1 }]} numberOfLines={1}>{displayName}</Text>
                <TouchableOpacity
                  style={styles.profEditNameBtn}
                  onPress={() => {
                    setEditNameInput(user?.full_name || displayName || "");
                    setEditPhoneInput((user as any)?.phone || "");
                    setEditProfileMsg("");
                    setEditProfileOpen(true);
                  }}
                >
                  <Text style={styles.profEditNameText}>Edit</Text>
                </TouchableOpacity>
              </View>
              <Text style={styles.profUserEmail} numberOfLines={1}>{user?.email || "Student Account"}</Text>
              <View style={styles.profPlanPill}>
                <Image source={ICON_UI_CROWN} style={{ width: 14, height: 14, marginRight: 6 }} resizeMode="contain" />
                <Text style={styles.profPlanPillText}>{activePlanName}</Text>
              </View>
            </View>
          </View>

          {/* 3-Column Quick Stats Strip */}
          <View style={styles.profStatsRow}>
            <View style={styles.profStatBox}>
              <Text style={styles.profStatVal}>{String(ticketsLeft)}</Text>
              <Text style={styles.profStatLbl}>AI Tickets</Text>
            </View>
            <View style={[styles.profStatBox, styles.profStatDivider]}>
              <Text style={styles.profStatVal}>{currentStateObj.code}</Text>
              <Text style={styles.profStatLbl}>State</Text>
            </View>
            <View style={styles.profStatBox}>
              <Text style={styles.profStatVal}>{aiLang === "hi" ? "Hindi" : "English"}</Text>
              <Text style={styles.profStatLbl}>AI Medium</Text>
            </View>
          </View>

          {/* Auto 3D Profile Avatar Switcher */}
          <View style={styles.avatarPickerRow}>
            <Text style={styles.avatarPickerLabel}>3D Avatar:</Text>
            <View style={{ flexDirection: "row", alignItems: "center" }}>
              {AVATARS_3D.map((av, idx) => (
                <TouchableOpacity
                  key={idx}
                  onPress={() => setAvatarIdx(idx)}
                  style={[styles.avatarChoiceWrap, avatarIdx === idx && styles.avatarChoiceActive]}
                >
                  <Image source={av} style={styles.avatarChoiceImg} resizeMode="cover" />
                </TouchableOpacity>
              ))}
            </View>
          </View>
        </View>

        {/* Active Syllabus Scope Card */}
        <TouchableOpacity style={styles.profScopeCard} onPress={() => setScreen("exam_hub")}>
          <View style={[styles.profMenuIconWrap, { backgroundColor: "#DBEAFE" }]}>
            <Image source={ICON_UI_MAP_PIN} style={{ width: 22, height: 22 }} resizeMode="contain" />
          </View>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={styles.profScopeLabel}>Active Learning Goal</Text>
            <Text style={styles.profScopeValue} numberOfLines={1}>
              {activeScopeSummary || "Select State, Board & Class"}
            </Text>
          </View>
          <View style={styles.profChangeChip}>
            <Text style={styles.profChangeChipText}>Change</Text>
          </View>
        </TouchableOpacity>

        {/* Upgrade Banner Card */}
        <TouchableOpacity style={styles.profUpgradeCard} onPress={() => setScreen("subscription")}>
          <Image source={ICON_UI_CROWN} style={{ width: 34, height: 34, marginRight: 12 }} resizeMode="contain" />
          <View style={{ flex: 1 }}>
            <Text style={styles.profUpgradeTitle}>Subscription & VIP Live Class (₹99 – ₹2999)</Text>
            <Text style={styles.profUpgradeSub}>Unlock daily AI Teacher, unlimited tests & PDFs</Text>
          </View>
          <View style={styles.catChevronCircle}>
            <Text style={{ color: "#1E293B", fontWeight: "900", fontSize: 15, marginTop: -1 }}>›</Text>
          </View>
        </TouchableOpacity>

        {/* Clean Vector Menu Card */}
        <View style={[styles.card, { marginHorizontal: 16, paddingVertical: 6 }]}>
          {[
            { label: "Live Leaderboard", sub: "All-India Mock Test Ranks", icon: ICON_TOOL_LEADERBOARD, bg: "#FEF3C7", target: "leaderboard" as Screen },
            { label: "My Performance", sub: "Accuracy & Score Analytics", icon: ICON_TOOL_PERFORMANCE, bg: "#E0ECFF", target: "performance" as Screen },
            { label: "Study Planner", sub: "Daily AI Timetable", icon: ICON_TOOL_PLANNER, bg: "#FFEDD5", target: "planner" as Screen },
            { label: "My Notes", sub: "Saved Revision Notes", icon: ICON_TOOL_NOTES, bg: "#DCFCE7", target: "notes" as Screen },
            { label: "Scoped Class PDFs", sub: "Board & Exam Notes", icon: ICON_TOOL_PDFS, bg: "#FCE7F3", target: "pdfs" as Screen },
            { label: "Refer & Earn", sub: "Invite Friends & Earn Rewards", icon: ICON_TOOL_REFER, bg: "#E0F2FE", target: "refer" as Screen },
            { label: "Settings & Security", sub: "Language, Shield & Account", icon: ICON_UI_SETTINGS, bg: "#F1F5F9", target: "settings" as Screen },
          ].map((item, idx, arr) => (
            <TouchableOpacity
              key={item.label}
              style={[styles.profMenuRow, idx === arr.length - 1 && { borderBottomWidth: 0 }]}
              onPress={() => setScreen(item.target)}
            >
              <View style={[styles.profMenuIconWrap, { backgroundColor: item.bg }]}>
                <Image source={item.icon} style={{ width: 22, height: 22 }} resizeMode="contain" />
              </View>
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={styles.profMenuTitle}>{item.label}</Text>
                <Text style={styles.profMenuSub}>{item.sub}</Text>
              </View>
              <Text style={{ color: PALETTE.muted, fontSize: 20, fontWeight: "700" }}>›</Text>
            </TouchableOpacity>
          ))}
        </View>

        {/* Clean Outlined Logout Button */}
        <TouchableOpacity style={styles.profLogoutBtn} onPress={handleLogout}>
          <Image source={ICON_UI_LOGOUT} style={{ width: 20, height: 20, marginRight: 8 }} resizeMode="contain" />
          <Text style={styles.profLogoutText}>Logout from StudyVerse AI</Text>
        </TouchableOpacity>
      </ScrollView>
    );
  };

  const renderSettings = () => (
    <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("profile")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>Settings & Security</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={styles.card}>
          <Text style={styles.secTitle}>Account & Syllabus</Text>
          <TouchableOpacity style={styles.profMenuRow} onPress={() => setScreen("exam_hub")}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#DBEAFE" }]}>
              <Image source={ICON_UI_MAP_PIN} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <Text style={[styles.profMenuTitle, { flex: 1, marginLeft: 12 }]}>State / Exam / Subjects</Text>
            <Text style={{ color: PALETTE.royalBright, fontWeight: "800" }}>Change ›</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.profMenuRow} onPress={() => setLangModalOpen(true)}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#EDE9FE" }]}>
              <Image source={ICON_UI_GLOBE} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={styles.profMenuTitle}>{tr(appLang, "app_language")}</Text>
              <Text style={styles.profMenuSub}>12 Indian Languages (Hindi, Bengali, Tamil, Marathi, Urdu...)</Text>
            </View>
            <Text style={{ color: PALETTE.purple, fontWeight: "900" }}>
              {(ALL_INDIA_LANGUAGES.find((l) => l.code === appLang)?.native || "हिन्दी")} ›
            </Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.profMenuRow}
            onPress={async () => {
              const ok = await requestPhoneNotifPermission(true);
              if (ok) {
                await showPhoneNotification(
                  "STUDYVERSE AI Notifications Active!",
                  "Ab aapko roz study reminders, mock test alerts aur VIP Live Class notifications phone ke upar milenge.",
                  1002
                );
                ToastAndroid.show("Top phone notification bhej diya gaya!", ToastAndroid.SHORT);
              }
            }}
          >
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#FEF3C7" }]}>
              <Image source={ICON_UI_SETTINGS} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={styles.profMenuTitle}>Phone Top Notifications</Text>
              <Text style={styles.profMenuSub}>Tap to Allow Permission & Test Alert</Text>
            </View>
            <Text style={{ color: notifPermission === "granted" ? PALETTE.success : PALETTE.royalBright, fontWeight: "900", fontSize: 12 }}>
              {notifPermission === "granted" ? "TEST ›" : "ALLOW ›"}
            </Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.profMenuRow} onPress={toggleDarkMode}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: darkMode ? "#1E293B" : "#E0E7FF" }]}>
              <Image source={ICON_UI_GLOBE} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={styles.profMenuTitle}>Night Study Dark Mode</Text>
              <Text style={styles.profMenuSub}>Eye-safe dark theme for late-night study</Text>
            </View>
            <Text style={{ color: darkMode ? PALETTE.success : PALETTE.royalBright, fontWeight: "900", fontSize: 12 }}>
              {darkMode ? "ON ›" : "OFF ›"}
            </Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.profMenuRow} onPress={() => setScreen("offline_vault")}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#E0E7FF" }]}>
              <Image source={ICON_TOOL_NOTES} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={styles.profMenuTitle}>Offline Revision Vault</Text>
              <Text style={styles.profMenuSub}>Bina internet saved notes &amp; doubts padhein</Text>
            </View>
            <Text style={{ color: PALETTE.royalBright, fontWeight: "800" }}>{offlineItems.length} ›</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.profMenuRow} onPress={() => setScreen("support")}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#DCFCE7" }]}>
              <Image source={ICON_UI_SETTINGS} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={styles.profMenuTitle}>1-Tap Direct Support</Text>
              <Text style={styles.profMenuSub}>WhatsApp Direct + Fast Helpdesk Ticket</Text>
            </View>
            <Text style={{ color: PALETTE.success, fontWeight: "800" }}>Open ›</Text>
          </TouchableOpacity>
          <View style={[styles.profMenuRow, { borderBottomWidth: 0 }]}>
            <View style={[styles.profMenuIconWrap, { backgroundColor: "#DCFCE7" }]}>
              <Image source={CAT_ICONS.defence} style={{ width: 20, height: 20 }} resizeMode="contain" />
            </View>
            <Text style={[styles.profMenuTitle, { flex: 1, marginLeft: 12 }]}>Anti-Hacker Security Shield</Text>
            <Text style={{ color: PALETTE.success, fontWeight: "900", fontSize: 12 }}>ACTIVE</Text>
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
        <Text style={styles.subHeaderTitle}>My Notes</Text>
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

  // ── NATIVE STUDY PLANNER (ZERO RAW JSON) ──────────────────────────────────
  const renderPlanner = () => {
    const plan = planData?.plan || planData || null;
    const tasks: any[] = Array.isArray(plan?.tasks) ? plan.tasks : [];
    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>Study Planner</Text>
          <View style={{ width: 24 }} />
        </View>
        <View style={styles.bodyPad}>
          <View style={styles.plannerHeroCard}>
            <View style={{ flexDirection: "row", alignItems: "center" }}>
              <Image source={ICON_TOOL_PLANNER} style={{ width: 42, height: 42, marginRight: 12 }} resizeMode="contain" />
              <View style={{ flex: 1 }}>
                <Text style={styles.plannerHeroTitle}>{plan?.title || "Today's Smart Study Plan"}</Text>
                <Text style={styles.plannerHeroSub}>
                  {plan?.plan_date ? `Date: ${plan.plan_date}` : "Daily AI Schedule"} • {plan?.total_allocated_minutes || 60} mins target
                </Text>
              </View>
            </View>
            {!!plan?.generation_reason && (
              <Text style={styles.plannerHeroNote}>{plan.generation_reason}</Text>
            )}
          </View>

          <View style={[styles.card, { marginTop: 12, marginBottom: 4, backgroundColor: "#EFF6FF", borderColor: "#BFDBFE" }]}>
            <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
              <View style={{ flex: 1, marginRight: 10 }}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 13 }}>Chhoota Hua Kaam Auto-Adjust</Text>
                <Text style={{ fontSize: 11.5, color: PALETTE.muted, marginTop: 2 }}>Missed study tasks ko 1 tap me kal ke timetable me shift karein.</Text>
              </View>
              <TouchableOpacity
                style={[styles.primaryBtn, { width: "auto", paddingHorizontal: 14, paddingVertical: 9 }]}
                onPress={async () => {
                  const r = await mobileApi.plannerAutoReschedule();
                  if (r.success && r.data) setReschedMsg(String(r.data.message || "Adjusted!"));
                }}
              >
                <Text style={{ color: "#FFF", fontWeight: "900", fontSize: 11.5 }}>Auto-Adjust</Text>
              </TouchableOpacity>
            </View>
            {!!reschedMsg && <Text style={{ color: "#15803D", fontSize: 12, marginTop: 6, fontWeight: "700" }}>{reschedMsg}</Text>}
          </View>

          <Text style={[styles.secTitle, { marginTop: 14, marginBottom: 10 }]}>
            Aaj ke Subject Targets ({tasks.length})
          </Text>

          {tasks.length === 0 ? (
            <View style={styles.card}>
              <Text style={{ color: PALETTE.slate, lineHeight: 20 }}>
                Aapke syllabus ke hisab se aaj ka study plan taiyar ho raha hai. Niche button daba kar AI Teacher se aaj ka topic start karein.
              </Text>
              <TouchableOpacity style={[styles.primaryBtn, { marginTop: 12 }]} onPress={() => setScreen("ai")}>
                <Text style={styles.primaryBtnText}>Start Studying with AI Teacher →</Text>
              </TouchableOpacity>
            </View>
          ) : (
            tasks.map((t, idx) => (
              <View key={t.id || idx} style={styles.taskCard}>
                <View style={styles.taskCardTop}>
                  <View style={styles.taskNumCircle}>
                    <Text style={styles.taskNumText}>{idx + 1}</Text>
                  </View>
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={styles.taskTitle}>{t.subject_name || t.title || "Study Block"}</Text>
                    <Text style={styles.taskObj}>{t.learning_objective || t.reason_text || "Focused syllabus revision"}</Text>
                  </View>
                  <View style={[styles.taskStatusPill, t.is_completed && { backgroundColor: "#DCFCE7" }]}>
                    <Text style={[styles.taskStatusText, t.is_completed && { color: "#15803D" }]}>
                      {t.is_completed ? "Done" : "Pending"}
                    </Text>
                  </View>
                </View>
                <View style={styles.taskMetaRow}>
                  <Text style={styles.taskMetaChip}>{t.estimated_minutes || 15} mins</Text>
                  <Text style={styles.taskMetaChip}>{(t.difficulty || "Medium").toUpperCase()}</Text>
                  <Text style={styles.taskMetaChip}>{t.recommended_question_count || 5} Qs Practice</Text>
                  <TouchableOpacity
                    style={styles.taskStartBtn}
                    onPress={() => {
                      setAiInput(`${t.subject_name || t.title} ke exam-important topics aur practice questions samjhaiye.`);
                      setScreen("ai");
                    }}
                  >
                    <Text style={styles.taskStartBtnText}>Start →</Text>
                  </TouchableOpacity>
                </View>
              </View>
            ))
          )}
        </View>
      </ScrollView>
    );
  };

  // ── NATIVE PERFORMANCE ANALYTICS (ZERO RAW JSON) ──────────────────────────
  const renderPerformance = () => {
    const summary = perfData?.summary || perfData || {};
    const accuracy = Math.round(Number(summary.overall_accuracy ?? summary.accuracy_percentage ?? 0));
    const testsDone = Number(summary.tests_completed ?? summary.total_attempts ?? 0);
    const avgScore = Math.round(Number(summary.average_score ?? summary.avg_percentage ?? 0));
    const subjects: any[] = Array.isArray(perfData?.subjects || perfData?.subject_breakdown)
      ? (perfData?.subjects || perfData?.subject_breakdown)
      : [];
    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>My Performance</Text>
          <View style={{ width: 24 }} />
        </View>
        <View style={styles.bodyPad}>
          <View style={styles.kpiRow}>
            <View style={[styles.kpiCard, { backgroundColor: "#DBEAFE" }]}>
              <Text style={[styles.kpiVal, { color: "#1D4ED8" }]}>{accuracy}%</Text>
              <Text style={styles.kpiLbl}>Accuracy</Text>
            </View>
            <View style={[styles.kpiCard, { backgroundColor: "#DCFCE7" }]}>
              <Text style={[styles.kpiVal, { color: "#15803D" }]}>{testsDone}</Text>
              <Text style={styles.kpiLbl}>Tests Taken</Text>
            </View>
            <View style={[styles.kpiCard, { backgroundColor: "#EDE9FE" }]}>
              <Text style={[styles.kpiVal, { color: "#6D28D9" }]}>{avgScore}%</Text>
              <Text style={styles.kpiLbl}>Avg Score</Text>
            </View>
          </View>

          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Subject-Wise Progress</Text>
            {subjects.length === 0 ? (
              <Text style={{ color: PALETTE.slate, marginTop: 8, lineHeight: 20 }}>
                Abhi tak koi Mock Test complete nahi hua hai. Pehla Mock Test dete hi aapka real subject-wise graph aur accuracy yahan live dikhega.
              </Text>
            ) : (
              subjects.map((s, idx) => (
                <View key={idx} style={styles.profMenuRow}>
                  <Text style={[styles.profMenuTitle, { flex: 1 }]}>{s.subject_name || s.name || "Subject"}</Text>
                  <Text style={{ color: PALETTE.royalBright, fontWeight: "900" }}>{Math.round(Number(s.accuracy || s.score || 0))}%</Text>
                </View>
              ))
            )}
            <TouchableOpacity style={[styles.primaryBtn, { marginTop: 14 }]} onPress={() => setScreen("practice")}>
              <Text style={styles.primaryBtnText}>Take Mock Test Now →</Text>
            </TouchableOpacity>
          </View>
        </View>
      </ScrollView>
    );
  };

  // ── NATIVE AI TOPPER COACH (ZERO RAW JSON) ────────────────────────────────
  const renderCoach = () => {
    const tips: string[] = Array.isArray(coachData?.recommendations || coachData?.tips)
      ? (coachData?.recommendations || coachData?.tips).map((x: any) => (typeof x === "string" ? x : x.title || x.message || ""))
      : [
          "Roz kam se kam 1 subject ka 15-minute AI Teacher revision karein.",
          "Har week 2 CBT Mock Tests dekar Leaderboard me apna rank check karein.",
          "Weak topics ko My Notes me save karein aur exam se pehle revise karein.",
        ];
    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>AI Topper Coach</Text>
          <View style={{ width: 24 }} />
        </View>
        <View style={styles.bodyPad}>
          <View style={styles.plannerHeroCard}>
            <View style={{ flexDirection: "row", alignItems: "center" }}>
              <Image source={ICON_TOOL_COACH} style={{ width: 44, height: 44, marginRight: 12 }} resizeMode="contain" />
              <View style={{ flex: 1 }}>
                <Text style={styles.plannerHeroTitle}>Personal Topper Strategy</Text>
                <Text style={styles.plannerHeroSub}>{activeScopeSummary || "All-India Smart Preparation"}</Text>
              </View>
            </View>
          </View>
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Today's Action Steps</Text>
            {tips.filter(Boolean).map((tip, i) => (
              <View key={i} style={styles.coachTipRow}>
                <View style={styles.taskNumCircle}><Text style={styles.taskNumText}>{i + 1}</Text></View>
                <Text style={{ flex: 1, marginLeft: 10, color: PALETTE.ink, fontSize: 14, lineHeight: 20 }}>{tip}</Text>
              </View>
            ))}
            <TouchableOpacity style={[styles.primaryBtn, { marginTop: 14 }]} onPress={() => setScreen("ai")}>
              <Text style={styles.primaryBtnText}>Ask AI Coach Directly →</Text>
            </TouchableOpacity>
          </View>
        </View>
      </ScrollView>
    );
  };

  // ── NATIVE REFER & EARN (ZERO RAW JSON) ───────────────────────────────────
  const renderRefer = () => {
    const refCode = referralData?.referral_code || referralData?.code || `SV-${String(user?.id || "TOPPER").slice(0, 6).toUpperCase()}`;
    const invited = Number(referralData?.total_referrals ?? referralData?.invited_count ?? 0);
    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>Refer & Earn</Text>
          <View style={{ width: 24 }} />
        </View>
        <View style={styles.bodyPad}>
          <View style={[styles.plannerHeroCard, { backgroundColor: PALETTE.purple }]}>
            <View style={{ flexDirection: "row", alignItems: "center" }}>
              <Image source={ICON_TOOL_REFER} style={{ width: 46, height: 46, marginRight: 12 }} resizeMode="contain" />
              <View style={{ flex: 1 }}>
                <Text style={styles.plannerHeroTitle}>Invite Friends, Unlock Bonus AI Tickets!</Text>
                <Text style={styles.plannerHeroSub}>Apne dosto ko StudyVerse AI share karein</Text>
              </View>
            </View>
            <View style={styles.refCodeBox}>
              <Text style={{ color: "#E9D5FF", fontSize: 11, fontWeight: "700" }}>YOUR REFERRAL CODE</Text>
              <Text style={{ color: PALETTE.gold, fontSize: 22, fontWeight: "900", letterSpacing: 2, marginTop: 4 }}>{refCode}</Text>
            </View>
          </View>
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Referral Summary</Text>
            <View style={styles.profMenuRow}>
              <Text style={[styles.profMenuTitle, { flex: 1 }]}>Friends Joined</Text>
              <Text style={{ color: PALETTE.royalBright, fontWeight: "900", fontSize: 16 }}>{invited}</Text>
            </View>
            <View style={[styles.profMenuRow, { borderBottomWidth: 0 }]}>
              <Text style={[styles.profMenuTitle, { flex: 1 }]}>Reward Status</Text>
              <Text style={{ color: PALETTE.success, fontWeight: "800" }}>Active</Text>
            </View>
          </View>
        </View>
      </ScrollView>
    );
  };

  // ── VIP PRIVATE LIVE CLASS (₹2,999 SUBSCRIPTION GATE) ─────────────────────
  const renderLiveClass = () => {
    const unlocked = Boolean(mySub?.has_live_class) || Number(mySub?.price_inr || 0) >= 2999;
    const studentSubjects: string[] = Array.isArray((profile as any)?.subjects) && (profile as any).subjects.length > 0
      ? (profile as any).subjects
      : ["Mathematics", "Science / GS", "Hindi / English", "Current Affairs & PYQ"];

    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>VIP Private Live Class</Text>
          <View style={{ width: 24 }} />
        </View>

        <View style={styles.bodyPad}>
          {/* Top VIP Live Banner */}
          <View style={styles.liveHeroCard}>
            <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between" }}>
              <View style={styles.liveBadgePill}>
                <View style={styles.liveRedDot} />
                <Text style={styles.liveBadgeText}>{unlocked ? "VIP BATCH UNLOCKED" : "EXCLUSIVE PRIVATE BATCH"}</Text>
              </View>
              <Text style={{ color: PALETTE.gold, fontWeight: "900", fontSize: 18 }}>₹2,999</Text>
            </View>

            <View style={{ flexDirection: "row", alignItems: "center", marginTop: 14 }}>
              <Image source={ICON_TOOL_LIVE} style={{ width: 54, height: 54, marginRight: 14 }} resizeMode="contain" />
              <View style={{ flex: 1 }}>
                <Text style={styles.liveHeroTitle}>Exam-Focused Private Live Class</Text>
                <Text style={styles.liveHeroSub}>
                  Rozana ek-ek subject ki live class — sirf Exam me aane wale Most Important Questions & Answers padhaye jayenge!
                </Text>
              </View>
            </View>
          </View>

          {!unlocked ? (
            <>
              <View style={[styles.card, { marginTop: 14 }]}>
                <Text style={styles.secTitle}>Is ₹2,999 VIP Batch me Kya Milega?</Text>
                {[
                  "Daily 1-by-1 Subject Private Live Class (100% Exam-Oriented)",
                  "Sirf Exam me aane wale Most Important (VVI) Questions & Answers",
                  "Subscription ke baad hamari team aapse direct contact karke Private Live Class me join karayegi",
                  "120 Daily AI Teacher Tickets + Unlimited CBT Mock Tests & Class PDFs",
                ].map((pt, i) => (
                  <View key={i} style={styles.coachTipRow}>
                    <View style={[styles.taskNumCircle, { backgroundColor: "#DC2626" }]}>
                      <Text style={styles.taskNumText}>{i + 1}</Text>
                    </View>
                    <Text style={{ flex: 1, marginLeft: 10, color: PALETTE.ink, fontSize: 13.5, lineHeight: 20, fontWeight: "600" }}>{pt}</Text>
                  </View>
                ))}

                {!!orderNotice && <Text style={[styles.noticeText, { marginTop: 8 }]}>{orderNotice}</Text>}

                <TouchableOpacity
                  style={[styles.goldCta, { marginTop: 16, width: "100%", alignItems: "center" }]}
                  onPress={() => handleStartPlanPurchase("live-class-2999")}
                >
                  <Text style={styles.goldCtaText}>Unlock VIP Live Class — ₹2,999 →</Text>
                </TouchableOpacity>
                <Text style={{ textAlign: "center", color: PALETTE.muted, fontSize: 11, marginTop: 8 }}>
                  Instant activation • Secure Razorpay UPI / Card Payment
                </Text>
              </View>
            </>
          ) : (
            <>
              {/* Unlocked VIP Batch Details Card */}
              <View style={[styles.card, { marginTop: 14, borderWidth: 1.5, borderColor: "#16A34A" }]}>
                <Text style={[styles.secTitle, { color: "#15803D" }]}>Aapka VIP Live Class Slot Active Hai!</Text>
                <Text style={{ color: PALETTE.slate, marginTop: 6, lineHeight: 20 }}>
                  Hamari team aapki niche di gayi details par aapse direct contact karke aapko Private Live Class group/link me join karayegi.
                </Text>

                <View style={styles.liveDetailBox}>
                  <Text style={styles.liveDetailLine}>Student Name: <Text style={{ fontWeight: "900", color: PALETTE.ink }}>{displayName}</Text></Text>
                  <Text style={styles.liveDetailLine}>Email: <Text style={{ fontWeight: "800", color: PALETTE.ink }}>{user?.email || "-"}</Text></Text>
                  <Text style={styles.liveDetailLine}>Phone: <Text style={{ fontWeight: "800", color: PALETTE.ink }}>{(user as any)?.phone || "Add phone in Profile Edit"}</Text></Text>
                  <Text style={styles.liveDetailLine}>Target Exam: <Text style={{ fontWeight: "800", color: PALETTE.royalBright }}>{activeScopeSummary || "Selected Syllabus"}</Text></Text>
                  <Text style={styles.liveDetailLine}>Batch Status: <Text style={{ fontWeight: "900", color: "#15803D" }}>ACTIVE (₹2,999 VIP)</Text></Text>
                </View>

                {!(user as any)?.phone && (
                  <TouchableOpacity
                    style={[styles.primaryBtn, { marginTop: 12 }]}
                    onPress={() => {
                      setEditNameInput(user?.full_name || displayName || "");
                      setEditPhoneInput("");
                      setEditProfileMsg("");
                      setEditProfileOpen(true);
                    }}
                  >
                    <Text style={styles.primaryBtnText}>Add Mobile Number for Live Class Contact</Text>
                  </TouchableOpacity>
                )}
              </View>

              {/* Daily 1-by-1 Subject Schedule */}
              <View style={[styles.card, { marginTop: 14 }]}>
                <Text style={styles.secTitle}>Daily 1-by-1 Subject Live Schedule</Text>
                {studentSubjects.map((subj, idx) => (
                  <View key={subj} style={styles.profMenuRow}>
                    <View style={[styles.taskNumCircle, { backgroundColor: PALETTE.royalBright }]}>
                      <Text style={styles.taskNumText}>{idx + 1}</Text>
                    </View>
                    <View style={{ flex: 1, marginLeft: 12 }}>
                      <Text style={styles.profMenuTitle}>{subj}</Text>
                      <Text style={styles.profMenuSub}>Private VVI Exam Questions & Answer Session</Text>
                    </View>
                    <Text style={{ color: "#DC2626", fontWeight: "900", fontSize: 11 }}>LIVE</Text>
                  </View>
                ))}
              </View>
            </>
          )}
        </View>
      </ScrollView>
    );
  };

  // ── MONTHLY LIVE MEGA PRIZE TEST (1-DAY ADVANCE FORM GATE + LIVE CBT) ────
  const renderMonthlyLive = () => {
    const lt = mlData?.live_test;
    const isReg = Boolean(mlData?.is_registered);
    const canReg = Boolean(mlData?.can_register);
    const canJoin = Boolean(mlData?.can_join_live_test);
    const hasSubmitted = Boolean(mlData?.has_submitted);
    const regInfo = mlData?.registration;
    const myRes = mlData?.my_result;
    const lb: any[] = Array.isArray(mlData?.leaderboard) ? mlData.leaderboard : [];

    // Active Live CBT Exam View (ONLY reachable after registered student clicks Join Live Test)
    if (mlActiveQuestions.length > 0) {
      const q = mlActiveQuestions[mlCurrentIdx] || mlActiveQuestions[0];
      const qid = String(q?.id || `q_${mlCurrentIdx + 1}`);
      const opts = q?.options || {};
      const mins = Math.floor(mlSecondsLeft / 60);
      const secs = mlSecondsLeft % 60;
      const answeredCount = Object.keys(mlAnswers).length;

      return (
        <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
          <View style={styles.subHeader}>
            <Text style={styles.subHeaderTitle}>Live Exam • Q {mlCurrentIdx + 1}/{mlActiveQuestions.length}</Text>
            <View style={{ backgroundColor: "#DC2626", paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12 }}>
              <Text style={{ color: "#FFF", fontWeight: "900", fontSize: 12 }}>
                {String(mins).padStart(2, "0")}:{String(secs).padStart(2, "0")}
              </Text>
            </View>
          </View>
          <View style={styles.bodyPad}>
            <View style={styles.card}>
              <Text style={{ color: PALETTE.royalBright, fontWeight: "800", fontSize: 11 }}>
                {q?.subject || "Monthly Live Exam"} • Answered: {answeredCount}/{mlActiveQuestions.length}
              </Text>
              <Text style={{ color: PALETTE.ink, fontSize: 16, fontWeight: "800", marginTop: 8, lineHeight: 24 }}>
                Q{mlCurrentIdx + 1}. {q?.question}
              </Text>
              {["A", "B", "C", "D"].map((optKey) => {
                const label = opts[optKey];
                if (!label) return null;
                const picked = mlAnswers[qid] === optKey;
                return (
                  <TouchableOpacity
                    key={optKey}
                    style={[
                      styles.menuRow,
                      {
                        marginTop: 10,
                        borderRadius: 12,
                        borderWidth: 1.5,
                        borderColor: picked ? PALETTE.royalBright : "#E2E8F0",
                        backgroundColor: picked ? "#EFF6FF" : "#FFFFFF",
                        paddingHorizontal: 12,
                      },
                    ]}
                    onPress={() => setMlAnswers((prev) => ({ ...prev, [qid]: optKey }))}
                  >
                    <Text style={{ fontWeight: "900", color: picked ? PALETTE.royalBright : PALETTE.slate, marginRight: 10 }}>
                      {optKey}.
                    </Text>
                    <Text style={{ flex: 1, color: PALETTE.ink, fontWeight: picked ? "800" : "600", fontSize: 14 }}>{label}</Text>
                  </TouchableOpacity>
                );
              })}

              <View style={{ flexDirection: "row", marginTop: 18 }}>
                <TouchableOpacity
                  style={[styles.whiteOutlineBtn, { flex: 1, marginRight: 8, opacity: mlCurrentIdx === 0 ? 0.5 : 1 }]}
                  disabled={mlCurrentIdx === 0}
                  onPress={() => setMlCurrentIdx((i) => Math.max(0, i - 1))}
                >
                  <Text style={{ color: PALETTE.slate, fontWeight: "800" }}>← Prev</Text>
                </TouchableOpacity>
                {mlCurrentIdx < mlActiveQuestions.length - 1 ? (
                  <TouchableOpacity
                    style={[styles.primaryBtn, { flex: 1 }]}
                    onPress={() => setMlCurrentIdx((i) => Math.min(mlActiveQuestions.length - 1, i + 1))}
                  >
                    <Text style={styles.primaryBtnText}>Next →</Text>
                  </TouchableOpacity>
                ) : (
                  <TouchableOpacity
                    style={[styles.goldCta, { flex: 1, alignItems: "center" }]}
                    disabled={mlSubmitting}
                    onPress={handleMonthlyLiveSubmit}
                  >
                    <Text style={styles.goldCtaText}>{mlSubmitting ? "Submitting..." : "Submit Live Test →"}</Text>
                  </TouchableOpacity>
                )}
              </View>
            </View>
          </View>
        </ScrollView>
      );
    }

    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>Monthly Live Prize Test</Text>
          <TouchableOpacity
            onPress={() => {
              setMlLoading(true);
              mobileApi.monthlyLiveCurrent().then((r) => {
                setMlLoading(false);
                if (r.success && r.data) setMlData(r.data);
              });
            }}
          >
            <Text style={{ color: PALETTE.gold, fontWeight: "900", fontSize: 12 }}>Refresh</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.bodyPad}>
          {mlLoading && !mlData ? (
            <ActivityIndicator size="large" color={PALETTE.royalBright} style={{ marginTop: 40 }} />
          ) : (
            <>
              {/* Top Cash Prize Podium Hero */}
              <View style={[styles.liveHeroCard, { backgroundColor: "#1E1B4B" }]}>
                <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between" }}>
                  <View style={[styles.liveBadgePill, { backgroundColor: canJoin ? "#16A34A" : "#DC2626" }]}>
                    <View style={styles.liveRedDot} />
                    <Text style={styles.liveBadgeText}>{canJoin ? "EXAM IS LIVE NOW" : "MONTHLY MEGA PRIZE TEST"}</Text>
                  </View>
                  <Text style={{ color: "#CBD5E1", fontSize: 11, fontWeight: "800" }}>
                    {lt?.total_registered ?? 0} Registered
                  </Text>
                </View>

                <Text style={[styles.liveHeroTitle, { marginTop: 10 }]}>
                  {lt?.title || "Monthly All-India Live Mega Prize Test"}
                </Text>

                {/* 3 Cash Prize Boxes */}
                <View style={{ flexDirection: "row", marginTop: 12 }}>
                  <View style={{ flex: 1, backgroundColor: "rgba(250,204,21,0.18)", borderRadius: 10, padding: 8, marginRight: 6, alignItems: "center", borderWidth: 1, borderColor: "#FACC15" }}>
                    <Text style={{ color: "#FDE047", fontSize: 10, fontWeight: "800" }}>RANK 1</Text>
                    <Text style={{ color: "#FFF", fontSize: 15, fontWeight: "900" }}>₹{Math.round(Number(lt?.prize_rank_1_inr || 50000))}</Text>
                  </View>
                  <View style={{ flex: 1, backgroundColor: "rgba(255,255,255,0.12)", borderRadius: 10, padding: 8, marginRight: 6, alignItems: "center" }}>
                    <Text style={{ color: "#E2E8F0", fontSize: 10, fontWeight: "800" }}>RANK 2</Text>
                    <Text style={{ color: "#FFF", fontSize: 15, fontWeight: "900" }}>₹{Math.round(Number(lt?.prize_rank_2_inr || 25000))}</Text>
                  </View>
                  <View style={{ flex: 1, backgroundColor: "rgba(251,146,60,0.18)", borderRadius: 10, padding: 8, alignItems: "center" }}>
                    <Text style={{ color: "#FDBA74", fontSize: 10, fontWeight: "800" }}>RANK 3</Text>
                    <Text style={{ color: "#FFF", fontSize: 15, fontWeight: "900" }}>₹{Math.round(Number(lt?.prize_rank_3_inr || 10000))}</Text>
                  </View>
                </View>

                <Text style={{ color: "#CBD5E1", fontSize: 11.5, marginTop: 10 }}>
                  Form Cutoff (1 Day Before): {formatNiceDateTime(lt?.registration_closes_at)}
                </Text>
                <Text style={{ color: "#FDE68A", fontSize: 11.5, marginTop: 2, fontWeight: "700" }}>
                  Live Exam Start: {formatNiceDateTime(lt?.exam_starts_at)} • {lt?.duration_minutes || 20} Min
                </Text>
              </View>

              {!!mlData?.phase_message && (
                <View style={[styles.card, { marginTop: 12, backgroundColor: "#EFF6FF", borderColor: "#93C5FD", borderWidth: 1 }]}>
                  <Text style={{ color: "#1E3A8A", fontWeight: "700", fontSize: 13, lineHeight: 19 }}>{mlData.phase_message}</Text>
                </View>
              )}

              {!!mlMsg && <Text style={[styles.noticeText, { marginTop: 8 }]}>{mlMsg}</Text>}

              {/* GATE 1: NOT REGISTERED & FORM OPEN -> SHOW 1-DAY ADVANCE REGISTRATION FORM (NO JOIN BUTTON!) */}
              {!isReg && canReg && (
                <View style={[styles.card, { marginTop: 14 }]}>
                  <Text style={styles.secTitle}>1-Day Advance Exam Registration Form</Text>
                  <Text style={{ color: PALETTE.slate, fontSize: 12, marginTop: 4, marginBottom: 10 }}>
                    Exam se kam se kam 1 din pehle ye form bharna zaroori hai. Jo form bharega sirf usi ko Live Test join karne ka option dikhega.
                  </Text>
                  <TextInput style={styles.input} placeholder="Student Full Name" value={mlRegName} onChangeText={setMlRegName} />
                  <TextInput style={styles.input} placeholder="10-Digit Mobile Number" keyboardType="phone-pad" maxLength={10} value={mlRegPhone} onChangeText={setMlRegPhone} />
                  <TextInput style={styles.input} placeholder="Target Exam (e.g. BPSC, Bihar Board, SSC, Railway)" value={mlRegExam} onChangeText={setMlRegExam} />
                  <TextInput style={styles.input} placeholder="District & State (e.g. Motihari, Bihar)" value={mlRegDistrict} onChangeText={setMlRegDistrict} />
                  <TouchableOpacity
                    style={[styles.goldCta, { marginTop: 8, width: "100%", alignItems: "center" }]}
                    disabled={mlSubmitting}
                    onPress={handleMonthlyLiveRegister}
                  >
                    <Text style={styles.goldCtaText}>{mlSubmitting ? "Submitting Form..." : "Submit Registration Form & Get Admit Card →"}</Text>
                  </TouchableOpacity>
                </View>
              )}

              {/* GATE 2: NOT REGISTERED & FORM CLOSED -> STRICTLY BLOCKED (NO JOIN BUTTON!) */}
              {!isReg && !canReg && (
                <View style={[styles.card, { marginTop: 14, borderColor: "#EF4444", borderWidth: 1.5, backgroundColor: "#FEF2F2" }]}>
                  <Text style={[styles.secTitle, { color: "#B91C1C" }]}>Registration Closed — Live Test Locked</Text>
                  <Text style={{ color: "#7F1D1D", marginTop: 6, lineHeight: 20 }}>
                    Aapne 1 din pehle Exam Registration Form nahi bhara tha, isliye is mahine ka Join Live Test option locked hai. Agle mahine ke Monthly Live Test me samay se pehle form zaroor bharein!
                  </Text>
                </View>
              )}

              {/* GATE 3: REGISTERED STUDENT -> DIGITAL ADMIT CARD + JOIN LIVE TEST BUTTON (ONLY FOR REGISTERED!) */}
              {isReg && regInfo && (
                <View style={[styles.card, { marginTop: 14, borderColor: "#16A34A", borderWidth: 1.5 }]}>
                  <Text style={[styles.secTitle, { color: "#15803D" }]}>Verified Digital Admit Card</Text>
                  <View style={styles.liveDetailBox}>
                    <Text style={styles.liveDetailLine}>Admit Card No: <Text style={{ fontWeight: "900", color: PALETTE.royalBright }}>{regInfo.admit_card_no}</Text></Text>
                    <Text style={styles.liveDetailLine}>Student Name: <Text style={{ fontWeight: "900", color: PALETTE.ink }}>{regInfo.full_name}</Text></Text>
                    <Text style={styles.liveDetailLine}>Mobile: <Text style={{ fontWeight: "800", color: PALETTE.ink }}>{regInfo.phone}</Text></Text>
                    <Text style={styles.liveDetailLine}>Target Exam: <Text style={{ fontWeight: "800", color: PALETTE.ink }}>{regInfo.target_exam}</Text></Text>
                  </View>

                  {canJoin && !hasSubmitted && (
                    <TouchableOpacity
                      style={[styles.goldCta, { marginTop: 14, width: "100%", alignItems: "center", backgroundColor: "#16A34A" }]}
                      disabled={mlSubmitting}
                      onPress={handleMonthlyLiveJoin}
                    >
                      <Text style={[styles.goldCtaText, { color: "#FFFFFF" }]}>
                        {mlSubmitting ? "Starting Live Exam..." : "JOIN LIVE TEST NOW →"}
                      </Text>
                    </TouchableOpacity>
                  )}

                  {!canJoin && !hasSubmitted && (
                    <View style={{ backgroundColor: "#FEF3C7", padding: 10, borderRadius: 10, marginTop: 12 }}>
                      <Text style={{ color: "#92400E", fontWeight: "800", fontSize: 12 }}>
                        Exam start hote hi ({formatNiceDateTime(lt?.exam_starts_at)}) yahi par "JOIN LIVE TEST NOW" button active ho jayega.
                      </Text>
                    </View>
                  )}
                </View>
              )}

              {/* SUBMITTED SCORECARD */}
              {hasSubmitted && myRes && (
                <View style={[styles.card, { marginTop: 14, backgroundColor: "#ECFDF5", borderColor: "#10B981", borderWidth: 1.5 }]}>
                  <Text style={[styles.secTitle, { color: "#065F46" }]}>Your Monthly Live Test Scorecard</Text>
                  <View style={{ flexDirection: "row", justifyContent: "space-between", marginTop: 10 }}>
                    <Text style={{ fontWeight: "900", fontSize: 18, color: "#047857" }}>Score: {myRes.score} / {myRes.max_score}</Text>
                    <Text style={{ fontWeight: "900", fontSize: 18, color: PALETTE.royalBright }}>Rank #{myRes.rank || "-"}</Text>
                  </View>
                  <Text style={{ color: "#065F46", fontSize: 12.5, marginTop: 4 }}>
                    Accuracy: {myRes.percentage}% • Correct: {myRes.correct_count} • Wrong: {myRes.wrong_count} • Time: {myRes.time_taken_seconds}s
                  </Text>
                </View>
              )}

              {/* LIVE MONTHLY PRIZE WINNERS LEADERBOARD */}
              <View style={[styles.card, { marginTop: 14 }]}>
                <Text style={styles.secTitle}>Live Monthly Prize Leaderboard</Text>
                {lb.length === 0 ? (
                  <Text style={{ color: PALETTE.slate, marginTop: 6, lineHeight: 20 }}>
                    Jaise hi registered students Live Test submit karenge, Top 3 Cash Prize Winners (₹50,000 / ₹25,000 / ₹10,000) yahan live dikhenge!
                  </Text>
                ) : (
                  lb.map((row) => (
                    <View key={`${row.rank}_${row.admit_card_no}`} style={styles.profMenuRow}>
                      <View style={[styles.taskNumCircle, { backgroundColor: row.rank === 1 ? "#EAB308" : row.rank === 2 ? "#64748B" : row.rank === 3 ? "#EA580C" : PALETTE.royalBright }]}>
                        <Text style={styles.taskNumText}>{row.rank}</Text>
                      </View>
                      <View style={{ flex: 1, marginLeft: 10 }}>
                        <Text style={styles.profMenuTitle}>{row.student_name}{row.is_me ? " (You)" : ""}</Text>
                        <Text style={styles.profMenuSub}>{row.admit_card_no} • {row.score}/{row.max_score} ({row.percentage}%)</Text>
                      </View>
                      {Number(row.prize_inr || 0) > 0 && (
                        <Text style={{ color: "#15803D", fontWeight: "900", fontSize: 12 }}>₹{Math.round(Number(row.prize_inr))}</Text>
                      )}
                    </View>
                  ))
                )}
              </View>
            </>
          )}
        </View>
      </ScrollView>
    );
  };

  // ── 100% TOPPER / SELECTION FEE-BACK GUARANTEE ────────────────────────────
  const renderFeeRefund = () => {
    const paidInr = Number(feeRefundData?.total_paid_inr || 0);
    const mocksDone = Number(feeRefundData?.mock_tests_completed || 0);
    const minMocks = Number(feeRefundData?.min_mock_tests_required || 15);
    const progPct = Number(feeRefundData?.progress_percent || 0);
    const myClaims: any[] = Array.isArray(feeRefundData?.my_claims) ? feeRefundData.my_claims : [];
    const hallOfFame: any[] = Array.isArray(feeRefundData?.hall_of_fame) ? feeRefundData.hall_of_fame : [];
    const rules: string[] = Array.isArray(feeRefundData?.rules) && feeRefundData.rules.length > 0
      ? feeRefundData.rules
      : [
          "Competitive Exams: Final Merit List / Selection par 100% paid subscription fees refund.",
          "Board Exams (Class 10/12): 90%+ marks ya State/District Topper par 100% fees refund.",
          "Minimum 15 CBT Mock Tests complete + Official Roll Number Admin verification zaroori hai.",
        ];

    return (
      <ScrollView style={{ flex: 1, backgroundColor: PALETTE.bg }} contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>100% Fee-Back Guarantee</Text>
          <View style={{ width: 24 }} />
        </View>

        <View style={styles.bodyPad}>
          {/* Hero Guarantee Card */}
          <View style={[styles.liveHeroCard, { backgroundColor: PALETTE.royalDeep }]}>
            <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between" }}>
              <View style={[styles.liveBadgePill, { backgroundColor: "#16A34A" }]}>
                <Text style={styles.liveBadgeText}>ZERO-RISK STUDY GUARANTEE</Text>
              </View>
              <Text style={{ color: PALETTE.gold, fontWeight: "900", fontSize: 16 }}>100% REFUND</Text>
            </View>
            <View style={{ flexDirection: "row", alignItems: "center", marginTop: 12 }}>
              <Image source={ICON_UI_CROWN} style={{ width: 48, height: 48, marginRight: 12 }} resizeMode="contain" />
              <View style={{ flex: 1 }}>
                <Text style={styles.liveHeroTitle}>Exam Nikalo Ya Top Karo — Poori Fees Wapas!</Text>
                <Text style={styles.liveHeroSub}>
                  Aapne STUDYVERSE AI subscription me jitna bhi paisa lagaya hai, selection/topper verify hote hi seedha aapke UPI me 100% refund!
                </Text>
              </View>
            </View>
          </View>

          {/* Live Eligibility & Refundable Amount Tracker */}
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Aapka Live Fee-Back Meter</Text>
            <View style={{ flexDirection: "row", justifyContent: "space-between", marginTop: 10 }}>
              <View style={{ flex: 1, backgroundColor: "#ECFDF5", padding: 12, borderRadius: 12, marginRight: 8 }}>
                <Text style={{ color: "#065F46", fontSize: 11, fontWeight: "800" }}>VERIFIED PAID FEES</Text>
                <Text style={{ color: "#047857", fontSize: 22, fontWeight: "900", marginTop: 2 }}>₹{paidInr}</Text>
              </View>
              <View style={{ flex: 1, backgroundColor: "#EFF6FF", padding: 12, borderRadius: 12 }}>
                <Text style={{ color: "#1E40AF", fontSize: 11, fontWeight: "800" }}>MOCK TEST PROGRESS</Text>
                <Text style={{ color: "#1D4ED8", fontSize: 22, fontWeight: "900", marginTop: 2 }}>{mocksDone} / {minMocks}</Text>
              </View>
            </View>
            <View style={{ height: 8, backgroundColor: "#E2E8F0", borderRadius: 6, marginTop: 12, overflow: "hidden" }}>
              <View style={{ width: `${Math.max(4, progPct)}%`, height: 8, backgroundColor: "#16A34A", borderRadius: 6 }} />
            </View>
            <View style={{ flexDirection: "row", marginTop: 12 }}>
              <TouchableOpacity
                style={[styles.goldCta, { flex: 1, alignItems: "center", marginRight: 8 }]}
                onPress={handleShareSelectionPledge}
              >
                <Text style={styles.goldCtaText}>Share Pledge</Text>
              </TouchableOpacity>
              {paidInr <= 0 && (
                <TouchableOpacity
                  style={[styles.primaryBtn, { flex: 1, alignItems: "center" }]}
                  onPress={() => setScreen("subscription")}
                >
                  <Text style={styles.primaryBtnText}>Unlock Plan</Text>
                </TouchableOpacity>
              )}
            </View>
          </View>

          {/* Transparent Rules */}
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Simple & Transparent Rules (T&C)</Text>
            {rules.map((rl, idx) => (
              <View key={idx} style={styles.coachTipRow}>
                <View style={[styles.taskNumCircle, { backgroundColor: PALETTE.royalBright }]}>
                  <Text style={styles.taskNumText}>{idx + 1}</Text>
                </View>
                <Text style={{ flex: 1, marginLeft: 10, color: PALETTE.ink, fontSize: 13, lineHeight: 19, fontWeight: "600" }}>{rl}</Text>
              </View>
            ))}
          </View>

          {/* Claim Fee Refund Form */}
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Result Aa Gaya? Claim 100% Fee Refund</Text>
            <View style={{ flexDirection: "row", marginTop: 10, marginBottom: 10 }}>
              <TouchableOpacity
                style={[styles.pillBtn, refundExamType === "competitive" && styles.pillBtnActive, { marginRight: 8 }]}
                onPress={() => setRefundExamType("competitive")}
              >
                <Text style={[styles.pillText, refundExamType === "competitive" && styles.pillTextActive]}>Competitive Exam</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.pillBtn, refundExamType === "board" && styles.pillBtnActive]}
                onPress={() => setRefundExamType("board")}
              >
                <Text style={[styles.pillText, refundExamType === "board" && styles.pillTextActive]}>Board (90%+)</Text>
              </TouchableOpacity>
            </View>

            <TextInput style={styles.input} placeholder="Exam Name (e.g. BPSC, Bihar Board Class 10, SSC CGL)" value={refundExamName} onChangeText={setRefundExamName} />
            <TextInput style={styles.input} placeholder="Official Roll Number" value={refundRollNo} onChangeText={setRefundRollNo} />
            <TextInput style={styles.input} placeholder="Rank / Percentage (e.g. Selected Rank 42 ya 94.4%)" value={refundScoreRank} onChangeText={setRefundScoreRank} />
            <TextInput style={styles.input} placeholder="Your UPI ID for Refund (e.g. name@ybl)" value={refundUpi} onChangeText={setRefundUpi} autoCapitalize="none" />
            <TextInput style={styles.input} placeholder="Admit Card / Marksheet Drive Link (Optional)" value={refundProofUrl} onChangeText={setRefundProofUrl} autoCapitalize="none" />
            <TextInput style={styles.input} placeholder="Apna Success Message (Toppers Wall ke liye)" value={refundQuote} onChangeText={setRefundQuote} />

            {!!refundMsg && <Text style={[styles.noticeText, { marginBottom: 8 }]}>{refundMsg}</Text>}

            <TouchableOpacity
              style={[styles.primaryBtn, { marginTop: 6 }]}
              onPress={handleSubmitFeeRefund}
              disabled={refundSubmitting}
            >
              <Text style={styles.primaryBtnText}>{refundSubmitting ? "Submitting Claim..." : "Submit 100% Fee Refund Claim →"}</Text>
            </TouchableOpacity>
          </View>

          {/* My Submitted Claims */}
          {myClaims.length > 0 && (
            <View style={[styles.card, { marginTop: 14 }]}>
              <Text style={styles.secTitle}>My Refund Claims</Text>
              {myClaims.map((c) => (
                <View key={c.id} style={styles.menuRow}>
                  <View style={{ flex: 1 }}>
                    <Text style={styles.menuRowText}>{c.exam_name} ({c.score_or_rank})</Text>
                    <Text style={{ color: PALETTE.muted, fontSize: 11 }}>
                      Roll: {c.roll_number} • ₹{c.calculated_refund_inr}{c.payout_utr ? ` • UTR: ${c.payout_utr}` : ""}
                    </Text>
                  </View>
                  <Text style={{ color: c.status === "paid" || c.status === "approved" ? PALETTE.success : PALETTE.royalBright, fontWeight: "900", fontSize: 12 }}>
                    {String(c.status || "pending").toUpperCase()}
                  </Text>
                </View>
              ))}
            </View>
          )}

          {/* Real Verified Hall of Fame (Zero Fake Data) */}
          <View style={[styles.card, { marginTop: 14 }]}>
            <Text style={styles.secTitle}>Verified Fee-Back Winners (Hall of Fame)</Text>
            {hallOfFame.length === 0 ? (
              <Text style={{ color: PALETTE.slate, marginTop: 6, lineHeight: 20 }}>
                Abhi naya batch chal raha hai — STUDYVERSE AI ke pehle Verified Topper baniye aur apni 100% fees wapas le jaiye!
              </Text>
            ) : (
              hallOfFame.map((w) => (
                <View key={w.id} style={styles.profMenuRow}>
                  <View style={{ flex: 1 }}>
                    <Text style={styles.profMenuTitle}>{w.student_name} • {w.exam_name}</Text>
                    <Text style={styles.profMenuSub}>{w.score_or_rank}{w.quote ? ` — "${w.quote}"` : ""}</Text>
                  </View>
                  <Text style={{ color: PALETTE.success, fontWeight: "900" }}>₹{w.refunded_inr} Refunded</Text>
                </View>
              ))
            )}
          </View>
        </View>
      </ScrollView>
    );
  };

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

        <TouchableOpacity
          style={[styles.card, { backgroundColor: "#FFFBEB", borderColor: "#F59E0B", borderWidth: 1.5 }]}
          onPress={() => setScreen("fee_refund")}
        >
          <View style={{ flexDirection: "row", alignItems: "center" }}>
            <Image source={ICON_UI_CROWN} style={{ width: 28, height: 28, marginRight: 10 }} resizeMode="contain" />
            <View style={{ flex: 1 }}>
              <Text style={{ color: "#92400E", fontWeight: "900", fontSize: 13 }}>100% FEE-BACK GUARANTEE (T&C)</Text>
              <Text style={{ color: "#78350F", fontSize: 12, marginTop: 2 }}>
                Exam nikalne ya Board me 90%+ aane par poori paid fees wapas! Tap karke rules dekhein ›
              </Text>
            </View>
          </View>
        </TouchableOpacity>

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
              onPress={() => handleStartPlanPurchase(p.slug)}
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

  const renderOfflineVault = () => {
    const filtered = offlineFilter === "all"
      ? offlineItems
      : offlineItems.filter((it) => it.item_type === offlineFilter);
    return (
      <ScrollView
        style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }}
        contentContainerStyle={{ paddingBottom: 100 }}
      >
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>Offline Revision Vault</Text>
          <TouchableOpacity onPress={toggleDarkMode}>
            <Text style={{ color: PALETTE.gold, fontWeight: "900", fontSize: 12 }}>{darkMode ? "LIGHT" : "DARK"}</Text>
          </TouchableOpacity>
        </View>
        <View style={styles.bodyPad}>
          <View style={[styles.card, { backgroundColor: darkMode ? "#131C31" : "#FFFFFF", borderColor: darkMode ? "#1E293B" : PALETTE.border }]}>
            <Text style={[styles.secTitle, darkMode && { color: "#F1F5F9" }]}>Quick Offline Note Save Karein</Text>
            <Text style={{ color: darkMode ? "#94A3B8" : PALETTE.muted, fontSize: 12, marginTop: 2, marginBottom: 8 }}>
              Phone me locally save hota hai — gaav ya slow internet me bhi bina buffer ke padhein.
            </Text>
            <TextInput
              style={[styles.input, darkMode && { backgroundColor: "#0F172A", color: "#F1F5F9", borderColor: "#334155" }]}
              placeholder="Title (e.g. Bihar GK Important Dates)"
              placeholderTextColor={PALETTE.muted}
              value={offlineNoteTitle}
              onChangeText={setOfflineNoteTitle}
            />
            <TextInput
              style={[styles.input, { minHeight: 68, textAlignVertical: "top" }, darkMode && { backgroundColor: "#0F172A", color: "#F1F5F9", borderColor: "#334155" }]}
              placeholder="Short notes ya important formula likhein..."
              placeholderTextColor={PALETTE.muted}
              multiline
              value={offlineNoteBody}
              onChangeText={setOfflineNoteBody}
            />
            {!!offlineMsg && <Text style={{ color: PALETTE.success, fontSize: 12, marginBottom: 6 }}>{offlineMsg}</Text>}
            <TouchableOpacity
              style={styles.primaryBtn}
              onPress={async () => {
                if (!offlineNoteTitle.trim() || !offlineNoteBody.trim()) {
                  setOfflineMsg("Title aur note dono likhein.");
                  return;
                }
                await saveToOfflineVault({
                  item_type: "note",
                  title: offlineNoteTitle.trim(),
                  content_text: offlineNoteBody.trim(),
                });
                setOfflineNoteTitle("");
                setOfflineNoteBody("");
                setOfflineMsg("Saved! Ab ye bina internet ke bhi khulega.");
              }}
            >
              <Text style={styles.primaryBtnText}>Save for Offline Study</Text>
            </TouchableOpacity>
          </View>

          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginVertical: 10 }}>
            {[
              { id: "all", label: "All Saved" },
              { id: "doubt", label: "Photo / AI Doubts" },
              { id: "note", label: "My Notes" },
              { id: "wrong_mcq", label: "Wrong MCQs" },
            ].map((f) => (
              <TouchableOpacity
                key={f.id}
                style={[styles.pillBtn, offlineFilter === f.id && styles.pillBtnActive, { marginRight: 8 }]}
                onPress={() => setOfflineFilter(f.id)}
              >
                <Text style={{ color: offlineFilter === f.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>
                  {f.label}
                </Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          {filtered.length === 0 ? (
            <View style={[styles.card, darkMode && { backgroundColor: "#131C31", borderColor: "#1E293B" }]}>
              <Text style={{ color: darkMode ? "#94A3B8" : PALETTE.muted, fontSize: 13 }}>
                Abhi koi offline item saved nahi hai. Upar note save karein ya AI Teacher me "Save to Offline Vault" dabayein.
              </Text>
            </View>
          ) : (
            filtered.map((it) => (
              <View
                key={String(it.id)}
                style={[styles.card, { marginBottom: 10, backgroundColor: darkMode ? "#131C31" : "#FFFFFF", borderColor: darkMode ? "#1E293B" : PALETTE.border }]}
              >
                <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
                  <Text style={{ fontWeight: "900", fontSize: 14, color: darkMode ? "#F1F5F9" : PALETTE.royalDeep, flex: 1 }}>
                    {it.title}
                  </Text>
                  <Text style={{ fontSize: 11, fontWeight: "800", color: it.is_mastered ? PALETTE.success : PALETTE.purple }}>
                    {it.is_mastered ? "MASTERED" : String(it.item_type || "note").toUpperCase()}
                  </Text>
                </View>
                <Text style={{ color: darkMode ? "#CBD5E1" : PALETTE.ink, fontSize: 13, marginTop: 6, lineHeight: 19 }}>
                  {it.content_text}
                </Text>
                <View style={{ flexDirection: "row", marginTop: 10 }}>
                  <TouchableOpacity
                    style={[styles.pillBtn, { marginRight: 8 }]}
                    onPress={async () => {
                      const updated = offlineItems.map((x) => x.id === it.id ? { ...x, is_mastered: !x.is_mastered } : x);
                      await persistOfflineLocal(updated);
                      if (!String(it.id).startsWith("local-")) {
                        void mobileApi.offlineVaultToggleMastered(String(it.id));
                      }
                    }}
                  >
                    <Text style={{ fontSize: 11.5, fontWeight: "800", color: PALETTE.royalDeep }}>
                      {it.is_mastered ? "Unmark" : "Mark Revised"}
                    </Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={[styles.pillBtn, { backgroundColor: "#FEE2E2" }]}
                    onPress={async () => {
                      const remaining = offlineItems.filter((x) => x.id !== it.id);
                      await persistOfflineLocal(remaining);
                      if (!String(it.id).startsWith("local-")) {
                        void mobileApi.offlineVaultDelete(String(it.id));
                      }
                    }}
                  >
                    <Text style={{ fontSize: 11.5, fontWeight: "800", color: "#DC2626" }}>Delete</Text>
                  </TouchableOpacity>
                </View>
              </View>
            ))
          )}
        </View>
      </ScrollView>
    );
  };

  const renderSupport = () => (
    <ScrollView
      style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }}
      contentContainerStyle={{ paddingBottom: 100 }}
    >
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>1-Tap Direct Support</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={[styles.card, { backgroundColor: "#DCFCE7", borderColor: "#86EFAC" }]}>
          <Text style={{ fontWeight: "900", fontSize: 15, color: "#14532D" }}>Seedha WhatsApp Support (Fastest)</Text>
          <Text style={{ color: "#166534", fontSize: 12.5, marginTop: 4, marginBottom: 10 }}>
            {supportCfg?.response_sla || "Payment, plan ya live test problem par turant team se baat karein."} ({supportCfg?.support_hours || "9 AM - 9 PM IST"})
          </Text>
          <TouchableOpacity
            style={[styles.primaryBtn, { backgroundColor: "#16A34A" }]}
            onPress={() => {
              const url = supportCfg?.whatsapp_url || "https://wa.me/919876543210?text=Namaste%20STUDYVERSE%20AI%20Support";
              Linking.openURL(url).catch(() => ToastAndroid.show("WhatsApp open nahi ho saka.", ToastAndroid.SHORT));
            }}
          >
            <Text style={styles.primaryBtnText}>Chat on WhatsApp Now →</Text>
          </TouchableOpacity>
        </View>

        <View style={[styles.card, { marginTop: 12, backgroundColor: darkMode ? "#131C31" : "#FFFFFF", borderColor: darkMode ? "#1E293B" : PALETTE.border }]}>
          <Text style={[styles.secTitle, darkMode && { color: "#F1F5F9" }]}>In-App Helpdesk Ticket</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginVertical: 8 }}>
            {[
              { code: "payment", label: "Payment / UPI" },
              { code: "plan", label: "Plan / Live Class" },
              { code: "exam_form", label: "Live Test Form" },
              { code: "bug", label: "App Bug" },
              { code: "other", label: "Other" },
            ].map((c) => (
              <TouchableOpacity
                key={c.code}
                style={[styles.pillBtn, supportCat === c.code && styles.pillBtnActive, { marginRight: 8 }]}
                onPress={() => setSupportCat(c.code)}
              >
                <Text style={{ color: supportCat === c.code ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>{c.label}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
          <TextInput
            style={[styles.input, darkMode && { backgroundColor: "#0F172A", color: "#F1F5F9", borderColor: "#334155" }]}
            placeholder="Subject (e.g. Pro 499 plan verification)"
            placeholderTextColor={PALETTE.muted}
            value={supportSubject}
            onChangeText={setSupportSubject}
          />
          <TextInput
            style={[styles.input, { minHeight: 72, textAlignVertical: "top" }, darkMode && { backgroundColor: "#0F172A", color: "#F1F5F9", borderColor: "#334155" }]}
            placeholder="Apni problem detail me likhein..."
            placeholderTextColor={PALETTE.muted}
            multiline
            value={supportMessage}
            onChangeText={setSupportMessage}
          />
          {!!supportNotice && <Text style={{ color: PALETTE.royalBright, fontSize: 12, marginBottom: 8, fontWeight: "700" }}>{supportNotice}</Text>}
          <TouchableOpacity
            style={styles.primaryBtn}
            disabled={supportBusy}
            onPress={async () => {
              if (!supportSubject.trim() || !supportMessage.trim()) {
                setSupportNotice("Subject aur message dono likhna zaroori hai.");
                return;
              }
              setSupportBusy(true);
              const r = await mobileApi.supportCreateTicket({
                category: supportCat,
                subject: supportSubject.trim(),
                message: supportMessage.trim(),
              });
              setSupportBusy(false);
              if (r.success && r.data?.ticket) {
                setSupportTickets((prev) => [r.data.ticket, ...prev]);
                setSupportSubject("");
                setSupportMessage("");
                setSupportNotice("Ticket submit ho gaya! Admin ka reply yahan dikhega.");
              } else {
                setSupportNotice(r.error?.message || "Ticket submit nahi ho saka.");
              }
            }}
          >
            <Text style={styles.primaryBtnText}>{supportBusy ? "Submitting..." : "Submit Support Ticket"}</Text>
          </TouchableOpacity>
        </View>

        <View style={[styles.card, { marginTop: 12, backgroundColor: darkMode ? "#131C31" : "#FFFFFF", borderColor: darkMode ? "#1E293B" : PALETTE.border }]}>
          <Text style={[styles.secTitle, darkMode && { color: "#F1F5F9" }]}>Mere Support Tickets ({supportTickets.length})</Text>
          {supportTickets.length === 0 ? (
            <Text style={{ color: darkMode ? "#94A3B8" : PALETTE.muted, fontSize: 12.5, marginTop: 6 }}>
              Abhi koi support ticket nahi hai.
            </Text>
          ) : (
            supportTickets.map((t) => (
              <View key={String(t.id)} style={{ borderTopWidth: 1, borderTopColor: darkMode ? "#1E293B" : "#E2E8F0", paddingTop: 10, marginTop: 10 }}>
                <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
                  <Text style={{ fontWeight: "900", color: darkMode ? "#F1F5F9" : PALETTE.ink, flex: 1 }}>{t.subject}</Text>
                  <Text style={{ fontWeight: "900", fontSize: 11, color: t.status === "resolved" ? PALETTE.success : PALETTE.purple }}>
                    {String(t.status || "open").toUpperCase()}
                  </Text>
                </View>
                {(t.messages || []).map((m: any) => (
                  <View
                    key={String(m.id)}
                    style={{
                      marginTop: 6,
                      padding: 8,
                      borderRadius: 8,
                      backgroundColor: m.is_staff_reply ? "#DCFCE7" : (darkMode ? "#0F172A" : "#F1F5F9"),
                    }}
                  >
                    <Text style={{ fontSize: 11, fontWeight: "800", color: m.is_staff_reply ? "#15803D" : PALETTE.muted }}>
                      {m.is_staff_reply ? "STUDYVERSE Admin Reply" : "You"}
                    </Text>
                    <Text style={{ fontSize: 12.5, color: m.is_staff_reply ? "#14532D" : (darkMode ? "#E2E8F0" : PALETTE.ink), marginTop: 2 }}>
                      {m.body}
                    </Text>
                  </View>
                ))}
              </View>
            ))
          )}
        </View>
      </View>
    </ScrollView>
  );

  const renderSkills = () => {
    const passages: Array<Record<string, any>> = skillsData?.typing_passages || [];
    const activePassage = passages[0]?.text || "Consistent daily practice builds accuracy and speed for every competitive examination in India.";
    const wordsTyped = typingInput.trim() ? typingInput.trim().split(/\s+/).length : 0;
    const elapsedMin = typingStartMs ? Math.max((Date.now() - typingStartMs) / 60000, 0.05) : 0;
    const wpm = typingStartMs && wordsTyped > 0 ? Math.round(wordsTyped / elapsedMin) : 0;
    let correctChars = 0;
    for (let i = 0; i < typingInput.length && i < activePassage.length; i++) {
      if (typingInput[i] === activePassage[i]) correctChars++;
    }
    const accuracy = typingInput.length > 0 ? Math.round((correctChars / typingInput.length) * 100) : 100;

    return (
      <ScrollView style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
        <View style={styles.subHeader}>
          <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
          <Text style={styles.subHeaderTitle}>{tr(appLang, "english_skills")}</Text>
          <TouchableOpacity onPress={() => setLangModalOpen(true)}>
            <Text style={{ color: PALETTE.gold, fontWeight: "800", fontSize: 12 }}>{appLang.toUpperCase()}</Text>
          </TouchableOpacity>
        </View>
        <View style={styles.bodyPad}>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }}>
            {[
              { id: "english", label: "Hindi→English" },
              { id: "speaking", label: "AI Speaking" },
              { id: "grammar", label: "Grammar & Vocab" },
              { id: "typing", label: "Typing WPM" },
              { id: "computer", label: "Computer GK" },
              { id: "interview", label: "Interview Prep" },
            ].map((tb) => (
              <TouchableOpacity
                key={tb.id}
                style={[styles.pillBtn, skillsTab === tb.id && styles.pillBtnActive, { marginRight: 8 }]}
                onPress={() => setSkillsTab(tb.id as any)}
              >
                <Text style={{ color: skillsTab === tb.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>{tb.label}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          {skillsTab === "english" && (skillsData?.hindi_to_english || []).map((l: any) => {
            const sc = lessonScores[l.id];
            return (
              <View key={l.id} style={[styles.card, { marginBottom: 10 }]}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 14 }}>{l.title} ({l.level})</Text>
                <Text style={{ color: PALETTE.ink, marginTop: 6, fontSize: 13 }}>Hindi: {l.hindi}</Text>
                <Text style={{ color: "#15803D", fontWeight: "800", marginTop: 4, fontSize: 13.5 }}>English: {l.english}</Text>
                <Text style={{ color: PALETTE.muted, marginTop: 4, fontSize: 12 }}>Tip: {l.grammar_tip}</Text>
                <View style={{ flexDirection: "row", marginTop: 10 }}>
                  <TouchableOpacity
                    style={[styles.whiteOutlineBtn, { flex: 1, marginRight: 8, paddingVertical: 8 }]}
                    onPress={() => speakText(l.english, "en-IN")}
                  >
                    <Text style={{ color: PALETTE.royalDeep, fontWeight: "800", fontSize: 12 }}>Sunen (Listen)</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={[styles.primaryBtn, { flex: 1, paddingVertical: 8, backgroundColor: "#16A34A" }]}
                    disabled={speakListening || speakBusy}
                    onPress={() => handleListenRepeatLesson(l)}
                  >
                    <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 12 }}>
                      {speakListening ? "Sun raha hai..." : "Bolkar Check Karein"}
                    </Text>
                  </TouchableOpacity>
                </View>
                {sc && (
                  <View style={{ marginTop: 8, padding: 8, borderRadius: 8, backgroundColor: sc.score >= 80 ? "#DCFCE7" : "#FEF3C7" }}>
                    <Text style={{ fontWeight: "900", fontSize: 12, color: sc.score >= 80 ? "#166534" : "#92400E" }}>
                      Speaking Match: {sc.score}% | Aapne bola: "{sc.spoken}"
                    </Text>
                    <Text style={{ fontSize: 12, color: PALETTE.ink, marginTop: 2 }}>{sc.feedback}</Text>
                  </View>
                )}
              </View>
            );
          })}

          {skillsTab === "speaking" && (
            <View style={styles.card}>
              <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
                <Text style={styles.secTitle}>Voice AI English Coach</Text>
                <TouchableOpacity
                  onPress={() => {
                    const next = !aiAutoSpeak;
                    setAiAutoSpeak(next);
                    if (!next) stopSpeaking();
                  }}
                  style={{ paddingHorizontal: 10, paddingVertical: 4, borderRadius: 8, backgroundColor: aiAutoSpeak ? "#DCFCE7" : "#E2E8F0" }}
                >
                  <Text style={{ color: aiAutoSpeak ? "#166534" : PALETTE.ink, fontWeight: "800", fontSize: 11 }}>
                    {aiAutoSpeak ? "AI Voice: ON" : "AI Voice: OFF"}
                  </Text>
                </TouchableOpacity>
              </View>
              <Text style={{ color: PALETTE.muted, fontSize: 12, marginTop: 4, marginBottom: 8 }}>
                Bina likhe seedha bolkar English sikhein — AI aapki grammar theek karega aur bolkar jawab dega.
              </Text>

              {speakConfidence && (
                <View style={{ padding: 10, borderRadius: 10, backgroundColor: "#EFF6FF", marginBottom: 10 }}>
                  <View style={{ flexDirection: "row", justifyContent: "space-between", marginBottom: 4 }}>
                    <Text style={{ fontWeight: "900", fontSize: 12, color: PALETTE.royalDeep }}>Speaking Confidence Meter</Text>
                    <Text style={{ fontWeight: "900", fontSize: 12, color: "#15803D" }}>
                      {speakConfidence.score}% ({speakConfidence.level})
                    </Text>
                  </View>
                  <View style={{ height: 8, borderRadius: 6, backgroundColor: "#DBEAFE", overflow: "hidden" }}>
                    <View style={{ height: 8, width: `${Math.min(100, Math.max(8, speakConfidence.score))}%`, backgroundColor: "#2563EB" }} />
                  </View>
                </View>
              )}

              <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }}>
                {(skillsData?.speaking_roleplays || [
                  { id: "job_interview", title: "Job Interview", ai_starter: "Good morning! Please tell me about yourself.", hindi_hint: "Apna naam aur padhai English me bolein." },
                  { id: "self_intro", title: "Self Introduction", ai_starter: "Hello! Can you introduce yourself?", hindi_hint: "Hello, my name is..." },
                  { id: "daily_office", title: "Daily Conversation", ai_starter: "Hi! How is your day going today?", hindi_hint: "Aaj ka din kaisa raha, simple English me bolein." },
                ]).map((rp: any) => (
                  <TouchableOpacity
                    key={rp.id}
                    style={[styles.pillBtn, speakScenario === rp.id && styles.pillBtnActive, { marginRight: 8 }]}
                    onPress={() => {
                      setSpeakScenario(rp.id);
                      if (rp.ai_starter) {
                        setSpeakLog([{ who: "ai", text: `${rp.title}:
${rp.ai_starter}
Hint: ${rp.hindi_hint || ""}`, speakable: rp.ai_starter }]);
                        if (aiAutoSpeak) speakText(rp.ai_starter, "en-IN");
                      }
                    }}
                  >
                    <Text style={{ color: speakScenario === rp.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 11.5 }}>{rp.title}</Text>
                  </TouchableOpacity>
                ))}
              </ScrollView>

              {speakLog.map((item, idx) => (
                <View key={idx} style={{ padding: 10, borderRadius: 10, marginBottom: 8, backgroundColor: item.who === "you" ? "#DBEAFE" : "#DCFCE7" }}>
                  <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
                    <Text style={{ fontWeight: "800", fontSize: 11, color: PALETTE.royalDeep }}>{item.who === "you" ? "You (Spoken)" : "AI English Coach"}</Text>
                    {item.who !== "you" && (
                      <TouchableOpacity onPress={() => speakText(item.speakable || item.text, "en-IN")}>
                        <Text style={{ color: "#166534", fontWeight: "900", fontSize: 11 }}>Sunen</Text>
                      </TouchableOpacity>
                    )}
                  </View>
                  <Text style={{ color: PALETTE.ink, fontSize: 13, marginTop: 4, lineHeight: 19 }}>{item.text}</Text>
                </View>
              ))}

              <TouchableOpacity
                style={[styles.primaryBtn, { backgroundColor: speakListening ? "#DC2626" : "#16A34A", marginBottom: 10 }]}
                disabled={speakListening || speakBusy}
                onPress={() => handleVoiceSpeakingTap()}
              >
                <Text style={styles.primaryBtnText}>
                  {speakListening ? "Sun raha hai... English me bolein" : speakBusy ? "AI Coach Checking..." : "Tap Mic — Bolkar English Practice Karein"}
                </Text>
              </TouchableOpacity>

              <TextInput
                style={styles.input}
                placeholder="Ya type karein (e.g. I am prepare for SSC exam)"
                value={speakInput}
                onChangeText={setSpeakInput}
              />
              <TouchableOpacity
                style={styles.primaryBtn}
                disabled={speakBusy || !speakInput.trim()}
                onPress={() => runSpeakingPractice(speakInput)}
              >
                <Text style={styles.primaryBtnText}>{speakBusy ? "Checking..." : "Send & Get Voice Feedback"}</Text>
              </TouchableOpacity>
            </View>
          )}

          {skillsTab === "grammar" && (skillsData?.grammar_vocab || []).map((g: any) => (
            <View key={g.id} style={[styles.card, { marginBottom: 10 }]}>
              <Text style={{ fontWeight: "900", color: PALETTE.purple, fontSize: 15 }}>{g.word} — {g.hindi_meaning}</Text>
              <Text style={{ color: PALETTE.ink, marginTop: 4, fontSize: 13 }}>Example: {g.usage}</Text>
              <Text style={{ color: PALETTE.muted, marginTop: 4, fontSize: 12 }}>Rule: {g.grammar_rule}</Text>
            </View>
          ))}

          {skillsTab === "typing" && (
            <View style={styles.card}>
              <Text style={styles.secTitle}>Live Typing Practice (SSC / CPCT)</Text>
              <View style={{ flexDirection: "row", justifyContent: "space-between", marginVertical: 8, padding: 10, borderRadius: 10, backgroundColor: "#EFF6FF" }}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep }}>Speed: {wpm} WPM</Text>
                <Text style={{ fontWeight: "900", color: accuracy >= 90 ? "#15803D" : "#D97706" }}>Accuracy: {accuracy}%</Text>
              </View>
              <Text style={{ color: PALETTE.ink, fontSize: 13.5, lineHeight: 20, padding: 10, backgroundColor: "#F8FAFC", borderRadius: 8, marginBottom: 10 }}>
                {activePassage}
              </Text>
              <TextInput
                style={[styles.input, { minHeight: 80, textAlignVertical: "top" }]}
                multiline
                placeholder="Start typing the passage above..."
                value={typingInput}
                onChangeText={(txt) => {
                  if (!typingStartMs && txt.length > 0) setTypingStartMs(Date.now());
                  setTypingInput(txt);
                }}
              />
              <TouchableOpacity style={styles.whiteOutlineBtn} onPress={() => { setTypingInput(""); setTypingStartMs(null); }}>
                <Text style={{ color: PALETTE.royalDeep, fontWeight: "800" }}>Reset Typing Test</Text>
              </TouchableOpacity>
            </View>
          )}

          {skillsTab === "computer" && (skillsData?.computer_mcqs || []).map((q: any) => (
            <View key={q.id} style={[styles.card, { marginBottom: 10 }]}>
              <Text style={{ fontWeight: "900", color: PALETTE.ink, fontSize: 13.5 }}>{q.question}</Text>
              {(q.options || []).map((opt: string, idx: number) => {
                const picked = compAnswers[q.id];
                const isRight = picked !== undefined && idx === q.correct_index;
                const isWrong = picked === idx && idx !== q.correct_index;
                return (
                  <TouchableOpacity
                    key={idx}
                    style={{ marginTop: 6, padding: 10, borderRadius: 8, borderWidth: 1, borderColor: isRight ? "#16A34A" : isWrong ? "#DC2626" : "#CBD5E1", backgroundColor: isRight ? "#DCFCE7" : isWrong ? "#FEE2E2" : "#FFF" }}
                    onPress={() => setCompAnswers((p) => ({ ...p, [q.id]: idx }))}
                  >
                    <Text style={{ color: PALETTE.ink, fontWeight: "700", fontSize: 13 }}>{opt}</Text>
                  </TouchableOpacity>
                );
              })}
              {compAnswers[q.id] !== undefined && (
                <Text style={{ color: "#15803D", fontSize: 12, marginTop: 6 }}>Explanation: {q.explanation}</Text>
              )}
            </View>
          ))}

          {skillsTab === "interview" && (skillsData?.interview_qa || []).map((iq: any) => (
            <View key={iq.id} style={[styles.card, { marginBottom: 10 }]}>
              <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 14 }}>{iq.question}</Text>
              <Text style={{ color: PALETTE.purple, fontSize: 12, marginTop: 4, fontWeight: "700" }}>Structure: {iq.ideal_structure}</Text>
              <Text style={{ color: PALETTE.ink, fontSize: 13, marginTop: 6, lineHeight: 19 }}>{iq.sample_answer}</Text>
            </View>
          ))}
        </View>
      </ScrollView>
    );
  };

  const renderAchievements = () => (
    <ScrollView style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>{tr(appLang, "achievements")}</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={{ flexDirection: "row", marginBottom: 12 }}>
          <View style={[styles.card, { flex: 1, marginRight: 8, alignItems: "center", backgroundColor: "#FEF3C7" }]}>
            <Text style={{ fontSize: 22, fontWeight: "900", color: "#B45309" }}>{achData?.daily_streak_days ?? 0} Days</Text>
            <Text style={{ fontSize: 11.5, color: "#92400E", fontWeight: "700" }}>Daily Streak</Text>
          </View>
          <View style={[styles.card, { flex: 1, alignItems: "center", backgroundColor: "#DCFCE7" }]}>
            <Text style={{ fontSize: 22, fontWeight: "900", color: "#15803D" }}>{achData?.personal_best_score ?? 0}%</Text>
            <Text style={{ fontSize: 11.5, color: "#166534", fontWeight: "700" }}>Personal Best</Text>
          </View>
        </View>

        <View style={[styles.card, { marginBottom: 12 }]}>
          <Text style={styles.secTitle}>Study Badges</Text>
          {(achData?.badges || []).map((b: any) => (
            <View key={b.id} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: "#E2E8F0" }}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: "900", color: b.unlocked ? "#15803D" : PALETTE.ink }}>{b.title}</Text>
                <Text style={{ fontSize: 12, color: PALETTE.muted }}>{b.description}</Text>
              </View>
              <Text style={{ fontWeight: "900", fontSize: 11.5, color: b.unlocked ? "#15803D" : PALETTE.purple }}>
                {b.unlocked ? "UNLOCKED" : b.progress}
              </Text>
            </View>
          ))}
        </View>

        <View style={[styles.card, { marginBottom: 12 }]}>
          <Text style={styles.secTitle}>Exam Completion Certificates ({(achData?.certificates || []).length})</Text>
          {(achData?.certificates || []).length === 0 ? (
            <Text style={{ color: PALETTE.muted, fontSize: 12.5, marginTop: 6 }}>
              Apna pehla Mock Test complete karein — verified Certificate ID aur Share option yahan unlock ho jaayega!
            </Text>
          ) : (
            (achData?.certificates || []).map((c: any) => (
              <View key={c.certificate_id} style={{ marginTop: 8, padding: 10, borderRadius: 10, backgroundColor: "#EFF6FF", borderWidth: 1, borderColor: "#BFDBFE" }}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep }}>{c.title}</Text>
                <Text style={{ fontSize: 12, color: PALETTE.ink, marginTop: 2 }}>ID: {c.certificate_id} • Score: {c.score}% • {c.issued_on}</Text>
                <TouchableOpacity
                  style={{ marginTop: 6, alignSelf: "flex-start" }}
                  onPress={() => Share.share({ message: `Maine STUDYVERSE AI par ${c.title} complete kiya (Score: ${c.score}%, Cert ID: ${c.certificate_id})!` })}
                >
                  <Text style={{ color: PALETTE.royalBright, fontWeight: "900", fontSize: 12 }}>Share Certificate →</Text>
                </TouchableOpacity>
              </View>
            ))
          )}
        </View>

        <View style={styles.card}>
          <Text style={styles.secTitle}>Learning Milestones</Text>
          {(achData?.milestones || []).map((m: any, idx: number) => (
            <View key={idx} style={{ flexDirection: "row", justifyContent: "space-between", paddingVertical: 6 }}>
              <Text style={{ color: PALETTE.ink, fontSize: 13 }}>{m.title}</Text>
              <Text style={{ fontWeight: "900", color: m.done ? "#15803D" : PALETTE.royalDeep }}>{m.current}/{m.target}</Text>
            </View>
          ))}
        </View>
      </View>
    </ScrollView>
  );

  const renderCurrentAffairs = () => (
    <ScrollView style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>{tr(appLang, "current_affairs")}</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <View style={{ flexDirection: "row", marginBottom: 12 }}>
          {[
            { id: "updates", label: "Govt Notices & Results" },
            { id: "quiz", label: "Daily GK Quiz" },
            { id: "news", label: "Daily News" },
          ].map((tb) => (
            <TouchableOpacity
              key={tb.id}
              style={[styles.pillBtn, caTab === tb.id && styles.pillBtnActive, { marginRight: 8 }]}
              onPress={() => setCaTab(tb.id as any)}
            >
              <Text style={{ color: caTab === tb.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 11.5 }}>{tb.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {caTab === "updates" && (caData?.exam_updates || []).map((u: any) => (
          <View key={u.id} style={[styles.card, { marginBottom: 10 }]}>
            <Text style={{ fontSize: 11, fontWeight: "900", color: PALETTE.purple }}>{String(u.authority).toUpperCase()}</Text>
            <Text style={{ fontWeight: "900", fontSize: 14, color: PALETTE.royalDeep, marginTop: 2 }}>{u.title}</Text>
            <Text style={{ color: PALETTE.muted, fontSize: 12.5, marginTop: 4 }}>{u.summary}</Text>
            <TouchableOpacity
              style={[styles.primaryBtn, { marginTop: 8, paddingVertical: 8 }]}
              onPress={() => Linking.openURL(u.official_url).catch(() => {})}
            >
              <Text style={styles.primaryBtnText}>Open Official Govt Portal →</Text>
            </TouchableOpacity>
          </View>
        ))}

        {caTab === "quiz" && (caData?.daily_gk_quiz || []).map((q: any) => (
          <View key={q.id} style={[styles.card, { marginBottom: 10 }]}>
            <Text style={{ fontWeight: "900", color: PALETTE.ink, fontSize: 13.5 }}>{q.question}</Text>
            {(q.options || []).map((opt: string, idx: number) => {
              const picked = gkAnswers[q.id];
              const isRight = picked !== undefined && idx === q.correct_index;
              const isWrong = picked === idx && idx !== q.correct_index;
              return (
                <TouchableOpacity
                  key={idx}
                  style={{ marginTop: 6, padding: 10, borderRadius: 8, borderWidth: 1, borderColor: isRight ? "#16A34A" : isWrong ? "#DC2626" : "#CBD5E1", backgroundColor: isRight ? "#DCFCE7" : isWrong ? "#FEE2E2" : "#FFF" }}
                  onPress={() => setGkAnswers((p) => ({ ...p, [q.id]: idx }))}
                >
                  <Text style={{ color: PALETTE.ink, fontWeight: "700", fontSize: 13 }}>{opt}</Text>
                </TouchableOpacity>
              );
            })}
            {gkAnswers[q.id] !== undefined && (
              <Text style={{ color: "#15803D", fontSize: 12, marginTop: 6 }}>Explanation: {q.explanation}</Text>
            )}
          </View>
        ))}

        {caTab === "news" && (
          (caData?.articles || []).length === 0 ? (
            <View style={styles.card}>
              <Text style={{ color: PALETTE.muted, fontSize: 13 }}>
                Aaj ke verified Current Affairs Admin panel se publish hote hi yahan dikhenge. Tab tak Daily GK Quiz aur Govt Notices dekhein!
              </Text>
            </View>
          ) : (
            (caData?.articles || []).map((a: any) => (
              <View key={String(a.id)} style={[styles.card, { marginBottom: 10 }]}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 14 }}>{a.title}</Text>
                <Text style={{ color: PALETTE.ink, fontSize: 13, marginTop: 4 }}>{a.summary}</Text>
              </View>
            ))
          )
        )}
      </View>
    </ScrollView>
  );

  const renderCommunity = () => (
    <ScrollView style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>{tr(appLang, "community")}</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }}>
          {[
            { id: "doubts", label: "Doubt Forum" },
            { id: "groups", label: "Study Groups" },
            { id: "partners", label: "Study Partners" },
            { id: "tips", label: "Topper Tips" },
          ].map((tb) => (
            <TouchableOpacity
              key={tb.id}
              style={[styles.pillBtn, commTab === tb.id && styles.pillBtnActive, { marginRight: 8 }]}
              onPress={() => setCommTab(tb.id as any)}
            >
              <Text style={{ color: commTab === tb.id ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>{tb.label}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>

        {commTab === "doubts" && (
          <>
            <View style={[styles.card, { marginBottom: 12 }]}>
              <Text style={styles.secTitle}>Ask a Subject Doubt</Text>
              <TextInput style={styles.input} placeholder="Doubt Title (e.g. Maths Trigonometry Trick)" value={newDoubtTitle} onChangeText={setNewDoubtTitle} />
              <TextInput style={[styles.input, { minHeight: 60 }]} multiline placeholder="Apna sawaal detail me likhein..." value={newDoubtBody} onChangeText={setNewDoubtBody} />
              {!!commNotice && <Text style={{ color: PALETTE.success, fontSize: 12, marginBottom: 6 }}>{commNotice}</Text>}
              <TouchableOpacity
                style={styles.primaryBtn}
                onPress={async () => {
                  if (!newDoubtTitle.trim() || !newDoubtBody.trim()) return;
                  const r = await mobileApi.communityCreateThread(newDoubtTitle.trim(), newDoubtBody.trim());
                  if (r.success) {
                    setNewDoubtTitle("");
                    setNewDoubtBody("");
                    setCommNotice("Aapka doubt post ho gaya!");
                    const list = await mobileApi.communityThreads();
                    if (list.success && list.data) setCommThreads(list.data.threads || []);
                  }
                }}
              >
                <Text style={styles.primaryBtnText}>Post Doubt to Community</Text>
              </TouchableOpacity>
            </View>
            {commThreads.map((t) => (
              <View key={String(t.id)} style={[styles.card, { marginBottom: 8 }]}>
                <Text style={{ fontWeight: "900", color: PALETTE.royalDeep }}>{t.title}</Text>
                <Text style={{ color: PALETTE.ink, fontSize: 13, marginTop: 4 }}>{t.body}</Text>
                <Text style={{ color: PALETTE.muted, fontSize: 11, marginTop: 4 }}>By {t.author_name || "Student"} • {t.reply_count || 0} replies</Text>
              </View>
            ))}
          </>
        )}

        {commTab === "groups" && (commHub?.study_groups || []).map((g: any) => (
          <View key={g.id} style={[styles.card, { marginBottom: 10 }]}>
            <Text style={{ fontWeight: "900", color: PALETTE.royalDeep, fontSize: 14 }}>{g.name}</Text>
            <Text style={{ color: PALETTE.purple, fontSize: 12, fontWeight: "700", marginTop: 2 }}>{g.subject} • {g.focus}</Text>
          </View>
        ))}

        {commTab === "partners" && (
          (commHub?.study_partners || []).length === 0 ? (
            <View style={styles.card}>
              <Text style={{ color: PALETTE.muted, fontSize: 13 }}>Aapke exact exam ke aur students join hote hi yahan Study Partner match dikhega.</Text>
            </View>
          ) : (
            (commHub?.study_partners || []).map((p: any, idx: number) => (
              <View key={idx} style={[styles.card, { marginBottom: 8 }]}>
                <Text style={{ fontWeight: "900", color: PALETTE.ink }}>{p.name}</Text>
                <Text style={{ color: PALETTE.muted, fontSize: 12 }}>Target: {p.exam} • State: {p.state}</Text>
              </View>
            ))
          )
        )}

        {commTab === "tips" && (commHub?.topper_tips || []).map((tip: any) => (
          <View key={tip.id} style={[styles.card, { marginBottom: 10, backgroundColor: "#FEF9C3" }]}>
            <Text style={{ fontWeight: "900", color: "#92400E", fontSize: 14 }}>{tip.title}</Text>
            <Text style={{ color: PALETTE.ink, fontSize: 13, marginTop: 4 }}>{tip.body}</Text>
          </View>
        ))}
      </View>
    </ScrollView>
  );

  const renderImportantQs = () => (
    <ScrollView style={{ flex: 1, backgroundColor: darkMode ? "#0B1120" : PALETTE.bg }} contentContainerStyle={{ paddingBottom: 100 }}>
      <View style={styles.subHeader}>
        <TouchableOpacity onPress={() => setScreen("home")}><Text style={styles.subHeaderBack}>←</Text></TouchableOpacity>
        <Text style={styles.subHeaderTitle}>{tr(appLang, "important_qs")}</Text>
        <View style={{ width: 24 }} />
      </View>
      <View style={styles.bodyPad}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 8 }}>
          {["", "easy", "medium", "hard"].map((d) => (
            <TouchableOpacity
              key={d || "all"}
              style={[styles.pillBtn, iqDiff === d && styles.pillBtnActive, { marginRight: 8 }]}
              onPress={() => {
                setIqDiff(d);
                mobileApi.importantQuestionsHub(d, iqType).then((r) => { if (r.success && r.data) setIqData(r.data); });
              }}
            >
              <Text style={{ color: iqDiff === d ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>{d ? d.toUpperCase() : "ALL LEVEL"}</Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
        <View style={{ flexDirection: "row", marginBottom: 12 }}>
          {["", "objective", "subjective"].map((qt) => (
            <TouchableOpacity
              key={qt || "both"}
              style={[styles.pillBtn, iqType === qt && styles.pillBtnActive, { marginRight: 8 }]}
              onPress={() => {
                setIqType(qt);
                mobileApi.importantQuestionsHub(iqDiff, qt).then((r) => { if (r.success && r.data) setIqData(r.data); });
              }}
            >
              <Text style={{ color: iqType === qt ? "#FFF" : PALETTE.ink, fontWeight: "800", fontSize: 12 }}>{qt ? qt.toUpperCase() : "OBJ + SUBJ"}</Text>
            </TouchableOpacity>
          ))}
        </View>
        {(iqData?.questions || []).length === 0 ? (
          <View style={styles.card}>
            <Text style={{ color: PALETTE.muted, fontSize: 13 }}>
              Is filter ke liye verified questions Admin Bulk Importer se add hote hi yahan dikhenge. Aap AI Teacher se turant practice questions bhi bana sakte hain!
            </Text>
            <TouchableOpacity style={[styles.primaryBtn, { marginTop: 10 }]} onPress={() => setScreen("ai")}>
              <Text style={styles.primaryBtnText}>Generate with AI Teacher →</Text>
            </TouchableOpacity>
          </View>
        ) : (
          (iqData?.questions || []).map((q: any) => (
            <View key={String(q.id)} style={[styles.card, { marginBottom: 10 }]}>
              <Text style={{ fontSize: 11, fontWeight: "900", color: PALETTE.purple }}>{q.subject} • {String(q.difficulty || "").toUpperCase()} • {String(q.source_type || "PYQ").toUpperCase()}</Text>
              <Text style={{ fontWeight: "800", color: PALETTE.ink, fontSize: 14, marginTop: 4 }}>{appLang === "hi" ? (q.prompt_text_hi || q.prompt_text) : q.prompt_text}</Text>
              <Text style={{ color: "#15803D", fontSize: 12.5, marginTop: 6 }}>Explanation: {appLang === "hi" ? (q.explanation_hi || q.explanation) : q.explanation}</Text>
            </View>
          ))
        )}
      </View>
    </ScrollView>
  );

  if (screen === "result") return renderResult();

  return (
    <SafeAreaView style={[styles.root, darkMode && { backgroundColor: "#0B1120" }]}>
      <StatusBar barStyle="light-content" backgroundColor={darkMode ? "#0B1120" : PALETTE.royalDeep} />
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
      {screen === "planner" && renderPlanner()}
      {screen === "performance" && renderPerformance()}
      {screen === "coach" && renderCoach()}
      {screen === "refer" && renderRefer()}
      {screen === "live_class" && renderLiveClass()}
      {screen === "fee_refund" && renderFeeRefund()}
      {screen === "monthly_live" && renderMonthlyLive()}
      {screen === "offline_vault" && renderOfflineVault()}
      {screen === "support" && renderSupport()}
      {screen === "skills" && renderSkills()}
      {screen === "achievements" && renderAchievements()}
      {screen === "current_affairs" && renderCurrentAffairs()}
      {screen === "community" && renderCommunity()}
      {screen === "important_qs" && renderImportantQs()}

      {screen !== "leaderboard" && renderBottomNav()}

      {/* ALL-INDIA 12-LANGUAGE PICKER MODAL */}
      <Modal visible={langModalOpen} animationType="slide" transparent>
        <View style={styles.modalBackdrop}>
          <View style={[styles.modalSheet, { maxHeight: 520 }]}>
            <Text style={styles.secTitle}>Choose Your Language (All India)</Text>
            <Text style={{ color: PALETTE.muted, fontSize: 12, marginTop: 4, marginBottom: 10 }}>
              Apni pasand ki bhasha chunein — poora app aur AI Teacher usi bhasha me chalega.
            </Text>
            <ScrollView>
              {ALL_INDIA_LANGUAGES.map((l) => (
                <TouchableOpacity
                  key={l.code}
                  style={[styles.profMenuRow, appLang === l.code && { backgroundColor: "#EFF6FF", borderRadius: 10, paddingHorizontal: 8 }]}
                  onPress={() => selectAppLanguage(l.code)}
                >
                  <Text style={[styles.profMenuTitle, { flex: 1 }]}>{l.native} ({l.name})</Text>
                  <Text style={{ color: appLang === l.code ? "#15803D" : PALETTE.muted, fontWeight: "900" }}>
                    {appLang === l.code ? "SELECTED" : "Select"}
                  </Text>
                </TouchableOpacity>
              ))}
            </ScrollView>
            <TouchableOpacity style={[styles.whiteOutlineBtn, { marginTop: 10 }]} onPress={() => setLangModalOpen(false)}>
              <Text style={{ color: PALETTE.slate, fontWeight: "800" }}>Close</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>

      {/* EDIT PROFILE NAME & PHONE MODAL */}
      <Modal visible={editProfileOpen} animationType="fade" transparent>
        <View style={styles.modalBackdrop}>
          <View style={[styles.modalSheet, { maxHeight: 380 }]}>
            <Text style={styles.secTitle}>Edit Profile Details</Text>
            <Text style={{ color: PALETTE.muted, fontSize: 12, marginTop: 4, marginBottom: 12 }}>
              Apna naam aur contact mobile number update karein.
            </Text>
            <TextInput
              style={styles.input}
              placeholder="Full Name (e.g. Saheb Kumar)"
              value={editNameInput}
              onChangeText={setEditNameInput}
            />
            <TextInput
              style={styles.input}
              placeholder="10-Digit Mobile Number (Live Class contact ke liye)"
              keyboardType="phone-pad"
              maxLength={10}
              value={editPhoneInput}
              onChangeText={setEditPhoneInput}
            />
            {!!editProfileMsg && <Text style={styles.errorText}>{editProfileMsg}</Text>}
            <View style={{ flexDirection: "row", marginTop: 8 }}>
              <TouchableOpacity
                style={[styles.whiteOutlineBtn, { flex: 1, marginRight: 8 }]}
                onPress={() => setEditProfileOpen(false)}
              >
                <Text style={{ color: PALETTE.slate, fontWeight: "800" }}>Cancel</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.primaryBtn, { flex: 1 }]}
                onPress={handleSaveProfileEdit}
                disabled={editProfileSaving}
              >
                <Text style={styles.primaryBtnText}>{editProfileSaving ? "Saving..." : "Save Changes"}</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>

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
  heroMascotImg: { width: 118, height: 126, borderRadius: 18, marginLeft: 4 },
  toolVectorIcon: { width: 38, height: 38, marginRight: 10 },
  catVectorIcon: { width: 34, height: 34, marginRight: 9 },
  catChevronCircle: { width: 22, height: 22, borderRadius: 11, backgroundColor: "rgba(255,255,255,0.92)", alignItems: "center", justifyContent: "center", marginLeft: 4 },
  navVectorIcon: { width: 24, height: 24, marginBottom: 2 },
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
  // Premium Profile Styles
  profHeroHeader: { backgroundColor: PALETTE.royalDeep, paddingTop: 14, paddingHorizontal: 18, paddingBottom: 22, borderBottomLeftRadius: 28, borderBottomRightRadius: 28 },
  profTopBar: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 16 },
  profTopTitle: { color: "#FFFFFF", fontSize: 20, fontWeight: "900" },
  profGearBtn: { width: 38, height: 38, borderRadius: 19, backgroundColor: "rgba(255,255,255,0.16)", alignItems: "center", justifyContent: "center" },
  profIdentityRow: { flexDirection: "row", alignItems: "center" },
  profAvatarImg: { width: 68, height: 68, borderRadius: 34, borderWidth: 2.5, borderColor: PALETTE.gold, backgroundColor: PALETTE.royalBright },
  profUserName: { color: "#FFFFFF", fontSize: 20, fontWeight: "900" },
  profUserEmail: { color: "#CBD5E1", fontSize: 12, marginTop: 2 },
  profPlanPill: { flexDirection: "row", alignItems: "center", alignSelf: "flex-start", backgroundColor: "rgba(255,208,0,0.18)", borderWidth: 1, borderColor: "rgba(255,208,0,0.6)", borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4, marginTop: 8 },
  profPlanPillText: { color: PALETTE.gold, fontSize: 11, fontWeight: "800" },
  profStatsRow: { flexDirection: "row", backgroundColor: "rgba(255,255,255,0.12)", borderRadius: 18, marginTop: 18, paddingVertical: 12 },
  profStatBox: { flex: 1, alignItems: "center" },
  profStatDivider: { borderLeftWidth: 1, borderRightWidth: 1, borderColor: "rgba(255,255,255,0.2)" },
  profStatVal: { color: "#FFFFFF", fontSize: 16, fontWeight: "900" },
  profStatLbl: { color: "#CBD5E1", fontSize: 11, marginTop: 2, fontWeight: "600" },
  profScopeCard: { flexDirection: "row", alignItems: "center", backgroundColor: "#FFFFFF", marginHorizontal: 16, marginTop: 14, padding: 14, borderRadius: 18, elevation: 2 },
  profScopeLabel: { fontSize: 11, color: PALETTE.muted, fontWeight: "700" },
  profScopeValue: { fontSize: 14, color: PALETTE.ink, fontWeight: "800", marginTop: 2 },
  profChangeChip: { backgroundColor: "#DBEAFE", paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999 },
  profChangeChipText: { color: PALETTE.royalBright, fontSize: 12, fontWeight: "800" },
  profUpgradeCard: { flexDirection: "row", alignItems: "center", backgroundColor: PALETTE.purple, marginHorizontal: 16, marginTop: 12, marginBottom: 12, padding: 14, borderRadius: 18, elevation: 3 },
  profUpgradeTitle: { color: "#FFFFFF", fontSize: 14, fontWeight: "900" },
  profUpgradeSub: { color: "#E9D5FF", fontSize: 11, marginTop: 2 },
  profMenuRow: { flexDirection: "row", alignItems: "center", paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: "#F1F5F9" },
  profMenuIconWrap: { width: 40, height: 40, borderRadius: 12, alignItems: "center", justifyContent: "center" },
  profMenuTitle: { fontSize: 14, fontWeight: "800", color: PALETTE.ink },
  profMenuSub: { fontSize: 11, color: PALETTE.muted, marginTop: 1 },
  profLogoutBtn: { flexDirection: "row", alignItems: "center", justifyContent: "center", marginHorizontal: 16, marginTop: 14, paddingVertical: 14, borderRadius: 16, backgroundColor: "#FEF2F2", borderWidth: 1, borderColor: "#FECACA" },
  profLogoutText: { color: PALETTE.danger, fontSize: 14, fontWeight: "800" },

  // 3D Avatar Switcher & Edit Name
  profEditNameBtn: { marginLeft: 8, backgroundColor: "rgba(255,255,255,0.22)", paddingHorizontal: 10, paddingVertical: 3, borderRadius: 999 },
  profEditNameText: { color: "#FFFFFF", fontSize: 11, fontWeight: "800" },
  avatarPickerRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginTop: 14, backgroundColor: "rgba(255,255,255,0.1)", borderRadius: 16, paddingHorizontal: 12, paddingVertical: 8 },
  avatarPickerLabel: { color: "#E2E8F0", fontSize: 12, fontWeight: "800" },
  avatarChoiceWrap: { width: 38, height: 38, borderRadius: 19, marginLeft: 8, borderWidth: 2, borderColor: "transparent", overflow: "hidden" },
  avatarChoiceActive: { borderColor: PALETTE.gold, transform: [{ scale: 1.08 }] },
  avatarChoiceImg: { width: "100%", height: "100%" },
  // Native Planner / Performance / Coach / Refer / Live Class
  plannerHeroCard: { backgroundColor: PALETTE.royalDeep, borderRadius: 20, padding: 16, elevation: 3 },
  plannerHeroTitle: { color: "#FFFFFF", fontSize: 16, fontWeight: "900" },
  plannerHeroSub: { color: "#CBD5E1", fontSize: 12, marginTop: 3 },
  plannerHeroNote: { color: PALETTE.gold, fontSize: 12, fontWeight: "700", marginTop: 10 },
  taskCard: { backgroundColor: "#FFFFFF", borderRadius: 18, padding: 14, marginBottom: 12, elevation: 2 },
  taskCardTop: { flexDirection: "row", alignItems: "flex-start" },
  taskNumCircle: { width: 28, height: 28, borderRadius: 14, backgroundColor: PALETTE.royalBright, alignItems: "center", justifyContent: "center" },
  taskNumText: { color: "#FFFFFF", fontWeight: "900", fontSize: 12 },
  taskTitle: { fontSize: 15, fontWeight: "900", color: PALETTE.ink },
  taskObj: { fontSize: 12, color: PALETTE.slate, marginTop: 2, lineHeight: 17 },
  taskStatusPill: { backgroundColor: "#FEF3C7", paddingHorizontal: 9, paddingVertical: 4, borderRadius: 999 },
  taskStatusText: { color: "#B45309", fontSize: 11, fontWeight: "800" },
  taskMetaRow: { flexDirection: "row", alignItems: "center", flexWrap: "wrap", marginTop: 12, paddingTop: 10, borderTopWidth: 1, borderTopColor: "#F1F5F9" },
  taskMetaChip: { backgroundColor: "#F1F5F9", color: PALETTE.slate, fontSize: 11, fontWeight: "700", paddingHorizontal: 8, paddingVertical: 4, borderRadius: 8, marginRight: 6 },
  taskStartBtn: { marginLeft: "auto", backgroundColor: PALETTE.royalBright, paddingHorizontal: 12, paddingVertical: 5, borderRadius: 999 },
  taskStartBtnText: { color: "#FFFFFF", fontSize: 11, fontWeight: "800" },
  kpiRow: { flexDirection: "row", justifyContent: "space-between" },
  kpiCard: { flex: 1, borderRadius: 16, padding: 14, alignItems: "center", marginHorizontal: 4 },
  kpiVal: { fontSize: 22, fontWeight: "900" },
  kpiLbl: { fontSize: 11, color: PALETTE.slate, fontWeight: "700", marginTop: 3 },
  coachTipRow: { flexDirection: "row", alignItems: "flex-start", marginTop: 12 },
  refCodeBox: { marginTop: 14, backgroundColor: "rgba(0,0,0,0.22)", borderRadius: 14, padding: 14, alignItems: "center", borderWidth: 1, borderColor: "rgba(255,208,0,0.5)" },
  liveHeroCard: { backgroundColor: "#1E1B4B", borderRadius: 22, padding: 18, borderWidth: 1.5, borderColor: PALETTE.gold, elevation: 4 },
  liveBadgePill: { flexDirection: "row", alignItems: "center", backgroundColor: "rgba(220,38,38,0.22)", borderWidth: 1, borderColor: "#EF4444", borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 },
  liveRedDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: "#EF4444", marginRight: 6 },
  liveBadgeText: { color: "#FCA5A5", fontSize: 10, fontWeight: "900", letterSpacing: 0.5 },
  liveHeroTitle: { color: "#FFFFFF", fontSize: 17, fontWeight: "900" },
  liveHeroSub: { color: "#E2E8F0", fontSize: 12.5, marginTop: 4, lineHeight: 18 },
  liveDetailBox: { backgroundColor: "#F8FAFC", borderRadius: 14, padding: 12, marginTop: 12, borderWidth: 1, borderColor: "#E2E8F0" },
  liveDetailLine: { fontSize: 13, color: PALETTE.slate, marginVertical: 3 },

  // Swipeable Hero Banner Carousel
  promoBannerSlide: { height: 158, borderRadius: 22, overflow: "hidden", backgroundColor: "#0A2472", borderWidth: 1.5, borderColor: "rgba(255,208,0,0.55)", elevation: 4 },
  promoBannerImg: { width: "100%", height: "100%" },
  bannerDotsRow: { flexDirection: "row", justifyContent: "center", alignItems: "center", marginTop: 10 },
  bannerDot: { width: 7, height: 7, borderRadius: 4, backgroundColor: "rgba(255,255,255,0.35)", marginHorizontal: 4 },
  bannerDotActive: { width: 22, backgroundColor: PALETTE.gold },

  pillBtn: { paddingVertical: 8, paddingHorizontal: 14, borderRadius: 20, backgroundColor: "#F1F5F9", borderWidth: 1, borderColor: "#CBD5E1" },
  pillBtnActive: { backgroundColor: "#1D4ED8", borderColor: "#1D4ED8" },
  pillText: { color: "#334155", fontWeight: "800", fontSize: 12 },
  pillTextActive: { color: "#FFFFFF" },
});
