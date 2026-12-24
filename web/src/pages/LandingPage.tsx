import React, { useEffect, useState } from "react";
import { api, AuthUser } from "../api/client";
import {
  BrandLogoMark,
  HeroIllustration,
  IconArrowRight,
  IconBook,
  IconCalendar,
  IconChart,
  IconCheck,
  IconClipboard,
  IconClose,
  IconMoon,
  IconSearch,
  IconSparkles,
  IconSun,
  IconTrophy,
} from "../components/Icons";

interface LandingProps {
  onAuthSuccess: (user: AuthUser) => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
}

const FLOATING_FEATURES = [
  { icon: <IconSparkles size={22} />, title: "AI Teacher", sub: "24×7 Support", color: "#2563EB" },
  { icon: <IconClipboard size={22} />, title: "Mock Tests", sub: "Real Exam Pattern", color: "#EA580C" },
  { icon: <IconBook size={22} />, title: "Question Bank", sub: "PYQs & Practice", color: "#0284C7" },
  { icon: <IconCalendar size={22} />, title: "Study Planner", sub: "Smart Plan", color: "#6D28D9" },
  { icon: <IconChart size={22} />, title: "Track Progress", sub: "Detailed Analytics", color: "#0D9488" },
];

const POPULAR_EXAMS = [
  { code: "Class 1-12", sub: "All Boards", bg: "#EFF6FF", fg: "#2563EB" },
  { code: "SSC", sub: "Govt. Exams", bg: "#ECFDF5", fg: "#059669" },
  { code: "Railway", sub: "RRB Exams", bg: "#FFF7ED", fg: "#EA580C" },
  { code: "Banking", sub: "IBPS / SBI", bg: "#EFF6FF", fg: "#1D4ED8" },
  { code: "UPSC", sub: "Civil Services", bg: "#F5F3FF", fg: "#6D28D9" },
  { code: "BPSC", sub: "State Exams", bg: "#FEF3C7", fg: "#D97706" },
];

