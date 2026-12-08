🚀 Nextstep.edu

Your Personal Next Best Action Engine for College Students

Nextstep.edu is an AI-powered student success platform that helps college students decide what to do next. It analyzes academic performance, career goals, skill gaps, attendance, deadlines, and campus activities to generate personalized weekly action plans.

Instead of making students search through multiple campus resources, Nextstep.edu brings everything together and proactively recommends the next best steps for academic growth, career readiness, and campus engagement.

---

💡 Problem Statement

College campuses provide many resources, including notes, LMS platforms, placement cells, clubs, workshops, and events. However, students often struggle to identify which opportunities are most important for their personal growth.

They lack a centralized platform that tells them:

- What should I study this week?
- Which skills should I improve?
- Am I ready for placements?
- Which upcoming events should I attend?
- What should be my next priority?

Our Solution: Nextstep.edu converts student data into actionable recommendations through an intelligent recommendation engine.

---

✨ Key Features

👨‍🎓 Student Dashboard

- Personalized onboarding and student profile.
- Weekly Next Best Action recommendations.
- Priority-based action cards with reasons and estimated time.
- Add recommended tasks to calendar.
- Academic performance and progress tracking.
- Placement Readiness Score (0–100).
- Weekly workload and overload detection.

🤖 AI-Powered Features

- AI Mock Interview with personalized feedback.
- Resume Analyzer with ATS score and missing skill suggestions.
- Academic Assistant Chatbot.
- Notes summarization and quiz generation.
- Career-based skill gap analysis.

👨‍🏫 Mentor Dashboard

- View assigned mentees.
- Monitor student academic progress.
- Green, Yellow, and Red risk indicators.
- Identify students requiring attention.
- Send personalized student nudges.

🏫 Admin Dashboard

- Campus-wide analytics.
- Average placement readiness score.
- Department-wise attendance tracking.
- Top skill gap identification.
- Event participation analytics.
- Event creation and management.
- QR-based event registration and check-in.
- Automated certificate generation.

🤝 Additional Features

- Peer matching and study buddy recommendations.
- Smart event recommendations.
- Simulated Telegram/WhatsApp-style notifications.
- Dark and Light Mode.
- Responsive mobile-friendly interface.

---

🧠 How Next Best Action Works

Nextstep.edu uses a Rule-Based + Weighted Scoring Engine to prioritize student activities.

The recommendation engine considers:

1. Academic performance and weak subjects.
2. Upcoming assignments and examinations.
3. Attendance percentage and risk.
4. Career goals and missing technical skills.
5. Placement preparation progress.
6. Campus events and available free time.

It generates 4–6 prioritized actions for every student, explaining why each action matters.

Example:

Recommended Action| Reason
Revise Data Structures| Low subject performance
Practice Python| Career skill gap
Complete Assignment| Upcoming deadline
Attend Technical Workshop| Career development
Take Mock Interview| Improve placement readiness

---

🛠️ Tech Stack

Technology| Purpose
Next.js| Frontend framework
Tailwind CSS| UI styling
Recharts| Data visualization
FastAPI| Backend development
Python| Recommendation engine
PostgreSQL| Database
SQLite| Local demo database
LLM API| AI-powered features
REST APIs| Frontend-backend communication

---

🏗️ Project Architecture

Nextstep.edu/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── pages/
│   ├── public/
│   └── styles/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routes/
│   │   ├── services/
│   │   └── database.py
│   │
│   ├── seed/
│   └── requirements.txt
│
├── README.md
└── .gitignore

---

👥 User Roles

1. Student

- Access personalized recommendations.
- Track academic and placement progress.
- Practice mock interviews.
- Analyze resumes.
- Find study buddies.

2. Mentor / Faculty

- Monitor mentees.
- Identify at-risk students.
- Send student nudges.

3. Admin

- Manage campus events.
- Monitor institutional analytics.
- Track student engagement and readiness.

---

📊 Demo Dataset

The application uses realistic dummy data for demonstration:

- 30 Students
- 3 Mentors
- 10 Campus Events
- Academic Subjects
- Attendance Records
- Assignment Deadlines
- Placement Readiness Scores
- At-risk Student Profiles

---

🚀 Getting Started

Prerequisites

- Node.js
- Python 3.10+
- npm
- VS Code

1. Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL
cd Nextstep.edu

2. Start the Frontend

cd frontend
npm install
npm run dev

Open:

http://localhost:3000

3. Start the Backend

Open another terminal:

cd backend
python -m venv venv

Activate the environment:

Windows:

venv\Scripts\activate

Mac/Linux:

source venv/bin/activate

Install dependencies:

pip install -r requirements.txt

Run FastAPI:

uvicorn app.main:app --reload

Backend API documentation:

http://127.0.0.1:8000/docs

---

🎯 Hackathon Demo Flow

1. Student Login: View personalized weekly Next Best Actions.
2. Smart Recommendations: Explore action reasons and add an action to the calendar.
3. AI Mock Interview: Answer questions and receive feedback.
4. Readiness Update: Observe the placement readiness score change.
5. Mentor Dashboard: Identify at-risk students and send nudges.
6. Admin Dashboard: Explore campus-wide analytics and event participation.

---

🌟 What Makes Nextstep.edu Different?

Most student platforms provide information and resources. Nextstep.edu focuses on what a student should do next.

It transforms scattered campus resources into personalized, prioritized, and actionable guidance.

Our Vision: To make every student's college journey more organized, productive, and career-focused.

---

🔮 Future Enhancements

- Real-time LMS integration.
- Google Calendar integration.
- Live Telegram and WhatsApp notifications.
- Advanced AI-based career recommendations.
- Real-time placement cell integration.
- Personalized learning paths.
- Advanced student performance prediction.

---

👩‍💻 Developed For

Hackathon Project – Smart Campus Innovation

Nextstep.edu

Don't just track your progress. Know your next step.

---

⭐ If you like this project, consider giving this repository a star!
