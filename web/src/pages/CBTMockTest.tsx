import React, { useEffect, useState } from "react";
import { api } from "../api/client";
import { IconClock, IconClipboard, IconTrophy } from "../components/Icons";
import { ProgressRing, EmptyState, SectionHeader } from "../components/UIPrimitives";

type TestTemplate = { id:string; title:string; test_mode:string; duration_minutes:number; marks_per_correct:string; negative_marks:string };
type TestQuestion = { question_id:string; prompt_text:string; options:any };

function optionEntries(raw:any): Array<{key:string;text:string}> {
  if (Array.isArray(raw)) return raw.map((v:any,i:number)=> typeof v === "string" ? {key:String.fromCharCode(65+i),text:v} : {key:String(v.key || v.value || String.fromCharCode(65+i)),text:String(v.text || v.label || v.value || "")});
  if (raw && typeof raw === "object") return Object.entries(raw).map(([key,value])=>({key,text:String((value as any)?.text || value)}));
  return [];
}

export const CBTMockTest: React.FC = () => {
  const [templates,setTemplates]=useState<TestTemplate[]>([]);
  const [attemptId,setAttemptId]=useState("");
  const [questions,setQuestions]=useState<TestQuestion[]>([]);
  const [answers,setAnswers]=useState<Record<string,string>>({});
  const [secondsLeft,setSecondsLeft]=useState(0);
  const [result,setResult]=useState<any>(null);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [selectedTemplate,setSelectedTemplate]=useState("");

  const loadTests=async()=>{setBusy(true);setError("");try{const r=await api.get<any>("/api/v1/mock-tests/");if(r.success){setTemplates(r.data.mock_tests||[]);if(r.data.mock_tests?.[0])setSelectedTemplate(r.data.mock_tests[0].id);}else setError(r.error?.message||"Published tests load nahi hue.");}catch{setError("Backend se connect nahi ho paya.");}finally{setBusy(false);}};
  useEffect(()=>{void loadTests();},[]);
  useEffect(()=>{if(!attemptId||result||secondsLeft<=0)return;const t=window.setInterval(()=>setSecondsLeft(s=>Math.max(0,s-1)),1000);return()=>window.clearInterval(t);},[attemptId,result,secondsLeft>0]);
  useEffect(()=>{if(attemptId&&secondsLeft===0&&!result){void submit();}},[secondsLeft]);

  const start=async()=>{if(!selectedTemplate)return;setBusy(true);setError("");try{const r=await api.post<any>(`/api/v1/mock-tests/${selectedTemplate}/start/`,{});if(r.success){setAttemptId(r.data.attempt_id);setQuestions(r.data.questions||[]);setAnswers({});setResult(null);const t=templates.find(x=>x.id===selectedTemplate);setSecondsLeft((t?.duration_minutes||60)*60);}else setError(r.error?.message||"Test start nahi hua. Published template aur questions check karein.");}catch{setError("Test start karne ke liye backend unavailable hai.");}finally{setBusy(false);}};
  const submit=async()=>{if(!attemptId||result||busy)return;setBusy(true);try{const r=await api.post<any>(`/api/v1/mock-tests/attempts/${attemptId}/submit/`,{answers});if(r.success)setResult(r.data);else setError(r.error?.message||"Test submit nahi hua.");}catch{setError("Submit API connection failed.");}finally{setBusy(false);}};
  const recover=async(id:string)=>{setBusy(true);try{const r=await api.get<any>(`/api/v1/mock-tests/attempts/${id}/recover/`);if(r.success&&r.data.status==="in_progress"){setAttemptId(id);setQuestions(r.data.questions||[]);setAnswers(r.data.saved_answers||{});setSecondsLeft(r.data.remaining_seconds||0);}else setError("Attempt recover nahi ho sakta; status submitted/expired hai.");}catch{setError("Recovery API unavailable.");}finally{setBusy(false);}};
  const fmt=(s:number)=>`${String(Math.floor(s/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`;

  if(result)return <div className="sv-card sv-fade-in"><div style={{textAlign:"center"}}><span className="sv-badge sv-badge-teal"><IconTrophy size={14}/> Test Submitted</span><h2 style={{marginTop:12}}>Your Result</h2><ProgressRing percent={Number(result.percentage)||0} size={130} stroke={12} color="#14B8A6" label="Score"/><div className="sv-grid-3" style={{marginTop:20}}>{[["Correct",result.correct_count],["Wrong",result.wrong_count],["Unanswered",result.unanswered_count],["Score",result.raw_score],["Maximum",result.max_score],["Percentage",`${result.percentage}%`]].map(([k,v])=><div className="sv-card-subtle" key={String(k)}><strong style={{fontSize:22}}>{String(v)}</strong><div>{String(k)}</div></div>)}</div><button className="sv-btn sv-btn-primary" style={{marginTop:20}} onClick={()=>{setAttemptId("");setQuestions([]);setResult(null);setAnswers({});void loadTests();}}>Back to Tests</button></div></div>;

  if(!attemptId)return <div className="sv-card sv-fade-in"><SectionHeader title="CBT Mock Test Engine" subtitle="Published backend test templates only — no demo questions"/>{error&&<div className="sv-alert sv-alert-warn">{error}</div>}{busy&&<p>Loading tests…</p>}{templates.length?<><label className="sv-label">Choose test</label><select className="sv-select" value={selectedTemplate} onChange={e=>setSelectedTemplate(e.target.value)}>{templates.map(t=><option key={t.id} value={t.id}>{t.title} · {t.test_mode} · {t.duration_minutes} min</option>)}</select><button className="sv-btn sv-btn-primary" style={{marginTop:12}} disabled={busy||!selectedTemplate} onClick={start}>Start Real Mock Test</button></>:<EmptyState title="No published mock tests yet" description="Admin must publish a MockTestTemplate and attach approved questions. Demo/sample questions are intentionally not shown."/>}<div style={{marginTop:20}}><label className="sv-label">Recover interrupted attempt (Attempt ID)</label><input className="sv-input" id="recover-attempt-id" placeholder="Paste saved attempt UUID"/><button className="sv-btn sv-btn-sm" style={{marginTop:8}} onClick={()=>{const el=document.getElementById("recover-attempt-id") as HTMLInputElement|null;if(el?.value.trim())void recover(el.value.trim());}}>Recover Test</button></div></div>;

  const current=questions[0];
  return <div className="sv-card sv-fade-in"><div style={{display:"flex",justifyContent:"space-between",alignItems:"center",gap:12,marginBottom:16}}><div><h3><IconClipboard size={18}/> Live CBT Attempt</h3><small>Server-authoritative attempt · {questions.length} questions</small></div><span className="sv-badge sv-badge-amber"><IconClock size={14}/> {fmt(secondsLeft)}</span></div>{error&&<div className="sv-alert sv-alert-warn">{error}</div>}{questions.map((q,i)=><div className="sv-card-subtle" key={q.question_id} style={{marginBottom:12}}><strong>Q{i+1}. {q.prompt_text}</strong><div className="sv-grid" style={{marginTop:10}}>{optionEntries(q.options).map(o=><label key={o.key} style={{display:"flex",gap:8,alignItems:"center",padding:8}}><input type="radio" name={q.question_id} checked={answers[q.question_id]===o.key} onChange={()=>setAnswers(a=>({...a,[q.question_id]:o.key}))}/>{o.key}. {o.text}</label>)}</div></div>)}<button className="sv-btn sv-btn-teal" disabled={busy} onClick={submit}>{busy?"Submitting…":"Submit Test"}</button></div>;
};
