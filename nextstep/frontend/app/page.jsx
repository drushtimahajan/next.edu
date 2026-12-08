"use client";
// Single-page demo shell: role login -> student / mentor / admin views. API base set via NEXT_PUBLIC_API.
import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LineChart, Line } from "recharts";
const API = process.env.NEXT_PUBLIC_API || "http://localhost:8000";
const j = (p, body) => fetch(API + p, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {}).then(r => r.json());
const Card = ({ children, c = "" }) => <div className={`rounded-2xl bg-white dark:bg-slate-800 shadow p-4 ${c}`}>{children}</div>;
const Ring = ({ v }) => { const r = 40, C = 2 * Math.PI * r; return (
  <svg width="100" height="100"><circle cx="50" cy="50" r={r} stroke="#cbd5e1" strokeWidth="8" fill="none" />
    <circle cx="50" cy="50" r={r} stroke="#6366f1" strokeWidth="8" fill="none" strokeDasharray={C} strokeDashoffset={C * (1 - v / 100)} strokeLinecap="round" transform="rotate(-90 50 50)" />
    <text x="50" y="56" textAnchor="middle" className="fill-current text-xl font-bold">{v}</text></svg>); };
const Loading = () => <div className="animate-pulse h-24 rounded-2xl bg-slate-200 dark:bg-slate-700" />;

