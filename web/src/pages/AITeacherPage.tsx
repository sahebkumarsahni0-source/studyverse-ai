import React, { useState } from "react";
import { api } from "../api/client";
import { IconSparkles, IconVolume } from "../components/Icons";
import { EmptyState, SectionHeader } from "../components/UIPrimitives";

type Question = {
  id: string;
  prompt_text: string;
  prompt_text_hi?: string;
  options: any;
  source_type_label?: string;
  verification_status?: string;
  topic_name?: string;
  chapter_name?: string;
};

interface StudentContext {
  selected_exam?: string;
  class_or_board?: string;
  selected_subjects?: string[];
  preferred_language?: string;
}

interface ChatMsg {
  role: "user" | "assistant";
  content: string;
  model_name?: string;
  is_simulated?: boolean;
  citations?: Array<{ title?: string; url?: string; source?: string }>;
}

function entries(raw: any): Array<{ key: string; text: string }> {
  if (Array.isArray(raw)) {
    return raw.map((x: any, i: number) =>
      typeof x === "string"
        ? { key: String.fromCharCode(65 + i), text: x }
        : { key: String(x.key || x.value || String.fromCharCode(65 + i)), text: String(x.text || x.label || x.value || "") }
    );
  }
  if (raw && typeof raw === "object") {
    return Object.entries(raw).map(([key, v]) => ({ key, text: String((v as any)?.text || v) }));
  }
  return [];
}

function getExplanationText(exp: any): string {
  if (!exp) return "Explanation saved in your teaching history.";
  if (typeof exp === "string") return exp;
  return String(exp.text || exp.summary || exp.reason || exp.message || exp.explanation || "Explanation recorded.");
}

