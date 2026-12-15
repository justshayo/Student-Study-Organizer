# Student Study Organizer

SWE301 – Software Process and Methodologies, Group B

## Team

- Shaikhah Nayef Alajmi
- Deemah Meshal Althaher
- Renad Adil Alotaibi

## Repository Documents

- [Project Proposal](PROJECT_PROPOSAL.md)
- [Sprint 1 Plan](SPRINT_1_PLAN.md)
- [System Models and Software Architecture](SYSTEM_MODELS_AND_ARCHITECTURE.md)
- [Requirements Validation Template](docs/REQUIREMENTS_VALIDATION.md)
- [Data Model](docs/DATA_MODEL.md)
- [Scheduling Specification](docs/SCHEDULING_SPEC.md)
- [UI Wireframes](docs/UI_WIREFRAMES.md)
- [GitHub Project Board](https://github.com/users/justshayo/projects/3)

## Working Sprint 1 W1 Demonstration

This is a Flask, SQLite, and Bootstrap 5 implementation of Workflow 1:

- Student login/logout and strict student data isolation
- Course create, edit, and delete
- Task creation and deletion
- Configurable daily study-hour limit
- Even-spread study-plan generation
- Overload warnings
- Weekly schedule display

All accounts, courses, tasks, and data are explicitly labeled as **simulated demonstration data**.

## Local Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python seed.py
```

On Windows PowerShell, use:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed.py
```

If PowerShell blocks virtual-environment activation, follow your organization's execution-policy guidance or activate the environment from Command Prompt with `.venv\Scripts\activate.bat`.

`seed.py` creates the SQLite database at `instance/student_study.db` and replaces it with clearly labeled demo data.

## Simulated Demo Accounts

| Role | Email | Password |
|---|---|---|
| Student 1 | `demo.student1@example.edu` | `demo1234` |
| Student 2 | `demo.student2@example.edu` | `demo1234` |
| Instructor (seeded for later work) | `demo.instructor@example.edu` | `demo1234` |

Student 1 has a normal task and a quick overload demonstration task. The overload case is a 12-hour task with a 2-hour daily limit and a due date three days after seeding.

## Run the App

```bash
python app.py
```

Open <http://127.0.0.1:5000/login>.

## Live Demo Sequence

1. Log in with `demo.student1@example.edu` / `demo1234`.
2. Point out the `SIMULATED DEMONSTRATION DATA` banner.
3. Show course CRUD and task creation.
4. Show or adjust the daily study-hour limit.
5. Generate the study plan.
6. Explain that the 12-hour overload task appears as a warning because it cannot fit before its due date.
7. Show the weekly schedule table.
8. Log out and explain that W2 and W3 are clearly marked placeholders for Sprint 2.

## Run Tests

```bash
python -m pytest -q
```

The tests cover the four scheduling cases, 20-task performance under 3 seconds, salted password storage, and Student 1's isolation from Student 2's courses, tasks, and study plans.
