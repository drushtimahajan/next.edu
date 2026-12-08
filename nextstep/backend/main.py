"""Nextstep.edu API. FastAPI + SQLite. Run: uvicorn main:app --reload
Scoring/prioritisation is rule-based (engine section); the LLM only explains/evaluates."""
import os, sqlite3, random, math, re
from datetime import date, timedelta
from fastapi import FastAPI, Body
from fastapi.middleware.cors import CORSMiddleware

DB = "nextstep.db"
app = FastAPI(title="Nextstep.edu")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
def q(sql, a=(), one=False):
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    r = [dict(x) for x in c.execute(sql, a).fetchall()]; c.commit(); c.close()
    return (r[0] if r else None) if one else r

# ---------- schema + seed ----------
def init():
    if os.path.exists(DB): return
    c = sqlite3.connect(DB)
    c.executescript("""
    CREATE TABLE users(id INTEGER PRIMARY KEY, name, email, role, branch, year, goal, mentor_id, skills, free_slots);
    CREATE TABLE subjects(id INTEGER PRIMARY KEY, student_id, name, score REAL, attended INT, total INT, exam_date TEXT);
    CREATE TABLE deadlines(id INTEGER PRIMARY KEY, student_id, title, due TEXT, done INT DEFAULT 0);
    CREATE TABLE prep(student_id PRIMARY KEY, dsa REAL, aptitude REAL, coding REAL, comm REAL, mock REAL);
    CREATE TABLE events(id INTEGER PRIMARY KEY, title, tag, day TEXT, slot TEXT, kind);
    CREATE TABLE nudges(id INTEGER PRIMARY KEY, student_id, text, sent TEXT);
    CREATE TABLE notes(student_id, text);""")
    random.seed(7); today = date.today()
    c.execute("INSERT INTO users VALUES(1,'Asha Rao','student@demo.edu','student','CSE',3,'Backend Developer',101,'Python,SQL','Mon 18-20,Wed 17-19,Sat 10-13')")
    for i, n in enumerate(["Dr. Mehta", "Prof. Iyer", "Dr. Khan"]):
        c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,?,?)", (101+i, n, f"mentor{i+1}@demo.edu" if i else "mentor@demo.edu", "mentor", "CSE", 0, "", 0, "", ""))
    c.execute("INSERT INTO users VALUES(200,'Admin','admin@demo.edu','admin','',0,'',0,'','')")
    names = "Ravi Meera Karan Sana Dev Isha Neil Tara Omar Pia Arjun Zoya Kabir Anya Veer Riya Yash Nila Sam Diya Rohan Esha Jay Kiara Manav Lina Hari Mina Tej".split()
    brs = ["CSE", "ECE", "MECH", "IT"]; subs = ["DBMS", "OS", "DSA", "Maths", "CN"]
    for k in range(30):
        sid = 1 if k == 0 else 1000+k
        if k: c.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?,?,?)", (sid, f"{names[k-1]} {chr(65+k%26)}.", f"s{k}@demo.edu", "student", random.choice(brs), random.randint(2, 4), random.choice(["Backend Developer", "Data Analyst", "Frontend Developer"]), 101+k % 3, "Python", "Tue 17-19,Thu 16-18"))
        risky = k in (0, 3, 7, 12, 18)  # demo at-risk students (Asha included)
        for j, s in enumerate(subs):
            tot = 40; att = random.randint(18, 26) if risky and j < 3 else random.randint(31, 38)
            sc = random.randint(35, 55) if risky and j == 1 else random.randint(55, 92)
            c.execute("INSERT INTO subjects(student_id,name,score,attended,total,exam_date) VALUES(?,?,?,?,?,?)", (sid, s, sc, att, tot, str(today+timedelta(days=5+4*j))))
        for t in range(3): c.execute("INSERT INTO deadlines(student_id,title,due,done) VALUES(?,?,?,?)", (sid, f"{random.choice(subs)} assignment {t+1}", str(today+timedelta(days=t*2+1)), int(not risky and random.random() < .6)))
        c.execute("INSERT INTO prep VALUES(?,?,?,?,?,?)", (sid, *[random.randint(15, 45) if risky else random.randint(45, 90) for _ in range(5)]))
    ev = [("HackNova 24h Hackathon", "hackathon", "Sat", "10-13", "hackathon"), ("Backend with FastAPI Workshop", "backend", "Wed", "17-19", "workshop"), ("Resume Clinic", "career", "Mon", "18-20", "seminar"), ("Coding Club Contest", "dsa", "Sat", "10-13", "club"), ("AI Seminar", "ai", "Fri", "14-16", "seminar"), ("Aptitude Bootcamp", "aptitude", "Tue", "17-19", "workshop"), ("Open Source Day", "backend", "Thu", "16-18", "club"), ("Robotics Expo", "robotics", "Sun", "11-14", "club"), ("Mock Placement Drive", "career", "Wed", "17-19", "workshop"), ("Public Speaking Meet", "comm", "Mon", "18-20", "club")]
    c.executemany("INSERT INTO events(title,tag,day,slot,kind) VALUES(?,?,?,?,?)", ev)
    c.commit(); c.close()
