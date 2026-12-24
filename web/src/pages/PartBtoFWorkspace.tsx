import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import { EmptyState, SectionHeader } from "../components/UIPrimitives";

type Tab = "diagnostic" | "planner" | "revision" | "questions" | "performance" | "reports";
type Obj = Record<string, any>;

const humanLabel = (key: string) =>
  key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

const formatValue = (v: any): string => {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v === "boolean") return v ? "Yes" : "No";
  if (Array.isArray(v)) {
    if (!v.length) return "None";
    return v.map((item) => (typeof item === "object" ? item?.name || item?.title || item?.label || item?.text || "—" : String(item))).join(", ");
  }
  if (typeof v === "number") return String(v);
  if (typeof v === "string") return v.replace(/_/g, " ");
  return "—";
};

const KeyValueCard: React.FC<{ title: string; data: Obj; emptyText?: string }> = ({ title, data, emptyText = "No data yet" }) => {
  const entries = Object.entries(data || {}).filter(([, v]) => v !== undefined);
  return (
    <div className="sv-card-subtle">
      <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>{title}</div>
      {entries.length ? (
        <div className="sv-grid" style={{ gap: 6 }}>
          {entries.map(([k, v]) => (
            <div key={k} style={{ display: "flex", justifyContent: "space-between", gap: 10, fontSize: 13, borderBottom: "1px solid var(--sv-border)", paddingBottom: 4 }}>
              <span style={{ color: "var(--sv-text-muted)" }}>{humanLabel(k)}</span>
              <strong style={{ textAlign: "right", overflowWrap: "anywhere" }}>
                {v && typeof v === "object" && !Array.isArray(v)
                  ? Object.entries(v).length
                    ? Object.entries(v).map(([sk, sv]) => `${humanLabel(sk)}: ${formatValue(sv)}`).join(" · ")
                    : "None"
                  : formatValue(v)}
              </strong>
            </div>
          ))}
        </div>
      ) : (
        <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>{emptyText}</p>
      )}
    </div>
  );
};

