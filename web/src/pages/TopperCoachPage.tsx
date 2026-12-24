import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import { IconBook, IconCalendar, IconCheck, IconSparkles, IconTrophy, IconVolume } from "../components/Icons";
import { EmptyState, SectionHeader, StatCard } from "../components/UIPrimitives";

type Obj = Record<string, any>;

export const TopperCoachPage: React.FC<{ onOpenOnboarding: () => void }> = ({ onOpenOnboarding }) => {
  const [overview, setOverview] = useState<Obj | null>(null);
  const [loading, setLoading] = useState(true);
  const [subject, setSubject] = useState("");
  const [topic, setTopic] = useState("");
  const [language, setLanguage] = useState("hi");
  const [level, setLevel] = useState("beginner");
  const [message, setMessage] = useState("");

  // Step 1: AI Lesson state
  const [lessonBusy, setLessonBusy] = useState(false);
  const [lesson, setLesson] = useState<Obj | null>(null);

  // Step 2: AI Practice Quiz (one-question-at-a-time)
  const [quizBusy, setQuizBusy] = useState(false);
  const [quizId, setQuizId] = useState<string | null>(null);
  const [quizQuestions, setQuizQuestions] = useState<Obj[]>([]);
  const [quizIndex, setQuizIndex] = useState(0);
  const [selectedAns, setSelectedAns] = useState("");
  const [showHint, setShowHint] = useState(false);
  const [answerFeedback, setAnswerFeedback] = useState<Obj | null>(null);
  const [quizNotice, setQuizNotice] = useState("");

  // Step 3: Auto Daily Study Plan
  const [planBusy, setPlanBusy] = useState(false);

  const loadOverview = async () => {
    setLoading(true);
    try {
      const r = await api.get<Obj>("/api/v1/ai-teacher/coach/overview/");
      if (r.success && r.data) {
        setOverview(r.data);
        if (!subject && r.data.recommended_subject) {
          setSubject(String(r.data.recommended_subject));
        }
      }
    } catch {
      setMessage("AI Topper Coach backend se connect nahi ho paya.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadOverview();
  }, []);

  const teachMeNow = async (saveToNotes = false) => {
    setLessonBusy(true);
    setMessage("");
    try {
      const r = await api.post<Obj>("/api/v1/ai-teacher/coach/lesson/", {
        subject,
        topic: topic.trim() || "Important Exam Concepts",
        language,
        level,
        save_to_notes: saveToNotes,
      });
      if (r.success && r.data) {
        setLesson(r.data);
        if (r.data.saved_note_id) setMessage("Lesson aapke My Notes mein save ho gaya!");
      } else {
        setMessage(r.error?.message || "Lesson generate nahi ho paya.");
      }
    } catch {
      setMessage("Lesson API connect nahi ho payi.");
    } finally {
      setLessonBusy(false);
    }
  };

  const startPractice = async () => {
    setQuizBusy(true);
    setQuizNotice("");
    setAnswerFeedback(null);
    setSelectedAns("");
    setShowHint(false);
    try {
      const r = await api.post<Obj>("/api/v1/ai-teacher/coach/practice/generate/", {
        subject,
        topic: topic.trim() || "Important Chapter Concepts",
        count: 5,
        language,
        level,
      });
      if (r.success && r.data) {
        if (!r.data.provider_configured || !Array.isArray(r.data.questions) || !r.data.questions.length) {
          setQuizId(null);
          setQuizQuestions([]);
          setQuizNotice(r.data.message || "Live AI provider configured nahi hai.");
        } else {
          setQuizId(r.data.quiz_id);
          setQuizQuestions(r.data.questions);
          setQuizIndex(0);
        }
      } else {
        setQuizNotice(r.error?.message || "Practice quiz generate nahi hua.");
      }
    } catch {
      setQuizNotice("Practice quiz API unavailable.");
    } finally {
      setQuizBusy(false);
    }
  };

  const submitAnswer = async () => {
    if (!quizId || !selectedAns) return;
    setQuizBusy(true);
    try {
      const r = await api.post<Obj>(`/api/v1/ai-teacher/coach/practice/${quizId}/answer/`, {
        question_index: quizIndex,
        answer: selectedAns,
      });
      if (r.success && r.data) {
        setAnswerFeedback(r.data);
        void loadOverview();
      } else {
        setQuizNotice(r.error?.message || "Answer submit nahi hua.");
      }
    } catch {
      setQuizNotice("Answer submit API failed.");
    } finally {
      setQuizBusy(false);
    }
  };

  const nextQuestion = () => {
    setAnswerFeedback(null);
    setSelectedAns("");
    setShowHint(false);
    setQuizIndex((i) => i + 1);
  };

  const autoGeneratePlan = async () => {
    setPlanBusy(true);
    setMessage("");
    try {
      const mins = Number(overview?.profile?.daily_study_minutes || 120);
      const r = await api.post<Obj>("/api/v1/study-planner/generate/", { available_minutes: mins });
      if (r.success) {
        setMessage("Aaj ka Adaptive Topper Study Plan automatically generate ho gaya! Study Planner tab mein dekhein.");
        void loadOverview();
      } else {
        setMessage(r.error?.message || "Study plan generate nahi ho paya.");
      }
    } catch {
      setMessage("Planner API unavailable.");
    } finally {
      setPlanBusy(false);
    }
  };

  const speak = (text: string) => {
    if ("speechSynthesis" in window && text) {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = language === "hi" ? "hi-IN" : "en-IN";
      window.speechSynthesis.speak(u);
    }
  };

  const profile: Obj = overview?.profile || {};
  const subjects: string[] = Array.isArray(profile.selected_subjects) ? profile.selected_subjects : [];
  const masteryRows: Obj[] = Array.isArray(overview?.subject_mastery) ? overview!.subject_mastery : [];
  const currentQ = quizQuestions[quizIndex] || null;
  const goalLabel = [profile.class_or_board, profile.selected_exam].filter(Boolean).join(" · ") || "Not set yet";

  return (
    <div className="sv-fade-in sv-grid" style={{ gap: 16 }}>
      {/* Topper Coach Hero Banner */}
      <div
        style={{
          background: "var(--sv-gradient-brand)",
          color: "#FFF",
          borderRadius: "var(--sv-radius-lg)",
          padding: 22,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 14,
        }}
      >
        <div>
          <span style={{ fontSize: 12, fontWeight: 700, opacity: 0.9, letterSpacing: 0.5 }}>AUTONOMOUS AI TOPPER COACH</span>
          <h2 style={{ margin: "6px 0 4px", fontSize: 22 }}>{overview?.next_step?.title || "Aapka Personal AI Topper Plan"}</h2>
          <p style={{ margin: 0, fontSize: 13.5, opacity: 0.92 }}>
            {overview?.next_step?.description || "AI aapki class aur weak topics ke hisaab se khud lesson, practice test aur daily plan chalayega."}
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button
            className="sv-btn sv-btn-sm"
            style={{ background: "rgba(255,255,255,0.2)", color: "#FFF", border: "none" }}
            onClick={onOpenOnboarding}
          >
            Change Class / Exam
          </button>
          <button
            className="sv-btn sv-btn-sm"
            style={{ background: "#FFF", color: "#4C1D95", border: "none", fontWeight: 700 }}
            disabled={planBusy}
            onClick={() => void autoGeneratePlan()}
          >
            {planBusy ? "Generating..." : "Auto-Build Today's Plan"}
          </button>
        </div>
      </div>

      {/* Honest AI Provider Status Notice */}
      {!loading && overview && !overview.ai_provider_ready && (
        <div className="sv-alert sv-alert-warn">
          <strong>Live AI Key Required:</strong> Admin Panel → <em>Centralized API Manager</em> mein abhi koi active AI API key (jaise Gemini ya OpenAI) save nahi hai. Key save karte hi live AI lessons, live web search aur unlimited AI practice MCQs automatically chalne lagenge.
        </div>
      )}

      {message && <div className="sv-alert sv-alert-info">{message}</div>}

      {/* Summary KPIs */}
      <div className="sv-grid-4">
        <StatCard label="Class & Target Exam" value={goalLabel} sub="Personalized curriculum" icon={<IconTrophy size={18} />} accent="primary" />
        <StatCard
          label="AI Engine Status"
          value={overview?.ai_provider_ready ? `Live (${overview.active_ai_provider})` : "Key Needed"}
          sub={overview?.ai_provider_ready ? "Auto teaching active" : "Add key in Admin Panel"}
          icon={<IconSparkles size={18} />}
          accent={overview?.ai_provider_ready ? "teal" : "amber"}
        />
        <StatCard label="Focus Subject" value={overview?.recommended_subject || "General"} sub="Auto-picked by AI" icon={<IconBook size={18} />} accent="blue" />
        <StatCard label="Due Revisions" value={overview?.due_revisions_count ?? 0} sub="SM-2 Spaced Revision" icon={<IconCalendar size={18} />} accent="amber" />
      </div>

      {/* Controls Card: Pick Subject/Topic (1 click) */}
      <div className="sv-card">
        <SectionHeader title="Step 1 & 2: AI Se Padho + Practice Test Do" subtitle="Apna subject choose karein — baaki sab AI khud sambhalega" />
        {subjects.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 12 }}>
            {subjects.map((s) => (
              <button key={s} type="button" className={`sv-btn sv-btn-sm ${subject === s ? "sv-btn-primary" : ""}`} onClick={() => setSubject(s)}>
                {s}
              </button>
            ))}
          </div>
        )}
        <div className="sv-grid-4" style={{ gap: 10 }}>
          <div>
            <label className="sv-label">Subject</label>
            <input className="sv-input" value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="e.g. Science, Maths" />
          </div>
          <div>
            <label className="sv-label">Chapter / Topic (Optional)</label>
            <input className="sv-input" value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="e.g. Trigonometry, Light" />
          </div>
          <div>
            <label className="sv-label">Language</label>
            <select className="sv-select" value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="hi">Hindi / Hinglish</option>
              <option value="en">English</option>
            </select>
          </div>
          <div>
            <label className="sv-label">Difficulty</label>
            <select className="sv-select" value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="beginner">Beginner (Basic se)</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Topper Level</option>
            </select>
          </div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 14 }}>
          <button className="sv-btn sv-btn-primary" disabled={lessonBusy} onClick={() => void teachMeNow(false)}>
            {lessonBusy ? "AI Padha Raha Hai…" : "1. AI Se Padho (Teach Me Now)"}
          </button>
          <button className="sv-btn" disabled={lessonBusy} onClick={() => void teachMeNow(true)}>
            Teach & Save to Notes
          </button>
          <button className="sv-btn sv-btn-teal" disabled={quizBusy} onClick={() => void startPractice()}>
            {quizBusy ? "Generating Quiz…" : "2. Start 5-Question AI Practice"}
          </button>
        </div>
      </div>

      {/* Lesson Output */}
      {lesson && (
        <div className="sv-card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
            <div>
              <h3 style={{ margin: 0 }}>{lesson.subject} — {lesson.topic}</h3>
              <small style={{ color: "var(--sv-text-muted)" }}>{lesson.goal} · {lesson.source_label}</small>
            </div>
            <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
              {lesson.is_simulated && <span className="sv-badge sv-badge-amber">No live API key</span>}
              <button className="sv-btn sv-btn-sm" onClick={() => speak(lesson.lesson_text)}>
                <IconVolume size={14} /> Listen Lesson
              </button>
            </div>
          </div>
          <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.7, marginTop: 14, fontSize: 14.5 }}>{lesson.lesson_text}</div>
          {Array.isArray(lesson.citations) && lesson.citations.length > 0 && (
            <div style={{ marginTop: 12, fontSize: 12.5, color: "var(--sv-text-muted)" }}>
              <strong>Live Sources: </strong>
              {lesson.citations.map((c: Obj, i: number) => (
                <span key={i} style={{ marginRight: 10 }}>
                  {c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.title || c.source || c.url}</a> : (c.title || c.source)}
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {/* One-Question-at-a-Time AI Practice Quiz */}
      {(quizNotice || currentQ) && (
        <div className="sv-card">
          <SectionHeader title="AI Practice Test (One Question at a Time)" subtitle="AI-Generated Practice (Not Official PYQ) · Answers auto-update your Weak/Strong Topics" />
          {quizNotice && <div className="sv-alert sv-alert-warn">{quizNotice}</div>}
          {currentQ && (
            <div className="sv-card-subtle">
              <div style={{ display: "flex", justifyContent: "space-between", gap: 8, flexWrap: "wrap" }}>
                <strong>Question {quizIndex + 1} of {quizQuestions.length}</strong>
                <span className="sv-badge sv-badge-primary">{currentQ.source_type_label}</span>
              </div>
              <h3 style={{ marginTop: 12, lineHeight: 1.5 }}>{currentQ.prompt}</h3>
              <div className="sv-grid" style={{ gap: 8, marginTop: 12 }}>
                {(currentQ.options || []).map((o: Obj) => (
                  <button
                    key={o.key}
                    type="button"
                    className={`sv-btn ${selectedAns === o.key ? "sv-btn-primary" : ""}`}
                    style={{ textAlign: "left", justifyContent: "flex-start" }}
                    disabled={Boolean(answerFeedback)}
                    onClick={() => setSelectedAns(o.key)}
                  >
                    {o.key}. {o.text}
                  </button>
                ))}
              </div>
              <div style={{ display: "flex", gap: 8, marginTop: 14, flexWrap: "wrap" }}>
                {!answerFeedback && (
                  <>
                    <button className="sv-btn sv-btn-sm" onClick={() => setShowHint((h) => !h)}>
                      {showHint ? "Hide Hint" : "Show Hint"}
                    </button>
                    <button className="sv-btn sv-btn-teal" disabled={quizBusy || !selectedAns} onClick={() => void submitAnswer()}>
                      Submit Answer
                    </button>
                  </>
                )}
              </div>
              {showHint && currentQ.hint && <div className="sv-alert sv-alert-info" style={{ marginTop: 10 }}>Hint: {currentQ.hint}</div>}
              {answerFeedback && (
                <div className="sv-card-subtle" style={{ marginTop: 14, borderLeft: answerFeedback.is_correct ? "4px solid #059669" : "4px solid #DC2626" }}>
                  <strong>{answerFeedback.is_correct ? "Sahi Jawaab! 🎉" : `Galat Jawaab — Correct Option: ${answerFeedback.correct_key}`}</strong>
                  <p style={{ margin: "6px 0", fontSize: 13.5 }}>{answerFeedback.explanation}</p>
                  <small style={{ color: "var(--sv-text-muted)" }}>
                    Score: {answerFeedback.correct_count}/{answerFeedback.answered_count} · Your Subject Mastery has been updated automatically.
                  </small>
                  <div style={{ marginTop: 10 }}>
                    {answerFeedback.next_index !== null && answerFeedback.next_index !== undefined ? (
                      <button className="sv-btn sv-btn-primary sv-btn-sm" onClick={nextQuestion}>Next Question →</button>
                    ) : (
                      <div className="sv-alert sv-alert-success">Quiz Complete! Final Score: {answerFeedback.correct_count}/{answerFeedback.total_questions}</div>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Live Subject Mastery Tracker */}
      <div className="sv-card">
        <SectionHeader title="Auto-Tracked Subject Mastery" subtitle="AI Coach har practice answer ke baad aapke weak aur strong subjects khud track karta hai" />
        {masteryRows.length ? (
          <div className="sv-grid-3" style={{ gap: 10 }}>
            {masteryRows.map((m, i) => (
              <div key={i} className="sv-card-subtle">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <strong>{m.subject_name}</strong>
                  <span className={`sv-badge ${m.classification === "strong" ? "sv-badge-success" : m.classification === "weak" ? "sv-badge-warning" : "sv-badge-neutral"}`}>
                    {m.classification}
                  </span>
                </div>
                <div style={{ fontSize: 20, fontWeight: 800, marginTop: 6 }}>{m.accuracy_pct}%</div>
                <small style={{ color: "var(--sv-text-muted)" }}>{m.correct}/{m.attempts} correct</small>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState icon={<IconCheck size={22} />} title="No mastery records yet" description="AI Practice questions solve karte hi aapka weak/strong subject tracker automatically bhar jayega." />
        )}
      </div>
    </div>
  );
};