init()

# ---------- scoring engine ----------
def attendance_needed(att, tot, target=.75):
    """Lectures to attend consecutively to reach target: (att+x)/(tot+x) >= target."""
    return 0 if att/tot >= target else math.ceil((target*tot-att)/(1-target))
def can_bunk(att, tot, target=.75):
    return max(0, math.floor(att/target - tot))
def readiness(sid):
    subs = q("SELECT * FROM subjects WHERE student_id=?", (sid,)); p = q("SELECT * FROM prep WHERE student_id=?", (sid,), True)
    acad = sum(s["score"] for s in subs)/len(subs)
    parts = {"academics": acad, "coding": p["coding"]*.5+p["dsa"]*.5, "aptitude": p["aptitude"], "mock_interview": p["mock"]}
    w = {"academics": .25, "coding": .35, "aptitude": .2, "mock_interview": .2}
    total = round(sum(parts[k]*w[k] for k in w))
    # gain if each part rose by 15 pts -> "top 3 actions that raise score most"
    gains = sorted(((round(15*w[k]), k) for k in w if parts[k] < 95), reverse=True)[:3]
    return {"score": total, "breakdown": {k: round(v) for k, v in parts.items()}, "top_actions": [f"Improve {k.replace('_',' ')} (+{g} pts)" for g, k in gains]}
def free(sid):
    u = q("SELECT free_slots FROM users WHERE id=?", (sid,), True); return u["free_slots"].split(",")
def next_actions(sid):
    """Weighted priority = urgency*0.4 + impact*0.35 + fit*0.25. Events must fit a free slot and not clash with an exam day."""
    acts, today = [], date.today()
    subs = q("SELECT * FROM subjects WHERE student_id=?", (sid,))
    for s in subs:
        days = (date.fromisoformat(s["exam_date"])-today).days; pct = s["attended"]/s["total"]
        if pct < .75: acts.append(dict(title=f"Attend next {attendance_needed(s['attended'], s['total'])} {s['name']} lectures", reason=f"Attendance is {pct:.0%}, below the 75% limit.", mins=60, u=.9, i=.7, f=1))
        if s["score"] < 60: acts.append(dict(title=f"Revise weak subject: {s['name']}", reason=f"Score {s['score']:.0f}% and exam in {days} days.", mins=90, u=min(1, 7/max(days, 1)), i=.8, f=1))
    for d in q("SELECT * FROM deadlines WHERE student_id=? AND done=0", (sid,)):
        days = (date.fromisoformat(d["due"])-today).days
        acts.append(dict(title=f"Submit: {d['title']}", reason=f"Due in {days} day(s).", mins=60, u=min(1, 2/max(days, 1)), i=.6, f=1))
    r = readiness(sid)["breakdown"]; goal = q("SELECT goal FROM users WHERE id=?", (sid,), True)["goal"]
    weakest = min(("coding", "aptitude", "mock_interview"), key=lambda k: r[k])
    acts.append(dict(title=f"Do 5 {weakest.replace('_',' ')} practice sets", reason=f"Weakest area for a {goal}; biggest score lift.", mins=45, u=.5, i=.9, f=1))
    exam_days = {date.fromisoformat(s["exam_date"]).strftime("%a") for s in subs if (date.fromisoformat(s["exam_date"])-today).days <= 3}
    slots = free(sid)
    for e in q("SELECT * FROM events"):
        if any(e["day"] in sl and e["slot"] in sl for sl in slots) and e["day"] not in exam_days:
            boost = .9 if e["tag"] in ("backend", "career", "dsa") and goal.startswith("Backend") else .4
            acts.append(dict(title=f"Join: {e['title']}", reason=f"Fits your free slot ({e['day']} {e['slot']}) and doesn't clash with exams.", mins=120, u=.4, i=boost, f=1))
    for a in acts: a["priority"] = round(.4*a.pop("u")+.35*a.pop("i")+.25*a.pop("f"), 3)
    acts.sort(key=lambda a: -a["priority"]); top = acts[:6]
    load = sum(a["mins"] for a in acts[:10])/60
    return {"actions": top, "workload": {"hours": round(load, 1), "level": "overloaded" if load > 14 else "busy" if load > 9 else "balanced",
            "note": "Deferred low-priority tasks to next week." if load > 14 else ""}}