export const LandingPage: React.FC<LandingProps> = ({ onAuthSuccess, theme, onToggleTheme }) => {
  const [exams, setExams] = useState<Array<{ id: string; name: string; name_hi?: string; slug: string }>>([]);
  const [authModal, setAuthModal] = useState<"login" | "register" | "admin" | null>(null);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [language, setLanguage] = useState("hi");
  const [authError, setAuthError] = useState<string | null>(null);
  const [authLoading, setAuthLoading] = useState(false);
  const [newsletterEmail, setNewsletterEmail] = useState("");
  const [newsletterMsg, setNewsletterMsg] = useState<string | null>(null);

  useEffect(() => {
    api.examCategories().then((res) => {
      if (res?.success && Array.isArray(res.data?.categories)) {
        setExams(res.data.categories);
      }
    }).catch(() => {});
  }, []);

  const openModal = (mode: "login" | "register" | "admin") => {
    setAuthError(null);
    setAuthModal(mode);
  };

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    setAuthLoading(true);
    try {
      if (authModal === "register") {
        const res = await api.register({ email, password, full_name: fullName, preferred_language: language });
        if (res.success && res.data) {
          onAuthSuccess(res.data);
          return;
        }
        const detailStr = res.error?.details ? JSON.stringify(res.error.details) : "";
        setAuthError(res.error?.message || detailStr || "Registration failed.");
      } else {
        const res = await api.login(email, password);
        if (res.success && res.data) {
          if (authModal === "admin" && !res.data.is_admin && !res.data.is_staff && !res.data.is_superuser) {
            setAuthError("Yeh account Admin nahi hai. Kripya Django superuser / admin account se login karein.");
            await api.logout().catch(() => {});
            return;
          }
          onAuthSuccess(res.data);
          return;
        }
        setAuthError(res.error?.message || "Invalid email or password.");
      }
    } catch {
      setAuthError("Backend server unreachable. Verify Django server is running on port 8000.");
    } finally {
      setAuthLoading(false);
    }
  };

  const scrollTo = (id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      {/* PUBLIC WEBSITE NAVBAR (Matches Left Mockup) */}
      <header className="sv-pub-header" style={{ position: "sticky", top: 0, zIndex: 60, background: "var(--sv-navy)", color: "#FFF", borderBottom: "1px solid rgba(255,255,255,0.08)", padding: "0 20px", height: 64, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, cursor: "pointer" }} onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
          <BrandLogoMark size={34} />
          <span className="sv-pub-brand" style={{ fontFamily: "var(--sv-font-display)", fontWeight: 800, fontSize: 17, color: "#FFFFFF", whiteSpace: "nowrap" }}>
            STUDYVERSE <span style={{ color: "#5EEAD4" }}>AI</span>
          </span>
        </div>

        <nav style={{ display: "flex", gap: 20, alignItems: "center", fontSize: 13.5, fontWeight: 600 }} className="sv-pub-nav">
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>Home</button>
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => scrollTo("features")}>Features</button>
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => scrollTo("exams")}>Exams</button>
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => scrollTo("pricing")}>Pricing</button>
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => scrollTo("about")}>About</button>
          <button className="sv-btn-ghost" style={{ background: "transparent", border: "none", color: "#E2E8F0", cursor: "pointer" }} onClick={() => scrollTo("contact")}>Contact</button>
        </nav>

        <div className="sv-pub-actions" style={{ display: "flex", alignItems: "center", gap: 8, flexShrink: 0 }}>
          <button onClick={onToggleTheme} title="Toggle Theme" style={{ background: "rgba(255,255,255,0.1)", border: "none", color: "#FFF", borderRadius: 10, padding: "7px 9px", cursor: "pointer" }}>
            {theme === "light" ? <IconMoon size={16} /> : <IconSun size={16} />}
          </button>
          <button className="sv-hide-mobile" onClick={() => scrollTo("exams")} style={{ background: "transparent", border: "none", color: "#CBD5E1", cursor: "pointer", padding: 6 }} title="Search Exams">
            <IconSearch size={17} />
          </button>
          <button className="sv-btn sv-btn-sm" style={{ background: "transparent", color: "#FFFFFF", border: "1px solid rgba(255,255,255,0.35)" }} onClick={() => openModal("login")}>
            Login
          </button>
          <button className="sv-btn sv-btn-primary sv-btn-sm" onClick={() => openModal("register")}>
            Register
          </button>
        </div>
      </header>

      {/* HERO SECTION (Dark Navy + Purple Gradient + Mascot Illustration) */}
      <section className="sv-pub-hero" style={{ background: "linear-gradient(135deg, #070B19 0%, #141B3E 52%, #3B1D8C 100%)", color: "#FFFFFF", padding: "48px 20px 76px" }}>
        <div style={{ maxWidth: 1240, margin: "0 auto" }} className="sv-grid-2">
          <div style={{ display: "flex", flexDirection: "column", justifyContent: "center" }}>
            <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: "rgba(94,234,212,0.14)", color: "#5EEAD4", padding: "6px 14px", borderRadius: 999, fontSize: 12, fontWeight: 700, width: "fit-content", marginBottom: 18 }}>
              <IconSparkles size={14} /> Your Personal AI Learning Platform
            </div>
            <h1 style={{ fontSize: "clamp(34px, 4.6vw, 54px)", fontWeight: 800, color: "#FFFFFF", lineHeight: 1.12, marginBottom: 14 }}>
              STUDYVERSE AI<br />
              <span style={{ color: "#C4B5FD", fontSize: "0.78em" }}>Learn Smarter. Achieve More.</span>
            </h1>
            <p style={{ fontSize: 16.5, color: "#CBD5E1", maxWidth: 500, marginBottom: 28 }}>
              India&apos;s bilingual EdTech platform for UPSC, SSC, Railway, Banking, BPSC &amp; Class 1–12 Boards. Sign in to unlock your AI Teacher, CBT Mock Tests, Study Planner, Notes &amp; ₹1,000 Refer &amp; Earn Wallet.
            </p>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              <button className="sv-btn sv-btn-primary sv-btn-lg" onClick={() => openModal("register")}>
                <IconSparkles size={17} /> Start Learning Free
              </button>
              <button className="sv-btn sv-btn-lg" style={{ background: "rgba(255,255,255,0.08)", color: "#FFFFFF", border: "1px solid rgba(255,255,255,0.28)" }} onClick={() => scrollTo("features")}>
                Explore Features
              </button>
            </div>
          </div>
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center" }}>
            <HeroIllustration />
          </div>
        </div>
      </section>

      {/* 5 FLOATING FEATURE CARDS */}
      <section id="features" style={{ maxWidth: 1200, margin: "-46px auto 48px", padding: "0 20px", width: "100%" }}>
        <div className="sv-landing-cards-grid">
          {FLOATING_FEATURES.map((f) => (
            <button
              key={f.title}
              onClick={() => openModal("login")}
              className="sv-card sv-card-hover sv-landing-mini-card"
              style={{ textAlign: "center", cursor: "pointer", padding: "14px 10px", borderRadius: 14, boxShadow: "var(--sv-shadow-md)" }}
            >
              <div style={{ width: 46, height: 46, borderRadius: 14, background: `${f.color}1A`, color: f.color, display: "inline-flex", alignItems: "center", justifyContent: "center", marginBottom: 10 }}>
                {f.icon}
              </div>
              <div style={{ fontWeight: 700, fontSize: 15 }}>{f.title}</div>
              <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 2 }}>{f.sub}</div>
            </button>
          ))}
        </div>
      </section>

      {/* POPULAR EXAMS & CLASSES */}
      <section id="exams" style={{ maxWidth: 1200, margin: "0 auto 48px", padding: "0 20px", width: "100%" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 18, flexWrap: "wrap", gap: 8 }}>
          <h2 style={{ fontSize: 24, fontWeight: 800 }}>Popular Exams &amp; Classes</h2>
          <button className="sv-btn sv-btn-ghost sv-btn-sm" onClick={() => openModal("register")}>View All <IconArrowRight size={14} /></button>
        </div>
        <div className="sv-landing-exams-grid">
          {(exams.length >= 6 ? exams.slice(0, 6).map((e, i) => ({ code: e.name, sub: e.name_hi || "Explore", bg: POPULAR_EXAMS[i % 6].bg, fg: POPULAR_EXAMS[i % 6].fg })) : POPULAR_EXAMS).map((ex) => (
            <button
              key={ex.code}
              onClick={() => openModal("login")}
              className="sv-card sv-card-hover sv-landing-mini-card"
              style={{ textAlign: "center", cursor: "pointer", padding: "14px 10px" }}
            >
              <div style={{ width: 42, height: 42, borderRadius: 12, background: ex.bg, color: ex.fg, display: "inline-flex", alignItems: "center", justifyContent: "center", marginBottom: 8 }}>
                <IconTrophy size={20} />
              </div>
              <div style={{ fontWeight: 800, fontSize: 15 }}>{ex.code}</div>
              <div style={{ fontSize: 12, color: "var(--sv-text-muted)" }}>{ex.sub}</div>
            </button>
          ))}
        </div>
      </section>

      {/* WHY CHOOSE STUDYVERSE AI BANNER */}
      <section id="about" style={{ maxWidth: 1200, margin: "0 auto 48px", padding: "0 20px", width: "100%" }}>
        <div style={{ background: "linear-gradient(135deg, #4338CA 0%, #6D28D9 60%, #7C3AED 100%)", color: "#FFF", borderRadius: 22, padding: "32px 28px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 20 }}>
          <div>
            <h2 style={{ fontSize: 26, color: "#FFF", marginBottom: 12 }}>Why Choose STUDYVERSE AI?</h2>
            <div style={{ display: "grid", gap: 8, fontSize: 14.5 }}>
              <div><IconCheck size={15} /> AI Powered Learning (Hindi, English &amp; Hinglish)</div>
              <div><IconCheck size={15} /> Verified Syllabus &amp; Updated Content Pipeline</div>
              <div><IconCheck size={15} /> Personalized Study Plan &amp; ₹1,000 Refer &amp; Earn</div>
            </div>
          </div>
          <button className="sv-btn sv-btn-lg" style={{ background: "#FFFFFF", color: "#4338CA", border: "none", fontWeight: 800 }} onClick={() => openModal("register")}>
            Get Started <IconArrowRight size={17} />
          </button>
        </div>
      </section>

      {/* PRICING */}
      <section id="pricing" style={{ maxWidth: 1200, margin: "0 auto 48px", padding: "0 20px", width: "100%" }}>
        <h2 style={{ fontSize: 24, fontWeight: 800, textAlign: "center", marginBottom: 20 }}>Simple &amp; Transparent Plans</h2>
        <div className="sv-pricing-grid">
          {[
            { name: "Free Starter", price: "₹0", note: "Try core features", items: ["Basic AI Teacher", "Sample CBT Mock Tests", "Notes & Study Planner", "Refer & Earn Access"], featured: false },
            { name: "Pro Aspirant", price: "₹499/mo", note: "Most popular", items: ["Unlimited AI Teacher & RAG", "Full Mock Test Series", "PDF OCR & PYQs", "Voice Input & Output"], featured: true },
            { name: "Annual Mastery", price: "₹3,999/yr", note: "Best value", items: ["Everything in Pro", "Priority AI Routing", "Full Score Analytics", "Exam Roadmaps"], featured: false },
          ].map((p) => (
            <div key={p.name} className="sv-card sv-card-hover" style={{ border: p.featured ? "2px solid var(--sv-primary)" : undefined }}>
              {p.featured && <span className="sv-badge sv-badge-primary" style={{ marginBottom: 8 }}>Recommended</span>}
              <h3 style={{ fontSize: 19 }}>{p.name}</h3>
              <div style={{ fontSize: 30, fontWeight: 800, margin: "8px 0 4px", fontFamily: "var(--sv-font-display)" }}>{p.price}</div>
              <div style={{ fontSize: 12.5, color: "var(--sv-text-muted)", marginBottom: 14 }}>{p.note}</div>
              <div style={{ display: "grid", gap: 7, marginBottom: 18, fontSize: 13.5 }}>
                {p.items.map((it) => <div key={it}><span style={{ color: "var(--sv-teal)" }}><IconCheck size={14} /></span> {it}</div>)}
              </div>
              <button className={p.featured ? "sv-btn sv-btn-primary" : "sv-btn"} style={{ width: "100%" }} onClick={() => openModal("register")}>
                Create Free Account
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* READY TO BOOST CTA */}
      <section style={{ maxWidth: 1200, margin: "0 auto 48px", padding: "0 20px", width: "100%" }}>
        <div style={{ background: "linear-gradient(135deg, #0B1120 0%, #312E81 100%)", color: "#FFF", borderRadius: 22, padding: "32px 28px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 16 }}>
          <div>
            <h2 style={{ fontSize: 26, color: "#FFF", marginBottom: 6 }}>Ready to Boost Your Preparation?</h2>
            <p style={{ margin: 0, color: "#CBD5E1", fontSize: 14.5 }}>Login or create your free student account to enter your personalized dashboard.</p>
          </div>
          <button className="sv-btn sv-btn-lg" style={{ background: "#FFF", color: "#0F172A", border: "none", fontWeight: 800 }} onClick={() => openModal("register")}>
            Create Free Account <IconArrowRight size={17} />
          </button>
        </div>
      </section>

      {/* FOOTER */}
      <footer id="contact" style={{ background: "#070B19", color: "#CBD5E1", padding: "40px 24px 24px", marginTop: "auto" }}>
        <div style={{ maxWidth: 1200, margin: "0 auto" }} className="sv-grid-4">
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
              <BrandLogoMark size={30} />
              <strong style={{ color: "#FFF", fontSize: 16 }}>STUDYVERSE AI</strong>
            </div>
            <p style={{ margin: 0, fontSize: 12.5, color: "#94A3B8" }}>A Complete EdTech Platform for Students, Aspirants and Learners.</p>
          </div>
          <div>
            <div style={{ color: "#FFF", fontWeight: 700, marginBottom: 10, fontSize: 13.5 }}>Quick Links</div>
            <div style={{ display: "grid", gap: 6, fontSize: 13 }}>
              <button onClick={() => openModal("login")} style={{ background: "none", border: "none", color: "#94A3B8", textAlign: "left", cursor: "pointer", padding: 0 }}>Student Login</button>
              <button onClick={() => openModal("register")} style={{ background: "none", border: "none", color: "#94A3B8", textAlign: "left", cursor: "pointer", padding: 0 }}>Register Free</button>
              <button onClick={() => openModal("admin")} style={{ background: "none", border: "none", color: "#5EEAD4", textAlign: "left", cursor: "pointer", padding: 0, fontWeight: 700 }}>Admin Login</button>
            </div>
          </div>
          <div>
            <div style={{ color: "#FFF", fontWeight: 700, marginBottom: 10, fontSize: 13.5 }}>Resources</div>
            <div style={{ display: "grid", gap: 6, fontSize: 13, color: "#94A3B8" }}>
              <span>Mock Tests &amp; PYQs</span>
              <span>Current Affairs</span>
              <span>Smart Notes &amp; Planner</span>
              <span>Refer &amp; Earn Wallet</span>
            </div>
          </div>
          <div>
            <div style={{ color: "#FFF", fontWeight: 700, marginBottom: 10, fontSize: 13.5 }}>Subscribe to Newsletter</div>
            <div style={{ display: "flex", gap: 6 }}>
              <input className="sv-input" style={{ background: "#0F172A", borderColor: "#1E293B", color: "#FFF" }} placeholder="Enter your email" value={newsletterEmail} onChange={(e) => setNewsletterEmail(e.target.value)} />
              <button className="sv-btn sv-btn-primary sv-btn-sm" onClick={() => { if (newsletterEmail) { setNewsletterMsg("Subscribed!"); setNewsletterEmail(""); } }}>Go</button>
            </div>
            {newsletterMsg && <div style={{ color: "#5EEAD4", fontSize: 12, marginTop: 6 }}>{newsletterMsg}</div>}
          </div>
        </div>
        <div style={{ maxWidth: 1200, margin: "24px auto 0", paddingTop: 16, borderTop: "1px solid #1E293B", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8, fontSize: 12, color: "#64748B" }}>
          <span>© 2026 STUDYVERSE AI. All Rights Reserved.</span>
          <span>Made with care in India • Privacy Policy • Terms</span>
        </div>
      </footer>

      {/* AUTH MODAL (Student Login / Student Register / Admin Login) */}
      {authModal && (
        <div className="sv-modal-backdrop" onClick={() => setAuthModal(null)}>
          <div className="sv-modal sv-fade-in" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <h3 style={{ fontSize: 22 }}>
                {authModal === "register" ? "Create Student Account" : authModal === "admin" ? "Admin Panel Login" : "Student Login"}
              </h3>
              <button onClick={() => setAuthModal(null)} style={{ background: "none", border: "none", cursor: "pointer" }}><IconClose size={20} /></button>
            </div>
            <p style={{ margin: "0 0 18px", fontSize: 13.5, color: "var(--sv-text-muted)" }}>
              {authModal === "admin"
                ? "Sirf Staff / Superuser accounts hi Admin Panel khol sakte hain."
                : "Login karne ke baad aapka complete Student Dashboard khulega."}
            </p>
            <form onSubmit={handleAuth} className="sv-grid" style={{ gap: 12 }}>
              {authModal === "register" && (
                <>
                  <div>
                    <label className="sv-label">Full Name</label>
                    <input className="sv-input" value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="e.g. Saheb Kumar" required />
                  </div>
                  <div>
                    <label className="sv-label">Preferred Language</label>
                    <select className="sv-select" value={language} onChange={(e) => setLanguage(e.target.value)}>
                      <option value="hi">Hindi / Hinglish</option>
                      <option value="en">English</option>
                    </select>
                  </div>
                </>
              )}
              <div>
                <label className="sv-label">Email Address</label>
                <input className="sv-input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder={authModal === "admin" ? "admin@studyverse.ai" : "student@example.com"} />
              </div>
              <div>
                <label className="sv-label">Password</label>
                <input className="sv-input" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Minimum 8 characters" />
              </div>
              {authError && <div className="sv-alert sv-alert-error">{authError}</div>}
              <button className="sv-btn sv-btn-primary" type="submit" disabled={authLoading}>
                {authLoading ? "Please wait..." : authModal === "register" ? "Create Account & Enter Dashboard" : authModal === "admin" ? "Sign In to Admin Panel" : "Login to Student Dashboard"}
              </button>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12.5 }}>
                {authModal !== "register" ? (
                  <button type="button" className="sv-btn sv-btn-ghost sv-btn-sm" onClick={() => openModal("register")}>New student? Register</button>
                ) : (
                  <button type="button" className="sv-btn sv-btn-ghost sv-btn-sm" onClick={() => openModal("login")}>Already registered? Login</button>
                )}
                {authModal !== "admin" ? (
                  <button type="button" className="sv-btn sv-btn-ghost sv-btn-sm" onClick={() => openModal("admin")}>Admin Login</button>
                ) : (
                  <button type="button" className="sv-btn sv-btn-ghost sv-btn-sm" onClick={() => openModal("login")}>Student Login</button>
                )}
              </div>
            </form>
          </div>
        </div>
      )}
      <style>{`@media (max-width: 900px) { .sv-pub-nav { display: none !important; } }`}</style>
    </div>
  );
};