export const PartBtoFWorkspace: React.FC<{ initialTab?: Tab }> = ({ initialTab = "performance" }) => {
  const [tab, setTab] = useState<Tab>(initialTab);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [examSlug, setExamSlug] = useState("");
  const [exams, setExams] = useState<Obj[]>([]);
  const [profile, setProfile] = useState<Obj | null>(null);
  const [assessment, setAssessment] = useState("");
  const [diagnosticQuestion, setDiagnosticQuestion] = useState<Obj | null>(null);
  const [diagnosticResult, setDiagnosticResult] = useState<Obj | null>(null);
  const [diagnosticAnswer, setDiagnosticAnswer] = useState("");
  const [diagnosticFeedback, setDiagnosticFeedback] = useState("");
  const [diagnosticAnswered, setDiagnosticAnswered] = useState(0);
  const [diagnosticTarget, setDiagnosticTarget] = useState(0);
  const [diagnosticQuestionStartedAt, setDiagnosticQuestionStartedAt] = useState(Date.now());
  const [dashboard, setDashboard] = useState<Obj | null>(null);
  const [recommendations, setRecommendations] = useState<Obj[]>([]);
  const [plan, setPlan] = useState<Obj | null>(null);
  const [revisions, setRevisions] = useState<Obj[]>([]);
  const [questions, setQuestions] = useState<Obj[]>([]);
  const [reports, setReports] = useState<Obj[]>([]);
  const [minutes, setMinutes] = useState(180);

  const loadTab = useCallback(async () => {
    setBusy(true); setMessage("");
    try {
      if (tab === "diagnostic") {
        const [p, e] = await Promise.all([api.get<Obj>("/api/v1/personalization/profile/"), api.get<Obj>("/api/v1/exam-intelligence/exams/")]);
        if (p.success) setProfile(p.data);
        if (e.success) { const list = e.data.exams || []; setExams(list); if (!examSlug && list[0]) setExamSlug(list[0].slug); }
      } else if (tab === "planner") {
        const r = await api.get<Obj>("/api/v1/study-planner/today/"); if (r.success) setPlan(r.data.plan); else setMessage(r.error?.message || "Planner data unavailable");
      } else if (tab === "revision") {
        const r = await api.get<Obj>("/api/v1/study-planner/revisions/due/"); if (r.success) setRevisions(r.data.revisions || []); else setMessage(r.error?.message || "Revision data unavailable");
      } else if (tab === "questions") {
        if (!examSlug) { const e = await api.get<Obj>("/api/v1/exam-intelligence/exams/"); if (e.success && e.data.exams?.[0]) setExamSlug(e.data.exams[0].slug); }
        const r = examSlug ? await api.get<Obj>(`/api/v1/exam-intelligence/exams/${encodeURIComponent(examSlug)}/questions/important/`) : null;
        if (r?.success) setQuestions(r.data.questions || []); else setMessage(r?.error?.message || "Select an exam with published questions.");
      } else if (tab === "performance") {
        const [d, r] = await Promise.all([api.get<Obj>("/api/v1/analytics/dashboard/"), api.get<Obj>("/api/v1/analytics/recommendations/")]);
        if (d.success) setDashboard(d.data.dashboard); else setMessage(d.error?.message || "Dashboard unavailable");
        if (r.success) setRecommendations(r.data.recommendations || []);
      } else if (tab === "reports") {
        const r = await api.get<Obj>("/api/v1/analytics/reports/"); if (r.success) setReports(r.data.reports || []); else setMessage(r.error?.message || "Reports unavailable");
      }
    } catch { setMessage("Backend se connect nahi ho paya. Django server aur login session check karein."); }
    finally { setBusy(false); }
  }, [tab, examSlug]);

  useEffect(() => { void loadTab(); }, [loadTab]);
  useEffect(() => { if (diagnosticQuestion) setDiagnosticQuestionStartedAt(Date.now()); }, [diagnosticQuestion]);

  const startDiagnostic = async () => {
    if (!examSlug) { setMessage("Pehle exam select karein."); return; }
    setBusy(true); setMessage("");
    try {
      const r = await api.post<Obj>("/api/v1/personalization/diagnostic/start/", { exam_slug: examSlug });
      if (r.success) { setAssessment(r.data.assessment_id); setDiagnosticResult(null); setDiagnosticQuestion(r.data.current_question || null); setDiagnosticAnswer(""); setDiagnosticFeedback(""); setDiagnosticAnswered(0); setDiagnosticTarget(Number(r.data.target_question_count || 0)); setMessage("Diagnostic started with published questions. Your answers are checked by the backend."); }
      else setMessage(r.error?.message || "Diagnostic start nahi hua.");
    } catch { setMessage("Diagnostic API se connection fail hua."); }
    finally { setBusy(false); }
  };

  const submitDiagnosticAnswer = async () => {
    if (!assessment || !diagnosticQuestion || !diagnosticAnswer) { setMessage("Select an answer first."); return; }
    setBusy(true); setMessage("");
    try {
      const r = await api.post<Obj>(`/api/v1/personalization/diagnostic/${assessment}/answer/`, {
        question_key: diagnosticQuestion.question_key, answer: diagnosticAnswer,
        time_taken_seconds: Math.max(0, Math.round((Date.now() - diagnosticQuestionStartedAt) / 1000)),
      });
      if (!r.success) { setMessage(r.error?.message || "Answer could not be submitted."); return; }
      setDiagnosticAnswered((n) => n + 1);
      setDiagnosticFeedback(r.data.is_correct ? "Correct answer!" : "Not quite. The system recorded the correct result and will adapt the next question.");
      setDiagnosticAnswer("");
      if (r.data.is_complete || !r.data.next_question) {
        const done = await api.post<Obj>(`/api/v1/personalization/diagnostic/${assessment}/complete/`, {});
        if (done.success) { setDiagnosticResult(done.data); setDiagnosticQuestion(null); setMessage("Diagnostic completed. Your mastery baseline and recommendations are saved."); }
        else setMessage(done.error?.message || "Answers saved, but report generation failed.");
      } else setDiagnosticQuestion(r.data.next_question);
    } catch { setMessage("Diagnostic answer API unavailable."); }
    finally { setBusy(false); }
  };

  const generatePlan = async () => {
    setBusy(true); setMessage("");
    try { const r = await api.post<Obj>("/api/v1/study-planner/generate/", { available_minutes: minutes }); if (r.success) { setPlan(r.data.plan); setMessage("Adaptive plan backend se generate hua."); } else setMessage(r.error?.message || "Plan generate nahi hua."); }
    catch { setMessage("Planner API connection failed."); } finally { setBusy(false); }
  };

  const createReport = async (period: "weekly" | "monthly") => {
    setBusy(true); setMessage("");
    try { const r = await api.post<Obj>(`/api/v1/analytics/reports/${period}/`, {}); if (r.success) { setMessage(`${period} report backend par generate ho gayi.`); await loadTab(); } else setMessage(r.error?.message || "Report generate nahi hui."); }
    catch { setMessage("Report API connection failed."); } finally { setBusy(false); }
  };

  const completeTask = async (id: string) => {
    const r = await api.post<Obj>(`/api/v1/study-planner/tasks/${id}/complete/`, {});
    if (r.success) await loadTab(); else setMessage(r.error?.message || "Task update nahi hua.");
  };

  const overall: Obj = dashboard?.overall_preparation || {};
  const subjects: Obj[] = Array.isArray(dashboard?.subjects) ? dashboard!.subjects : [];
  const strongTopics: string[] = Array.isArray(dashboard?.strong_topics) ? dashboard!.strong_topics : [];
  const weakTopics: string[] = Array.isArray(dashboard?.weak_topics) ? dashboard!.weak_topics : [];
  const planner: Obj = dashboard?.planner || {};
  const mocks: Obj = dashboard?.mock_tests || {};
  const perfIntel: Obj = dashboard?.performance_intelligence || {};
  const repeatedMistakes: any[] = Array.isArray(perfIntel?.repeated_mistakes) ? perfIntel.repeated_mistakes : [];
  const rootCauses: Obj = perfIntel?.root_cause_breakdown && typeof perfIntel.root_cause_breakdown === "object" ? perfIntel.root_cause_breakdown : {};

  return <div className="sv-fade-in sv-grid" style={{ gap: 16 }}>
    <div className="sv-card">
      <SectionHeader title="STUDYVERSE Learning & Intelligence" subtitle="Live student-specific data from Parts B–F backend engines" />
      <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
        {([ ["diagnostic","Diagnostic"],["planner","Adaptive Planner"],["revision","Spaced Revision"],["questions","Important Questions"],["performance","Performance"],["reports","Reports"] ] as Array<[Tab,string]>).map(([id,label]) => <button key={id} className={`sv-btn sv-btn-sm ${tab===id?"sv-btn-primary":""}`} onClick={()=>setTab(id)}>{label}</button>)}
      </div>
      {message && <div className="sv-alert sv-alert-info" style={{ marginTop: 12 }}>{message}</div>}
      {busy && <p style={{ color:"var(--sv-text-muted)", marginTop:12 }}>Loading / processing…</p>}
    </div>

    {tab === "diagnostic" && <div className="sv-card">
      <SectionHeader title="Diagnostic Baseline" subtitle="Student-specific assessment and mastery profile" />
      <div className="sv-grid-2">
        <div><label className="sv-label">Exam</label><select className="sv-select" value={examSlug} onChange={e=>setExamSlug(e.target.value)}><option value="">Select exam</option>{exams.map(e=><option key={e.slug} value={e.slug}>{e.name}</option>)}</select></div>
        <div style={{ display:"flex", alignItems:"end" }}><button className="sv-btn sv-btn-primary" disabled={busy} onClick={startDiagnostic}>Start Diagnostic</button></div>
      </div>
      {profile && (
        <div className="sv-grid-2" style={{ marginTop: 14, gap: 12 }}>
          <KeyValueCard
            title="Student Study Profile"
            data={{
              target_exam: profile.target_exam || profile.exam_name || profile.exam_slug,
              class_or_level: profile.class_level || profile.current_level || profile.level,
              board: profile.board,
              preferred_language: profile.preferred_language || profile.language,
              daily_study_minutes: profile.daily_study_minutes,
              exam_date: profile.exam_date,
              selected_subjects: profile.selected_subjects || profile.subjects,
            }}
            emptyText="Complete your profile setup to personalize diagnostics."
          />
          <KeyValueCard
            title="Mastery Summary"
            data={{
              learning_speed: profile.learning_speed || profile.estimated_learning_speed,
              overall_accuracy_pct: profile.overall_accuracy_pct ?? profile.accuracy_pct,
              strong_topics: profile.strong_topics,
              weak_topics: profile.weak_topics,
              diagnostic_completed: profile.diagnostic_completed,
            }}
            emptyText="Start a diagnostic assessment to generate your mastery baseline."
          />
        </div>
      )}
      {diagnosticQuestion && <div className="sv-card-subtle" style={{ marginTop:12 }}><div style={{display:"flex",justifyContent:"space-between",gap:8,flexWrap:"wrap"}}><strong>Question {diagnosticAnswered + 1}{diagnosticTarget ? ` of ${diagnosticTarget}` : ""}</strong><small>{String(diagnosticQuestion.subject_name || "")} · {String(diagnosticQuestion.chapter_name || "")} · {String(diagnosticQuestion.difficulty || "")}</small></div><h3 style={{marginTop:12}}>{diagnosticQuestion.prompt_text_hi || diagnosticQuestion.prompt_text}</h3><div className="sv-grid" style={{gap:8,marginTop:12}}>{(diagnosticQuestion.options || []).map((o:any,i:number)=>{const key=String(o.key || String.fromCharCode(65+i)); const label=String(o.text_hi || o.text || o.label || o.value || o); return <button type="button" key={key} className={`sv-btn ${diagnosticAnswer===key?"sv-btn-primary":""}`} style={{textAlign:"left"}} onClick={()=>setDiagnosticAnswer(key)}>{key}. {label}</button>;})}</div><button className="sv-btn sv-btn-primary" style={{marginTop:12}} disabled={busy || !diagnosticAnswer} onClick={submitDiagnosticAnswer}>Submit answer</button>{diagnosticFeedback && <p style={{marginTop:10}}>{diagnosticFeedback}</p>}<small>Assessment ID: {assessment}</small></div>}
      {diagnosticResult && <div className="sv-card-subtle" style={{marginTop:12}}><h3>Diagnostic Result</h3><p>Accuracy: {String(diagnosticResult.actual_accuracy_pct)}% · Questions: {String(diagnosticResult.total_questions)} · Learning speed: {String(diagnosticResult.estimated_learning_speed)}</p><p>Weak areas: {(diagnosticResult.weak_topics || []).join(", ") || "Insufficient evidence / none detected"}</p><p>Strong areas: {(diagnosticResult.strong_topics || []).join(", ") || "Insufficient evidence / none detected"}</p></div>}
    </div>}

    {tab === "planner" && <div className="sv-card"><SectionHeader title="Adaptive Daily Study Plan" subtitle="Generated from student profile, weaknesses and available time" />
      <div style={{display:"flex",gap:10,alignItems:"end",flexWrap:"wrap",marginBottom:14}}><div><label className="sv-label">Available minutes</label><input className="sv-input" type="number" min={15} max={720} value={minutes} onChange={e=>setMinutes(Number(e.target.value))}/></div><button className="sv-btn sv-btn-primary" onClick={generatePlan} disabled={busy}>Generate / Refresh Plan</button></div>
      {plan ? <><h3>{plan.title || "Today's plan"}</h3><p>{plan.strategy_phase || ""} · {plan.total_allocated_minutes || 0} minutes</p>{(plan.tasks || []).map((t:Obj)=><div key={t.id} className="sv-card-subtle" style={{marginTop:8,display:"flex",justifyContent:"space-between",gap:10,alignItems:"center"}}><div><strong>{t.title}</strong><div style={{fontSize:12,color:"var(--sv-text-muted)"}}>{t.subject_name} · {t.chapter_name} · {t.estimated_minutes} min · {t.reason_text}</div></div><button className="sv-btn sv-btn-sm" disabled={t.status==="completed"} onClick={()=>completeTask(t.id)}>{t.status==="completed"?"Completed":"Complete"}</button></div>)}</> : <EmptyState title="No plan loaded" description="Generate today's adaptive plan. If no exam/profile exists, complete profile setup first."/>}
    </div>}

    {tab === "revision" && <div className="sv-card"><SectionHeader title="Spaced-Repetition Revision" subtitle="Due revisions from the SM-2 scheduler" />{revisions.length ? revisions.map(r=><div key={r.id} className="sv-card-subtle" style={{marginBottom:8}}><strong>{r.subject_name || r.entity_type} · {r.chapter_name || r.entity_id}</strong><p style={{margin:0,fontSize:13}}>Due: {r.next_review_date} · Interval: {r.interval_days} days</p></div>):<EmptyState title="No revisions due" description="Revision schedules appear after learning/question attempts are recorded."/>}</div>}

    {tab === "questions" && <div className="sv-card"><SectionHeader title="Important Questions & Verified PYQs" subtitle="Only published, authorized, syllabus-valid backend records"/><div style={{marginBottom:12}}><select className="sv-select" value={examSlug} onChange={e=>setExamSlug(e.target.value)}><option value="">Select exam</option>{exams.map(e=><option key={e.slug} value={e.slug}>{e.name}</option>)}</select><button className="sv-btn sv-btn-sm" style={{marginLeft:8}} onClick={loadTab}>Load questions</button></div>{questions.length ? questions.map(q=><div key={q.id} className="sv-card-subtle" style={{marginBottom:8}}><strong>{q.prompt_text}</strong><p style={{fontSize:12,color:"var(--sv-text-muted)"}}>{q.subject_name} · {q.chapter_name} · {q.source_type_label} · {q.verification_status}</p>{Array.isArray(q.options)&&q.options.map((o:any,i:number)=><div key={i}>{String.fromCharCode(65+i)}. {typeof o==="string"?o:String(o?.text_hi || o?.text || o?.label || o?.value || "—")}</div>)}</div>):<EmptyState title="No verified questions available" description="This is an honest empty state; an administrator must publish syllabus-valid questions first."/>}</div>}

    {tab === "performance" && <div className="sv-card">
      <SectionHeader title="Performance & Readiness" subtitle="Backend-calculated readiness; insufficient data remains explicit"/>
      {dashboard ? <>
        <div className="sv-grid-3" style={{ gap: 12 }}>
          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginBottom: 4 }}>Readiness Score</div>
            <strong style={{ fontSize: 22 }}>
              {overall.readiness_score !== null && overall.readiness_score !== undefined
                ? `${overall.readiness_score}%`
                : "Insufficient data"}
            </strong>
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 6 }}>
              {overall.calculation_method || "Requires at least 5 combined teaching/mock-test data points."}
            </div>
            <div style={{ fontSize: 12, marginTop: 8 }}>
              Accuracy: <strong>{overall.learning_accuracy_pct != null ? `${overall.learning_accuracy_pct}%` : "—"}</strong> · Attempts: <strong>{overall.total_attempts ?? 0}</strong>
            </div>
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 2 }}>
              Study time: {overall.study_time_minutes ?? 0} min · Phase: {overall.strategy_phase ? formatValue(overall.strategy_phase) : "—"}
              {overall.days_to_exam != null ? ` · ${overall.days_to_exam} days to exam` : ""}
            </div>
          </div>

          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginBottom: 4 }}>Study Planner</div>
            <strong style={{ fontSize: 22 }}>
              {planner.completed_tasks ?? 0} / {planner.total_tasks ?? 0} tasks
            </strong>
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 6 }}>
              Completion rate: <strong>{planner.completion_rate_pct != null ? `${planner.completion_rate_pct}%` : "0%"}</strong>
            </div>
            <div style={{ fontSize: 12, marginTop: 8 }}>
              Today's tasks: <strong>{planner.today_tasks_count ?? 0}</strong> · Pending revisions: <strong>{planner.pending_revisions ?? 0}</strong>
            </div>
          </div>

          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginBottom: 4 }}>Mock Tests</div>
            <strong style={{ fontSize: 22 }}>{mocks.count ?? 0} completed</strong>
            <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginTop: 6 }}>
              Improvement: <strong>{mocks.improvement_delta_pct != null ? `${mocks.improvement_delta_pct}%` : "Insufficient data"}</strong>
            </div>
            <div style={{ fontSize: 12, marginTop: 8 }}>
              Recent attempts: <strong>{Array.isArray(mocks.recent) ? mocks.recent.length : 0}</strong>
            </div>
          </div>
        </div>

        <div className="sv-grid-3" style={{ gap: 12, marginTop: 12 }}>
          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>Subjects</div>
            {subjects.length ? (
              <div className="sv-grid" style={{ gap: 6 }}>
                {subjects.map((s, i) => (
                  <div key={i} style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                    <span>{s.subject_name || "Subject"}</span>
                    <strong>{s.accuracy_pct != null ? `${s.accuracy_pct}%` : "—"} {s.classification ? `(${formatValue(s.classification)})` : ""}</strong>
                  </div>
                ))}
              </div>
            ) : <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>No subject attempts recorded yet.</p>}
          </div>

          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>Strong Topics</div>
            {strongTopics.length ? (
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {strongTopics.map((t, i) => <span key={i} className="sv-badge sv-badge-success">{t}</span>)}
              </div>
            ) : <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>No strong topics identified yet.</p>}
          </div>

          <div className="sv-card-subtle">
            <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>Weak Topics</div>
            {weakTopics.length ? (
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {weakTopics.map((t, i) => <span key={i} className="sv-badge sv-badge-warning">{t}</span>)}
              </div>
            ) : <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>No weak topics identified yet.</p>}
          </div>
        </div>

        <div className="sv-card-subtle" style={{ marginTop: 12 }}>
          <div style={{ fontSize: 12, fontWeight: 700, color: "var(--sv-text-muted)", marginBottom: 8 }}>Performance Intelligence</div>
          {repeatedMistakes.length || Object.keys(rootCauses).length ? (
            <div className="sv-grid-2" style={{ gap: 12 }}>
              <div>
                <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginBottom: 4 }}>Repeated Mistakes</div>
                {repeatedMistakes.length ? (
                  <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13 }}>
                    {repeatedMistakes.map((m, i) => <li key={i}>{typeof m === "string" ? m : (m.topic || m.title || m.label || "Mistake")}</li>)}
                  </ul>
                ) : <p style={{ margin: 0, fontSize: 13 }}>None detected yet.</p>}
              </div>
              <div>
                <div style={{ fontSize: 12, color: "var(--sv-text-muted)", marginBottom: 4 }}>Root Cause Breakdown</div>
                {Object.keys(rootCauses).length ? (
                  <div className="sv-grid" style={{ gap: 4, fontSize: 13 }}>
                    {Object.entries(rootCauses).map(([k, v]) => (
                      <div key={k} style={{ display: "flex", justifyContent: "space-between" }}>
                        <span>{humanLabel(k)}</span><strong>{formatValue(v)}</strong>
                      </div>
                    ))}
                  </div>
                ) : <p style={{ margin: 0, fontSize: 13 }}>No root-cause patterns recorded yet.</p>}
              </div>
            </div>
          ) : (
            <p style={{ margin: 0, fontSize: 13, color: "var(--sv-text-muted)" }}>No repeated mistakes or root-cause patterns recorded yet.</p>
          )}
        </div>

        <h3 style={{marginTop:18}}>Recommendations</h3>
        {recommendations.length ? recommendations.map((r,i)=><div key={r.id || i} className="sv-card-subtle" style={{marginTop:8}}><strong>{r.title || r.target_type || "Recommendation"}</strong><p style={{margin:"4px 0 0"}}>{r.reason_text || r.reason || "No reason supplied"}</p></div>) : <EmptyState title="No recommendations yet" description="Recommendations are generated from real student progress."/>}
      </> : <EmptyState title="No performance data" description="Complete diagnostic and practice activities to build your readiness profile."/>}
    </div>}

    {tab === "reports" && <div className="sv-card">
      <SectionHeader title="Weekly & Monthly Reports" subtitle="Generate and view reports from saved performance data"/>
      <div style={{display:"flex",gap:8,marginBottom:14}}>
        <button className="sv-btn sv-btn-primary" disabled={busy} onClick={()=>createReport("weekly")}>Generate Weekly</button>
        <button className="sv-btn" disabled={busy} onClick={()=>createReport("monthly")}>Generate Monthly</button>
      </div>
      {reports.length ? reports.map(r => {
        const s: Obj = r.summary && typeof r.summary === "object" ? r.summary : {};
        return (
          <div key={r.id} className="sv-card-subtle" style={{marginBottom:10}}>
            <div style={{display:"flex",justifyContent:"space-between",gap:8,flexWrap:"wrap",marginBottom:8}}>
              <strong>{humanLabel(String(r.report_type || "Report"))}</strong>
              <small style={{color:"var(--sv-text-muted)"}}>{String(r.created_at || "")}</small>
            </div>
            {Object.keys(s).length ? (
              <div className="sv-grid-3" style={{gap:8}}>
                {Object.entries(s).map(([k, v]) => (
                  <div key={k} style={{fontSize:13}}>
                    <div style={{fontSize:11,color:"var(--sv-text-muted)"}}>{humanLabel(k)}</div>
                    <strong>{formatValue(v)}</strong>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{margin:0,fontSize:13,color:"var(--sv-text-muted)"}}>No report summary fields recorded.</p>
            )}
          </div>
        );
      }) : <EmptyState title="No saved reports" description="Generate a weekly or monthly report when sufficient activity is available."/>}
    </div>}
  </div>;
};