function Student({ u }) {
  const [f, setF] = useState(), [att, setAtt] = useState([]), [prog, setProg] = useState([]), [added, setAdded] = useState({});
  const [mq, setMq] = useState(), [ans, setAns] = useState(""), [res, setRes] = useState();
  const load = () => { j(`/student/${u.id}/feed`).then(setF); j(`/student/${u.id}/attendance`).then(setAtt); j(`/student/${u.id}/progress`).then(setProg); };
  useEffect(() => { load(); j("/mock/question").then(setMq); }, []);
  if (!f) return <Loading />;
  const submit = async () => { setRes(await j("/mock/answer", { sid: u.id, question: mq.question, answer: ans })); load(); };
  return (<div className="grid gap-4 md:grid-cols-3">
    <Card><h2 className="font-semibold">Placement Readiness</h2><Ring v={f.readiness.score} />
      {Object.entries(f.readiness.breakdown).map(([k, v]) => <div key={k} className="text-sm flex justify-between"><span>{k}</span><b>{v}</b></div>)}
      <p className="mt-2 text-sm font-medium">Top 3 actions</p>{f.readiness.top_actions.map(a => <p key={a} className="text-sm">• {a}</p>)}
      <p className="mt-3 text-sm">Workload: <b>{f.workload.level}</b> ({f.workload.hours}h)</p></Card>
    <div className="md:col-span-2 grid gap-3"><h2 className="font-semibold">This week's Next Best Actions</h2>
      {f.actions.map((a, i) => <Card key={i}><div className="flex justify-between gap-2"><div><b>{a.title}</b><p className="text-sm opacity-70">{a.reason} · ~{a.mins} min</p></div>
        <button onClick={() => setAdded({ ...added, [i]: 1 })} className="h-9 shrink-0 rounded-lg bg-indigo-600 px-3 text-sm text-white">{added[i] ? "Added ✓" : "Add to calendar"}</button></div></Card>)}</div>
    <Card><h2 className="font-semibold">Attendance predictor (75%)</h2>{att.map(a => <p key={a.subject} className="text-sm">{a.subject}: {a.pct}% — {a.need ? `attend next ${a.need}` : `can skip ${a.can_bunk}`}</p>)}</Card>
    <Card c="md:col-span-2"><h2 className="font-semibold">Weekly progress</h2><ResponsiveContainer height={160}><LineChart data={prog}><XAxis dataKey="week" /><YAxis /><Tooltip /><Line dataKey="score" stroke="#6366f1" /></LineChart></ResponsiveContainer></Card>
    <Card c="md:col-span-3"><h2 className="font-semibold">AI Mock Interview</h2><p className="my-2">{mq?.question}</p>
      <textarea value={ans} onChange={e => setAns(e.target.value)} className="w-full rounded-lg border p-2 dark:bg-slate-700" rows={4} />
      <button onClick={submit} className="mt-2 rounded-lg bg-indigo-600 px-4 py-2 text-white">Submit answer</button>
      {res && <p className="mt-2 text-sm whitespace-pre-line">Score {res.score} · Readiness {res.readiness_before} → <b>{res.readiness_after}</b>{"\n"}{res.feedback}</p>}</Card></div>);
}
function Mentor({ u }) {
  const [m, setM] = useState(); const [sent, setSent] = useState({});
  useEffect(() => { j(`/mentor/${u.id}/mentees`).then(setM); }, []);
  if (!m) return <Loading />;
  const col = { red: "bg-red-500", yellow: "bg-yellow-400", green: "bg-green-500" };
  return <div className="grid gap-3">{m.map(s => <Card key={s.id}><div className="flex items-center justify-between gap-2">
    <div className="flex items-center gap-3"><span className={`h-3 w-3 rounded-full ${col[s.status]}`} /><div><b>{s.name}</b><p className="text-sm opacity-70">Att {s.attendance}% · {s.missed} pending · readiness {s.score}{s.intervention && ` · ${s.intervention}`}</p></div></div>
    {s.status !== "green" && <button onClick={async () => { await j("/nudge", { student_id: s.id, text: "Hi! Let's get you back on track this week." }); setSent({ ...sent, [s.id]: 1 }); }} className="rounded-lg bg-indigo-600 px-3 py-1 text-sm text-white">{sent[s.id] ? "Sent ✓" : "Send nudge"}</button>}</div></Card>)}</div>;
}
function Admin() {
  const [a, setA] = useState(); useEffect(() => { j("/admin/analytics").then(setA); }, []);
  if (!a) return <Loading />;
  const dist = Object.entries(a.distribution).map(([k, v]) => ({ k, v }));
  return <div className="grid gap-4 md:grid-cols-2"><Card><h2>Avg readiness</h2><p className="text-4xl font-bold">{a.avg_readiness}</p></Card>
    <Card><h2>Top skill gaps</h2>{a.top_gaps.map(g => <p key={g.name}>{g.name}: {g.avg}</p>)}</Card>
    <Card><h2>Department attendance</h2><ResponsiveContainer height={180}><BarChart data={a.dept_attendance}><XAxis dataKey="b" /><YAxis /><Tooltip /><Bar dataKey="pct" fill="#6366f1" /></BarChart></ResponsiveContainer></Card>
    <Card><h2>Readiness distribution</h2><ResponsiveContainer height={180}><BarChart data={dist}><XAxis dataKey="k" /><YAxis /><Tooltip /><Bar dataKey="v" fill="#10b981" /></BarChart></ResponsiveContainer></Card></div>;
}
export default function Home() {
  const [u, setU] = useState(), [dark, setDark] = useState(false);
  useEffect(() => { document.documentElement.classList.toggle("dark", dark); }, [dark]);
  const demo = { Student: "student@demo.edu", Mentor: "mentor@demo.edu", Admin: "admin@demo.edu" };
  return (<main className="mx-auto max-w-5xl p-4"><header className="mb-4 flex items-center justify-between">
    <h1 className="text-2xl font-bold text-indigo-600">Nextstep.edu</h1>
    <div className="flex gap-2">{u && <button onClick={() => setU(null)} className="text-sm underline">Switch role</button>}<button onClick={() => setDark(!dark)}>{dark ? "☀️" : "🌙"}</button></div></header>
    {!u ? <Card><h2 className="mb-3 font-semibold">Demo login</h2><div className="flex flex-wrap gap-2">{Object.entries(demo).map(([k, e]) => <button key={k} onClick={async () => setU(await j("/login", { email: e }))} className="rounded-lg bg-indigo-600 px-4 py-2 text-white">{k}</button>)}</div></Card>
      : u.role === "student" ? <Student u={u} /> : u.role === "mentor" ? <Mentor u={u} /> : <Admin />}</main>);
}