export const AITeacherPage: React.FC<{ studentContext?: StudentContext }> = ({ studentContext }) => {
  const [mode, setMode] = useState<"tutor" | "quiz">("tutor");

  // Tutor (Ask AI + Live Search + RAG) state
  const [prompt, setPrompt] = useState("");
  const [language, setLanguage] = useState(studentContext?.preferred_language || "hi");
  const [level, setLevel] = useState("beginner");
  const [allowLiveSearch, setAllowLiveSearch] = useState(true);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [chatBusy, setChatBusy] = useState(false);
  const [chatError, setChatError] = useState("");

  // Structured Quiz (Part E) state
  const [examSlug, setExamSlug] = useState("");
  const [total, setTotal] = useState(5);
  const [sessionId, setSessionId] = useState("");
  const [question, setQuestion] = useState<Question | null>(null);
  const [selected, setSelected] = useState("");
  const [answerResult, setAnswerResult] = useState<any>(null);
  const [hint, setHint] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const profileLine = [
    studentContext?.class_or_board,
    studentContext?.selected_exam,
    studentContext?.selected_subjects?.length ? `Subjects: ${studentContext.selected_subjects.join(", ")}` : "",
  ].filter(Boolean).join(" | ");

  const sendTutorPrompt = async (customPrompt?: string) => {
    const raw = (customPrompt ?? prompt).trim();
    if (!raw) return;
    setChatBusy(true);
    setChatError("");

    const contextualPrompt = profileLine && !conversationId
      ? `[Student Profile: ${profileLine}]\n${raw}`
      : raw;

    setMessages((prev) => [...prev, { role: "user", content: raw }]);
    setPrompt("");
    try {
      const r = await api.post<any>("/api/v1/ai-teacher/ask/", {
        prompt: contextualPrompt,
        language,
        level,
        conversation_id: conversationId,
        allow_live_search: allowLiveSearch,
        use_rag: true,
      });
      if (r.success && r.data) {
        if (r.data.conversation_id) setConversationId(r.data.conversation_id);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: String(r.data.answer || "No response text returned."),
            model_name: r.data.model_name,
            is_simulated: Boolean(r.data.is_simulated),
            citations: Array.isArray(r.data.citations) ? r.data.citations : [],
          },
        ]);
      } else {
        setChatError(r.error?.message || "AI Teacher response nahi mil paya.");
      }
    } catch {
      setChatError("AI Teacher backend se connect nahi ho paya.");
    } finally {
      setChatBusy(false);
    }
  };

  const start = async () => {
    setBusy(true);
    setError("");
    setAnswerResult(null);
    try {
      const r = await api.post<any>("/api/v1/ai-teacher/sessions/start/", { exam_slug: examSlug, language, level, total_questions: total });
      if (r.success) {
        setSessionId(r.data.session_id);
        setQuestion(r.data.current_question);
        setSelected("");
      } else setError(r.error?.message || "No published syllabus-valid questions found. Use 'Personal AI Tutor' mode above for live AI + search teaching.");
    } catch {
      setError("AI Teacher session API unavailable.");
    } finally {
      setBusy(false);
    }
  };

  const getHint = async () => {
    if (!sessionId) return;
    setBusy(true);
    try {
      const r = await api.post<any>(`/api/v1/ai-teacher/sessions/${sessionId}/hint/`, {});
      if (r.success) setHint(r.data.hint || "");
      else setError(r.error?.message || "Hint unavailable");
    } catch {
      setError("Hint request failed");
    } finally {
      setBusy(false);
    }
  };

  const submit = async () => {
    if (!sessionId || !selected) return;
    setBusy(true);
    setError("");
    try {
      const r = await api.post<any>(`/api/v1/ai-teacher/sessions/${sessionId}/answer/`, { answer: selected });
      if (r.success) {
        setAnswerResult(r.data);
        setQuestion(r.data.next_question || null);
        setSelected("");
        setHint("");
      } else setError(r.error?.message || "Answer submit failed");
    } catch {
      setError("Answer API unavailable");
    } finally {
      setBusy(false);
    }
  };

  const speak = (text: string) => {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = language === "hi" ? "hi-IN" : "en-IN";
      window.speechSynthesis.speak(u);
    }
  };

  const explanationText = answerResult ? getExplanationText(answerResult.explanation) : "";
  const activeGoalLabel = studentContext?.class_or_board || studentContext?.selected_exam || "apni class";

  return (
    <div className="sv-fade-in sv-grid" style={{ gap: 16 }}>
      <div className="sv-card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
          <SectionHeader
            title="STUDYVERSE AI Teacher"
            subtitle={profileLine ? `Personalized for: ${profileLine}` : "Set your Class / Board / Exam in Dashboard or Settings for personalized teaching"}
          />
          <div style={{ display: "flex", gap: 8 }}>
            <button className={`sv-btn sv-btn-sm ${mode === "tutor" ? "sv-btn-primary" : ""}`} onClick={() => setMode("tutor")}>
              Personal AI Tutor (Live)
            </button>
            <button className={`sv-btn sv-btn-sm ${mode === "quiz" ? "sv-btn-primary" : ""}`} onClick={() => setMode("quiz")}>
              Verified Quiz Session
            </button>
          </div>
        </div>
        <div className="sv-grid-3" style={{ marginTop: 10 }}>
          <div>
            <label className="sv-label">Language</label>
            <select className="sv-select" value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="hi">Hindi / Hinglish</option>
              <option value="en">English</option>
            </select>
          </div>
          <div>
            <label className="sv-label">Level</label>
            <select className="sv-select" value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="beginner">Beginner (Basic se)</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          {mode === "tutor" ? (
            <div style={{ display: "flex", alignItems: "end" }}>
              <label style={{ display: "flex", gap: 8, alignItems: "center", fontSize: 13, cursor: "pointer", paddingBottom: 8 }}>
                <input type="checkbox" checked={allowLiveSearch} onChange={(e) => setAllowLiveSearch(e.target.checked)} />
                Use Live Web Search + RAG
              </label>
            </div>
          ) : (
            <div>
              <label className="sv-label">Exam slug (optional)</label>
              <input className="sv-input" value={examSlug} onChange={(e) => setExamSlug(e.target.value)} placeholder="e.g. bpsc, class-10" />
            </div>
          )}
        </div>
      </div>

      {mode === "tutor" && (
        <div className="sv-card sv-grid" style={{ gap: 14 }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {[
              `${activeGoalLabel} ka syllabus aur aaj ka study plan batao`,
              `${activeGoalLabel} ke 5 important questions aur answers do`,
              `${activeGoalLabel} ka ek important topic basic se samjhao`,
            ].map((chip) => (
              <button key={chip} className="sv-btn sv-btn-sm" disabled={chatBusy} onClick={() => void sendTutorPrompt(chip)}>
                {chip}
              </button>
            ))}
            {conversationId && (
              <button className="sv-btn sv-btn-sm" onClick={() => { setConversationId(undefined); setMessages([]); }}>
                New Chat
              </button>
            )}
          </div>

          {chatError && <div className="sv-alert sv-alert-warn">{chatError}</div>}

          <div className="sv-grid" style={{ gap: 10 }}>
            {messages.length === 0 ? (
              <EmptyState
                icon={<IconSparkles size={24} />}
                title={`Ask your AI Teacher for ${activeGoalLabel}`}
                description="Live AI + Web Search + RAG enabled. Note: agar Admin Panel me abhi koi real AI API key (Gemini/OpenAI/etc.) save nahi ki hai, to backend honestly fallback/simulated notice dikhayega."
              />
            ) : (
              messages.map((m, i) => (
                <div
                  key={i}
                  className="sv-card-subtle"
                  style={{
                    borderLeft: m.role === "assistant" ? "4px solid var(--sv-primary, #6D28D9)" : "4px solid #14B8A6",
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, marginBottom: 6 }}>
                    <strong>{m.role === "user" ? "You" : "AI Teacher"}</strong>
                    <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                      {m.role === "assistant" && m.is_simulated && (
                        <span className="sv-badge sv-badge-amber">No live API key configured</span>
                      )}
                      {m.role === "assistant" && m.model_name && (
                        <span className="sv-badge sv-badge-neutral">{m.model_name}</span>
                      )}
                      {m.role === "assistant" && (
                        <button className="sv-btn sv-btn-sm" onClick={() => speak(m.content)}>
                          <IconVolume size={13} /> Listen
                        </button>
                      )}
                    </div>
                  </div>
                  <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.6, fontSize: 14 }}>{m.content}</div>
                  {m.citations && m.citations.length > 0 && (
                    <div style={{ marginTop: 8, fontSize: 12, color: "var(--sv-text-muted)" }}>
                      <strong>Sources: </strong>
                      {m.citations.map((c, idx) => (
                        <span key={idx} style={{ marginRight: 10 }}>
                          {c.url ? <a href={c.url} target="_blank" rel="noreferrer">{c.title || c.source || c.url}</a> : (c.title || c.source)}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              void sendTutorPrompt();
            }}
            style={{ display: "flex", gap: 8 }}
          >
            <input
              className="sv-input"
              placeholder={`Apna sawaal ya chapter likhein (${activeGoalLabel})...`}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <button className="sv-btn sv-btn-primary" type="submit" disabled={chatBusy || !prompt.trim()}>
              {chatBusy ? "Thinking…" : "Ask AI"}
            </button>
          </form>
        </div>
      )}

      {mode === "quiz" && (
        <>
          <div className="sv-card">
            <div style={{ display: "flex", gap: 10, alignItems: "end", flexWrap: "wrap" }}>
              <div>
                <label className="sv-label">Questions</label>
                <input className="sv-input" type="number" min={1} max={25} value={total} onChange={(e) => setTotal(Math.max(1, Math.min(25, Number(e.target.value))))} />
              </div>
              <button className="sv-btn sv-btn-primary" disabled={busy} onClick={start}>Start Teaching Session</button>
              {sessionId && (
                <button className="sv-btn" onClick={() => { setSessionId(""); setQuestion(null); setAnswerResult(null); setHint(""); }}>
                  End / New Session
                </button>
              )}
            </div>
            {error && <div className="sv-alert sv-alert-warn" style={{ marginTop: 12 }}>{error}</div>}
          </div>

          {question && (
            <div className="sv-card">
              <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                <span className="sv-badge sv-badge-primary">{question.source_type_label || "Question"}</span>
                <span className="sv-badge sv-badge-neutral">{question.verification_status || "Status unknown"}</span>
              </div>
              <h3 style={{ marginTop: 16, lineHeight: 1.5 }}>{language === "hi" && question.prompt_text_hi ? question.prompt_text_hi : question.prompt_text}</h3>
              <p style={{ color: "var(--sv-text-muted)", fontSize: 12 }}>{question.topic_name} · {question.chapter_name}</p>
              <div className="sv-grid" style={{ marginTop: 14 }}>
                {entries(question.options).map((o) => (
                  <button key={o.key} className={`sv-btn ${selected === o.key ? "sv-btn-primary" : ""}`} style={{ textAlign: "left", justifyContent: "flex-start" }} onClick={() => setSelected(o.key)}>
                    {o.key}. {o.text}
                  </button>
                ))}
              </div>
              <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
                <button className="sv-btn" disabled={busy} onClick={getHint}>Get Hint</button>
                <button className="sv-btn sv-btn-teal" disabled={busy || !selected} onClick={submit}>Submit Answer</button>
              </div>
              {hint && <div className="sv-alert sv-alert-info" style={{ marginTop: 12 }}>{hint}</div>}
            </div>
          )}

          {answerResult && (
            <div className="sv-card">
              <h3>{answerResult.explanation?.is_correct ? "Correct! 🎉" : "Let's understand the mistake"}</h3>
              <p style={{ whiteSpace: "pre-wrap", lineHeight: 1.6 }}>{explanationText}</p>
              <p style={{ fontSize: 13, color: "var(--sv-text-muted)" }}>
                Learning outcome: {answerResult.explanation?.learning_outcome || answerResult.learning_outcome || "Recorded"} · {answerResult.answered_count}/{answerResult.total_questions}
              </p>
              <button className="sv-btn sv-btn-sm" onClick={() => speak(explanationText)}><IconVolume size={14} /> Listen explanation</button>
              {answerResult.session_status === "completed" && !question && (
                <div className="sv-alert sv-alert-success" style={{ marginTop: 12 }}>Session completed. Your attempts have been saved to your learning profile.</div>
              )}
            </div>
          )}

          {!question && !sessionId && (
            <div className="sv-card">
              <EmptyState icon={<IconSparkles size={24} />} title="Start a verified quiz session" description="Uses published syllabus-valid questions from the database. If no questions are published yet for this exam, switch to 'Personal AI Tutor (Live)' mode above." />
            </div>
          )}
        </>
      )}
    </div>
  );
};