# ---------- LLM helper (falls back to heuristics w/o API key) ----------
def llm(prompt, fallback):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key: return fallback
    try:
        import anthropic
        m = anthropic.Anthropic(api_key=key).messages.create(model=os.getenv("LLM_MODEL", "claude-sonnet-4-6"), max_tokens=600, messages=[{"role": "user", "content": prompt}])
        return m.content[0].text
    except Exception: return fallback

# ---------- routes ----------
@app.post("/login")
def login(email: str = Body(..., embed=True)): return q("SELECT id,name,role FROM users WHERE email=?", (email,), True)
@app.get("/student/{sid}/feed")
def feed(sid: int): return {**next_actions(sid), "readiness": readiness(sid)}
@app.get("/student/{sid}/attendance")
def att(sid: int):
    return [{"subject": s["name"], "pct": round(100*s["attended"]/s["total"]), "need": attendance_needed(s["attended"], s["total"]), "can_bunk": can_bunk(s["attended"], s["total"])} for s in q("SELECT * FROM subjects WHERE student_id=?", (sid,))]
@app.get("/student/{sid}/planner")
def planner(sid: int):
    """Study timetable: weakest/soonest-exam subjects get the most hours, placed into free slots."""
    today = date.today(); subs = q("SELECT * FROM subjects WHERE student_id=?", (sid,))
    wt = {s["name"]: (100-s["score"])/100 + 3/max((date.fromisoformat(s["exam_date"])-today).days, 1) + (.5 if s["attended"]/s["total"] < .75 else 0) for s in subs}
    plan = []
    for sl in free(sid):
        day, rng = sl.split(); a, b = map(int, rng.split("-")); hrs = b-a; t = a
        for sub in sorted(wt, key=wt.get, reverse=True):
            if hrs <= 0: break
            plan.append({"day": day, "from": f"{t}:00", "to": f"{t+1}:00", "subject": sub}); t += 1; hrs -= 1
    return plan
@app.get("/student/{sid}/progress")
def progress(sid: int):
    random.seed(sid); base = readiness(sid)["score"]
    return [{"week": f"W{i+1}", "score": max(0, min(100, base-20+i*4+random.randint(-3, 3))), "study_hrs": random.randint(6, 16)} for i in range(8)]
@app.get("/student/{sid}/buddy")
def buddy(sid: int):
    weak = min(q("SELECT * FROM subjects WHERE student_id=?", (sid,)), key=lambda s: s["score"])
    b = q("SELECT u.name,s.score FROM subjects s JOIN users u ON u.id=s.student_id WHERE s.name=? AND s.student_id!=? AND u.role='student' ORDER BY s.score DESC LIMIT 1", (weak["name"], sid), True)
    return {"weak_topic": weak["name"], "buddy": b}
