import React, { useEffect, useRef, useState } from "react";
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

interface SpeakLogEntry {
  who: "you" | "ai";
  text: string;
  speakable?: string;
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

function cleanTextForSpeech(raw: string): string {
  return raw.replace(/[*_#`~>]/g, " ").replace(/\s+/g, " ").trim().slice(0, 3500);
}

export const AITeacherPage: React.FC<{ studentContext?: StudentContext }> = ({ studentContext }) => {
  const [mode, setMode] = useState<"tutor" | "english" | "quiz">("tutor");

  // Voice-first controls (Browser SpeechRecognition + speechSynthesis)
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [isListening, setIsListening] = useState(false);
  const [voiceNotice, setVoiceNotice] = useState("");
  const recognitionRef = useRef<any>(null);

  // Tutor (Ask AI + Live Search + RAG) state
  const [prompt, setPrompt] = useState("");
  const [language, setLanguage] = useState(studentContext?.preferred_language || "hi");
  const [level, setLevel] = useState("beginner");
  const [allowLiveSearch, setAllowLiveSearch] = useState(true);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [chatBusy, setChatBusy] = useState(false);
  const [chatError, setChatError] = useState("");

  // Voice-First Spoken English Coach state
  const [skillsData, setSkillsData] = useState<Record<string, any> | null>(null);
  const [speakScenario, setSpeakScenario] = useState("job_interview");
  const [speakInput, setSpeakInput] = useState("");
  const [speakLog, setSpeakLog] = useState<SpeakLogEntry[]>([]);
  const [speakBusy, setSpeakBusy] = useState(false);
  const [speakConfidence, setSpeakConfidence] = useState<{ score: number; level: string } | null>(null);
  const [lessonScores, setLessonScores] = useState<Record<string, { score: number; spoken: string; feedback: string }>>({});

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

  useEffect(() => {
    if (mode === "english" && !skillsData) {
      api.get<Record<string, any>>("/api/v1/ai-teacher/skills/hub/").then((r) => {
        if (r.success && r.data) setSkillsData(r.data);
      });
    }
  }, [mode, skillsData]);

  useEffect(() => {
    return () => {
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {
          // ignore
        }
      }
    };
  }, []);

  const profileLine = [
    studentContext?.class_or_board,
    studentContext?.selected_exam,
    studentContext?.selected_subjects?.length ? `Subjects: ${studentContext.selected_subjects.join(", ")}` : "",
  ].filter(Boolean).join(" | ");

  const speak = (text: string, forcedLang?: string) => {
    if (!("speechSynthesis" in window)) return;
    const clean = cleanTextForSpeech(text);
    if (!clean) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(clean);
    u.lang = forcedLang || (language === "hi" ? "hi-IN" : "en-IN");
    u.rate = 0.96;
    window.speechSynthesis.speak(u);
  };

  const stopAudio = () => {
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  };

  const startBrowserMic = (langTag: string, onSpoken: (transcript: string) => void) => {
    const win = window as any;
    const SpeechRec = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (!SpeechRec) {
      setVoiceNotice("Is browser me direct Voice Mic supported nahi hai. Chrome/Edge ya Android App use karein.");
      return;
    }
    stopAudio();
    setVoiceNotice("");
    try {
      const rec = new SpeechRec();
      recognitionRef.current = rec;
      rec.lang = langTag;
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      setIsListening(true);
      rec.onresult = (event: any) => {
        const transcript = String(event?.results?.[0]?.[0]?.transcript || "").trim();
        setIsListening(false);
        if (transcript) {
          onSpoken(transcript);
        } else {
          setVoiceNotice("Aawaz clear nahi aayi — Mic dabakar phir se bolein.");
        }
      };
      rec.onerror = () => {
        setIsListening(false);
        setVoiceNotice("Mic permission allow karein aur dobara bolein.");
      };
      rec.onend = () => {
        setIsListening(false);
      };
      rec.start();
    } catch {
      setIsListening(false);
      setVoiceNotice("Mic start nahi ho paya — browser mic permission check karein.");
    }
  };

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
        const answerText = String(r.data.answer || "No response text returned.");
        if (r.data.conversation_id) setConversationId(r.data.conversation_id);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: answerText,
            model_name: r.data.model_name,
            is_simulated: Boolean(r.data.is_simulated),
            citations: Array.isArray(r.data.citations) ? r.data.citations : [],
          },
        ]);
        if (autoSpeak) {
          speak(answerText, language === "hi" ? "hi-IN" : "en-IN");
        }
      } else {
        setChatError(r.error?.message || "AI Teacher response nahi mil paya.");
      }
    } catch {
      setChatError("AI Teacher backend se connect nahi ho paya.");
    } finally {
      setChatBusy(false);
    }
  };

  const runSpeakingPractice = async (rawSentence: string) => {
    const sent = rawSentence.trim();
    if (!sent || speakBusy) return;
    const roleplays: any[] = skillsData?.speaking_roleplays || [];
    const activeRp = roleplays.find((rp) => rp.id === speakScenario);
    setSpeakLog((prev) => [...prev, { who: "you", text: sent }]);
    setSpeakInput("");
    setSpeakBusy(true);
    try {
      const r = await api.post<any>("/api/v1/ai-teacher/skills/speaking-partner/", {
        sentence: sent,
        topic: activeRp?.title || "Daily Conversation",
        scenario: speakScenario,
        preferred_language: language,
      });
      if (r.success && r.data) {
        const fullText = String(r.data.partner_reply || r.data.ai_reply || "Great effort!");
        const voiceText = String(r.data.ai_reply || r.data.corrected_english || fullText);
        setSpeakLog((prev) => [...prev, { who: "ai", text: fullText, speakable: voiceText }]);
        if (typeof r.data.confidence_score === "number") {
          setSpeakConfidence({
            score: r.data.confidence_score,
            level: String(r.data.confidence_level || "Good"),
          });
        }
        if (autoSpeak) speak(voiceText, "en-IN");
      } else {
        setVoiceNotice(r.error?.message || "Speaking Coach reply nahi mil paya.");
      }
    } catch {
      setVoiceNotice("Speaking Coach server se connect nahi ho paya.");
    } finally {
      setSpeakBusy(false);
    }
  };

  const checkListenRepeat = async (lesson: any, spokenText: string) => {
    setSpeakBusy(true);
    try {
      const r = await api.post<any>("/api/v1/ai-teacher/skills/speaking-partner/", {
        sentence: spokenText,
        topic: lesson.title || "Listen & Repeat",
        scenario: "listen_repeat",
        target_sentence: lesson.english,
        preferred_language: language,
      });
      if (r.success && r.data) {
        const score = Number(r.data.match_accuracy_pct ?? r.data.confidence_score ?? 0);
        const fb = String(r.data.hindi_feedback || "Achha prayas!");
        setLessonScores((prev) => ({ ...prev, [lesson.id]: { score, spoken: spokenText, feedback: fb } }));
        if (autoSpeak && r.data.ai_reply) speak(String(r.data.ai_reply), "en-IN");
      }
    } finally {
      setSpeakBusy(false);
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

  const explanationText = answerResult ? getExplanationText(answerResult.explanation) : "";
  const activeGoalLabel = studentContext?.class_or_board || studentContext?.selected_exam || "apni class";

  return (
    <div className="sv-fade-in sv-grid" style={{ gap: 16 }}>
      <div className="sv-card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
          <SectionHeader
            title="STUDYVERSE AI Teacher & Voice Coach"
            subtitle={profileLine ? `Personalized for: ${profileLine}` : "Bolkar ya likhkar poochein — AI bolkar samjhayega"}
          />
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button className={`sv-btn sv-btn-sm ${mode === "tutor" ? "sv-btn-primary" : ""}`} onClick={() => setMode("tutor")}>
              Personal AI Tutor (Voice + Live)
            </button>
            <button className={`sv-btn sv-btn-sm ${mode === "english" ? "sv-btn-primary" : ""}`} onClick={() => setMode("english")}>
              Voice English Coach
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
          {mode !== "quiz" ? (
            <div style={{ display: "flex", alignItems: "end", gap: 12, flexWrap: "wrap", paddingBottom: 6 }}>
              <label style={{ display: "flex", gap: 6, alignItems: "center", fontSize: 13, cursor: "pointer" }}>
                <input type="checkbox" checked={autoSpeak} onChange={(e) => { setAutoSpeak(e.target.checked); if (!e.target.checked) stopAudio(); }} />
                AI Bolkar Samjhaye
              </label>
              {mode === "tutor" && (
                <label style={{ display: "flex", gap: 6, alignItems: "center", fontSize: 13, cursor: "pointer" }}>
                  <input type="checkbox" checked={allowLiveSearch} onChange={(e) => setAllowLiveSearch(e.target.checked)} />
                  Live Web + RAG
                </label>
              )}
              <button type="button" className="sv-btn sv-btn-sm" onClick={stopAudio}>Stop Audio</button>
            </div>
          ) : (
            <div>
              <label className="sv-label">Exam slug (optional)</label>
              <input className="sv-input" value={examSlug} onChange={(e) => setExamSlug(e.target.value)} placeholder="e.g. bpsc, class-10" />
            </div>
          )}
        </div>
        {voiceNotice && <div className="sv-alert sv-alert-info" style={{ marginTop: 10 }}>{voiceNotice}</div>}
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
              <button className="sv-btn sv-btn-sm" onClick={() => { setConversationId(undefined); setMessages([]); stopAudio(); }}>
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
                description="Mic button dabakar seedha bolkar sawaal poochein ya niche type karein — AI Teacher Hindi/English me bolkar samjhayega."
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
            style={{ display: "flex", gap: 8, flexWrap: "wrap" }}
          >
            <button
              type="button"
              className="sv-btn sv-btn-teal"
              disabled={chatBusy || isListening}
              onClick={() => startBrowserMic(language === "hi" ? "hi-IN" : "en-IN", (spoken) => void sendTutorPrompt(spoken))}
            >
              {isListening ? "Sun raha hai..." : "Bolkar Poochein (Mic)"}
            </button>
            <input
              className="sv-input"
              style={{ flex: 1, minWidth: 200 }}
              placeholder={`Bolkar ya likhkar sawaal poochein (${activeGoalLabel})...`}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <button className="sv-btn sv-btn-primary" type="submit" disabled={chatBusy || !prompt.trim()}>
              {chatBusy ? "Thinking…" : "Ask AI"}
            </button>
          </form>
        </div>
      )}

      {mode === "english" && (
        <div className="sv-grid" style={{ gap: 16 }}>
          <div className="sv-card sv-grid" style={{ gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <div>
                <h3 style={{ margin: 0 }}>Voice-First AI English Speaking Coach</h3>
                <p style={{ margin: "4px 0 0", fontSize: 13, color: "var(--sv-text-muted)" }}>
                  Roleplay chunein, Mic dabayein aur bina jhijhak English bolein — AI grammar sudharega aur bolkar jawab dega.
                </p>
              </div>
              {speakConfidence && (
                <div className="sv-badge sv-badge-primary" style={{ fontSize: 13, padding: "6px 12px" }}>
                  Confidence: {speakConfidence.score}% ({speakConfidence.level})
                </div>
              )}
            </div>

            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {(skillsData?.speaking_roleplays || []).map((rp: any) => (
                <button
                  key={rp.id}
                  className={`sv-btn sv-btn-sm ${speakScenario === rp.id ? "sv-btn-primary" : ""}`}
                  onClick={() => {
                    setSpeakScenario(rp.id);
                    setSpeakLog([{ who: "ai", text: `${rp.title}\n${rp.ai_starter}\nHint: ${rp.hindi_hint}`, speakable: rp.ai_starter }]);
                    if (autoSpeak) speak(rp.ai_starter, "en-IN");
                  }}
                >
                  {rp.title}
                </button>
              ))}
            </div>

            <div className="sv-grid" style={{ gap: 8 }}>
              {speakLog.map((item, idx) => (
                <div
                  key={idx}
                  className="sv-card-subtle"
                  style={{ borderLeft: item.who === "you" ? "4px solid #2563EB" : "4px solid #16A34A" }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <strong>{item.who === "you" ? "You (Spoken)" : "AI English Coach"}</strong>
                    {item.who === "ai" && (
                      <button className="sv-btn sv-btn-sm" onClick={() => speak(item.speakable || item.text, "en-IN")}>
                        <IconVolume size={13} /> Listen
                      </button>
                    )}
                  </div>
                  <div style={{ whiteSpace: "pre-wrap", marginTop: 4, fontSize: 14 }}>{item.text}</div>
                </div>
              ))}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                void runSpeakingPractice(speakInput);
              }}
              style={{ display: "flex", gap: 8, flexWrap: "wrap" }}
            >
              <button
                type="button"
                className="sv-btn sv-btn-teal"
                disabled={speakBusy || isListening}
                onClick={() => startBrowserMic("en-IN", (spoken) => void runSpeakingPractice(spoken))}
              >
                {isListening ? "Sun raha hai... Bolein" : "Tap Mic — Bolkar English Practice"}
              </button>
              <input
                className="sv-input"
                style={{ flex: 1, minWidth: 200 }}
                placeholder="Ya English sentence likhein (e.g. I am prepare for Bihar Police exam)"
                value={speakInput}
                onChange={(e) => setSpeakInput(e.target.value)}
              />
              <button className="sv-btn sv-btn-primary" type="submit" disabled={speakBusy || !speakInput.trim()}>
                {speakBusy ? "Checking..." : "Practice"}
              </button>
            </form>
          </div>

          <div className="sv-card sv-grid" style={{ gap: 10 }}>
            <h3 style={{ margin: 0 }}>Listen & Repeat (Hindi to English Voice Practice)</h3>
            {(skillsData?.hindi_to_english || []).map((l: any) => {
              const sc = lessonScores[l.id];
              return (
                <div key={l.id} className="sv-card-subtle">
                  <strong>{l.title} ({l.level})</strong>
                  <div style={{ fontSize: 13, marginTop: 4 }}>Hindi: {l.hindi}</div>
                  <div style={{ fontSize: 14, fontWeight: 700, color: "#15803D", marginTop: 4 }}>English: {l.english}</div>
                  <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 2 }}>Tip: {l.grammar_tip}</div>
                  <div style={{ display: "flex", gap: 8, marginTop: 8, flexWrap: "wrap" }}>
                    <button className="sv-btn sv-btn-sm" onClick={() => speak(l.english, "en-IN")}>
                      <IconVolume size={13} /> Sunen (Listen)
                    </button>
                    <button
                      className="sv-btn sv-btn-sm sv-btn-teal"
                      disabled={isListening || speakBusy}
                      onClick={() => startBrowserMic("en-IN", (spoken) => void checkListenRepeat(l, spoken))}
                    >
                      {isListening ? "Sun raha hai..." : "Bolkar Check Karein (Match %)"}
                    </button>
                  </div>
                  {sc && (
                    <div className="sv-alert sv-alert-success" style={{ marginTop: 8 }}>
                      <strong>Match: {sc.score}%</strong> | Aapne bola: "{sc.spoken}" — {sc.feedback}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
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
              <h3>{answerResult.explanation?.is_correct ? "Correct!" : "Let's understand the mistake"}</h3>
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
              <EmptyState icon={<IconSparkles size={24} />} title="Start a verified quiz session" description="Uses published syllabus-valid questions from the database. If no questions are published yet for this exam, switch to 'Personal AI Tutor' mode above." />
            </div>
          )}
        </>
      )}
    </div>
  );
};
