# EduTrack — School Academic & Portal System

A Python Flask + SQLite + Bootstrap full-stack prototype based on the supplied requirements. It demonstrates role-based access, student/guardian records, teacher score entry, grade calculation, class ranking, CSV score import, school notices and printable report cards.

## 1. Requirements
- Python 3.10 or newer
- VS Code (recommended)
- Internet connection for Bootstrap CDN styling (the app's core functions run locally)

## 2. Run on Windows
1. Extract the ZIP file.
2. Open the extracted `school_portal` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and activate again, or run `.venv\Scripts\python.exe -m pip install -r requirements.txt` without activation.
5. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
6. Start the app:
   ```powershell
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in a browser.

The database `school_portal.db` and sample demo records are created automatically on first run.

## 3. Demo accounts
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin123!` |
| Teacher | `teacher` | `Teacher123!` |
| Student | `student` | `Student123!` |
| Parent/Guardian | `parent` | `Parent123!` |

These are demo-only credentials. Change them before using real student information. Do not deploy this prototype publicly as-is.

## 4. Implemented requirements
- **Role-based login:** Admin, Teacher, Student and Parent/Guardian.
- **Student records:** Admission number, biodata, class, address and guardian details; admin can create, search and delete records.
- **Score entry:** Scores per student, subject and academic term. CA is validated from 0–40 and examination from 0–60. Existing records update rather than duplicate.
- **Bulk import:** Upload CSV with the exact headers shown on the Scorebook page; download `static/sample_scores.csv` for an example.
- **Automated grading:** A: 70–100, B: 60–69.99, C: 50–59.99, D: 45–49.99, E: 40–44.99, F: below 40. The thresholds are illustrative and should be changed to match the school's official policy.
- **Ranking:** Position is based on average of available subject totals for the selected term. It is a prototype calculation; classes are not yet ranked separately.
- **Report cards:** View results, subject remarks, average, overall remark and a print/save-as-PDF layout.
- **Parent/student portal:** Each demo parent/student account is linked to a specific student record. Their report page is restricted to that linked student.
- **School notices:** Admin can publish notices displayed on dashboards.
- **Data storage:** SQLite tables for users, students, teachers (teacher users), subjects, classes, scores, terms, guardians (guardian fields/accounts) and notices.

## 5. Suggested presentation/demo sequence
1. Sign in as admin and show the dashboard counts.
2. Open Students and register a sample student.
3. In School Setup, add a class, subject, academic term and notice.
4. In Portal Accounts, create a teacher/student/parent account and link student/parent accounts to a student record.
5. Sign in as teacher and enter CA and exam scores, or import the sample CSV.
6. Open Report Cards and view the automatically calculated grades, average and position.
7. Use Print / Save as PDF to show the printable report card.
8. Sign in as parent or student to demonstrate restricted access to only the linked student's report.

## 6. Main project structure
```
school_portal/
├── app.py                 # Flask routes, validation, database operations and grading logic
├── requirements.txt
├── README.md
├── school_portal.db       # created automatically on first run
├── templates/             # login, dashboard, student, setup, score, account and report views
└── static/
    ├── style.css
    └── sample_scores.csv
```

## 7. Database model
- `users`: login identity, password hash, role, and optional student/guardian link.
- `students`: biodata, admission number, class assignment and guardian information.
- `classes`: class names and optional teacher reference.
- `subjects`: subject name and unique subject code.
- `terms`: term name and academic year.
- `scores`: CA, exam score, linked student/subject/term and entering teacher; unique per student/subject/term.
- `notices`: school announcements.

## 8. Important limitations and future improvements
This is a functional learning prototype, not production-ready school software. Before real deployment, add CSRF protection, password reset/change, stronger input validation, audit logs, secure production configuration, backups, HTTPS, account invitation flows, data export/retention controls, and automated tests. Add class-specific ranking and official school grading rules after confirming the institution's policy. Teacher access currently permits any authenticated teacher to enter scores for any student; a production system should enforce class/subject assignments. Account deactivation currently prevents future logins but does not revoke an already active session immediately. Avoid uploading real student data to a public or untrusted server.