QS = {"hr": ["Tell me about yourself.", "Describe a conflict in a team and how you solved it."], "technical": ["Explain the difference between a process and a thread.", "How does a database index speed up queries?"]}
@app.get("/mock/question")
def mq(kind: str = "technical"): return {"question": random.choice(QS[kind])}
@app.post("/mock/answer")
def ma(sid: int = Body(...), question: str = Body(...), answer: str = Body(...)):
    n = len(answer.split()); heur = min(90, 30+n*1.2 + 5*len(re.findall(r"\b(because|for example|result|therefore)\b", answer.lower())))
    fb = llm(f"Score this interview answer 0-100 and give 3 bullet feedback. Q: {question}\nA: {answer}\nStart reply with 'SCORE: <n>'.", f"SCORE: {int(heur)}\n- Add a concrete example.\n- Structure with situation/action/result.\n- Aim for 60-120 words.")
    m = re.search(r"SCORE:\s*(\d+)", fb); sc = int(m.group(1)) if m else int(heur)
    old = readiness(sid)["score"]; q("UPDATE prep SET mock=round(mock*0.6+?*0.4) WHERE student_id=?", (sc, sid))  # blend into history
    return {"score": sc, "feedback": fb, "readiness_before": old, "readiness_after": readiness(sid)["score"]}
@app.post("/resume")
def resume(text: str = Body(..., embed=True), role: str = Body("Backend Developer")):
    need = ["python", "sql", "api", "docker", "git", "rest", "postgresql", "testing"]; low = text.lower()
    miss = [k for k in need if k not in low]; ats = round(100*(len(need)-len(miss))/len(need)*.8 + (20 if len(text) > 800 else 8))
    return {"ats_score": min(ats, 100), "missing_skills": miss, "suggestions": llm(f"Give 4 resume tips for a {role}:\n{text[:3000]}", "Quantify impact, add a projects section, list missing skills you actually have.")}
@app.post("/assistant")
def assistant(sid: int = Body(...), question: str = Body(...), notes: str = Body("")):
    if notes: q("INSERT INTO notes VALUES(?,?)", (sid, notes))
    chunks = [n["text"] for n in q("SELECT text FROM notes WHERE student_id=?", (sid,))]; words = set(question.lower().split())
    top = sorted((p for c in chunks for p in c.split("\n\n")), key=lambda p: -len(words & set(p.lower().split())))[:3]  # simple keyword RAG
    return {"answer": llm(f"Answer using only these notes:\n{top}\n\nQ: {question}", "Relevant notes: " + " | ".join(top) if top else "Upload notes first.")}
@app.get("/mentor/{mid}/mentees")
def mentees(mid: int):
    out = []
    for u in q("SELECT id,name FROM users WHERE mentor_id=? AND role='student'", (mid,)):
        subs = q("SELECT * FROM subjects WHERE student_id=?", (u["id"],)); a = sum(s["attended"] for s in subs)/sum(s["total"] for s in subs)
        miss = q("SELECT COUNT(*) n FROM deadlines WHERE student_id=? AND done=0", (u["id"],), True)["n"]; sc = readiness(u["id"])["score"]
        risk = (a < .7)*2 + (miss >= 3) + (sc < 50)*2
        out.append({**u, "attendance": round(a*100), "missed": miss, "score": sc, "status": "red" if risk >= 3 else "yellow" if risk >= 1 else "green",
                    "intervention": "1:1 meeting + attendance plan" if risk >= 3 else "Friendly check-in" if risk else ""})
    return out
@app.post("/nudge")
def nudge(student_id: int = Body(...), text: str = Body(...)):
    q("INSERT INTO nudges(student_id,text,sent) VALUES(?,?,?)", (student_id, text, str(date.today()))); return {"channel": "Telegram (simulated)", "delivered": True, "text": text}
@app.get("/admin/analytics")
def analytics():
    ids = [u["id"] for u in q("SELECT id FROM users WHERE role='student'")]; sc = [readiness(i)["score"] for i in ids]
    dept = q("SELECT u.branch b, ROUND(100.0*SUM(attended)/SUM(total)) pct FROM subjects s JOIN users u ON u.id=s.student_id GROUP BY u.branch")
    gaps = q("SELECT name, ROUND(AVG(score)) avg FROM subjects GROUP BY name ORDER BY avg LIMIT 3")
    dist = {"<50": sum(x < 50 for x in sc), "50-70": sum(50 <= x < 70 for x in sc), "70+": sum(x >= 70 for x in sc)}
    return {"avg_readiness": round(sum(sc)/len(sc)), "dept_attendance": dept, "top_gaps": gaps, "distribution": dist, "events": q("SELECT kind, COUNT(*) n FROM events GROUP BY kind")}
@app.get("/events")
def events(): return q("SELECT * FROM events")
