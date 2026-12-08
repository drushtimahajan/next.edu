# Nextstep.edu — Next Best Action engine for students
## Run
Backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload` (SQLite seeds itself on first run: 30 students, 3 mentors, 10 events; Asha Rao + 4 others are at-risk).
Optional AI: `export ANTHROPIC_API_KEY=...` (without it, mock interview/resume/chat use built-in heuristics).
Frontend: `cd frontend && npm install && npm run dev` -> http://localhost:3000 (set `NEXT_PUBLIC_API` if the API isn't on :8000).
## Demo (3 min)
Student -> feed with reasons -> Add to calendar -> mock interview (readiness updates live) -> Switch role -> Mentor (red students, Send nudge) -> Admin analytics.
## Design
`backend/main.py`: schema+seed, scoring engine (priority = 0.4 urgency + 0.35 impact + 0.25 fit; events filtered by free slots and exam days), readiness = academics 25% / coding 35% / aptitude 20% / mock 20%, 75% attendance math, planner, mentor risk rules. The LLM only explains/evaluates.
## Not built yet
Resume PDF upload UI, notes-upload chatbot UI, planner/event hub screens (APIs exist: `/resume`, `/assistant`, `/student/{id}/planner`, `/events`), QR check-in + certificates, Postgres switch, JWT auth.
