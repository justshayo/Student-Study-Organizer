# Data Model (Issue #2)

## 1. Scope

This model implements the entities in `SYSTEM_MODELS_AND_ARCHITECTURE.md` using SQLite. Every account and data value described by this document is simulated demonstration data.

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    User ||--o| Student : specializes
    User ||--o| Instructor : specializes
    User {
        INTEGER id PK
        TEXT name
        TEXT email UK
        TEXT password_hash
        TEXT role
    }
    Student {
        INTEGER id PK
        INTEGER user_id FK
        REAL daily_study_hour_limit
    }
    Instructor {
        INTEGER id PK
        INTEGER user_id FK
    }
    Instructor ||--o{ Course : teaches
    Course {
        INTEGER id PK
        INTEGER instructor_id FK
        TEXT name
        TEXT code UK
    }
    Student ||--o{ Enrollment : enrolls
    Course ||--o{ Enrollment : contains
    Enrollment {
        INTEGER id PK
        INTEGER student_id FK
        INTEGER course_id FK
        TEXT enrollment_date
    }
    Student ||--o{ Task : owns
    Course ||--o{ Task : categorizes
    Task {
        INTEGER id PK
        INTEGER student_id FK
        INTEGER course_id FK
        TEXT title
        TEXT due_date
        REAL estimated_hours
        TEXT priority
        TEXT status
    }
    Student ||--o{ StudyPlan : owns
    StudyPlan {
        INTEGER id PK
        INTEGER student_id FK
        TEXT start_date
        TEXT end_date
        REAL daily_hour_limit
        TEXT generated_at
    }
    StudyPlan ||--o{ StudySession : contains
    Task o|--o{ StudySession : produces
    StudySession {
        INTEGER id PK
        INTEGER plan_id FK
        INTEGER task_id FK
        TEXT session_date
        REAL planned_hours
        REAL actual_hours
        TEXT status
        TEXT completed_at
    }
```

## 3. Table Definitions

| Table | Columns and constraints |
|---|---|
| `users` | `id` INTEGER PRIMARY KEY; `name` TEXT NOT NULL; `email` TEXT NOT NULL UNIQUE; `password_hash` TEXT NOT NULL; `role` TEXT NOT NULL CHECK (`role` IN ('student','instructor')) |
| `students` | `id` INTEGER PRIMARY KEY; `user_id` INTEGER NOT NULL UNIQUE REFERENCES `users(id)` ON DELETE CASCADE; `daily_study_hour_limit` REAL NOT NULL DEFAULT 4 CHECK (`daily_study_hour_limit` > 0) |
| `instructors` | `id` INTEGER PRIMARY KEY; `user_id` INTEGER NOT NULL UNIQUE REFERENCES `users(id)` ON DELETE CASCADE |
| `courses` | `id` INTEGER PRIMARY KEY; `instructor_id` INTEGER REFERENCES `instructors(id)` ON DELETE SET NULL; `name` TEXT NOT NULL; `code` TEXT NOT NULL UNIQUE |
| `enrollments` | `id` INTEGER PRIMARY KEY; `student_id` INTEGER NOT NULL REFERENCES `students(id)` ON DELETE CASCADE; `course_id` INTEGER NOT NULL REFERENCES `courses(id)` ON DELETE CASCADE; UNIQUE (`student_id`,`course_id`) |
| `tasks` | `id` INTEGER PRIMARY KEY; `student_id` INTEGER NOT NULL REFERENCES `students(id)` ON DELETE CASCADE; `course_id` INTEGER NOT NULL REFERENCES `courses(id)` ON DELETE CASCADE; `title` TEXT NOT NULL; `due_date` TEXT NOT NULL; `estimated_hours` REAL NOT NULL CHECK (`estimated_hours` > 0); `priority` TEXT NOT NULL CHECK (`priority` IN ('low','medium','high')); `status` TEXT NOT NULL DEFAULT 'active' |
| `study_plans` | `id` INTEGER PRIMARY KEY; `student_id` INTEGER NOT NULL REFERENCES `students(id)` ON DELETE CASCADE; `start_date` TEXT NOT NULL; `end_date` TEXT NOT NULL; `daily_hour_limit` REAL NOT NULL; `generated_at` TEXT NOT NULL |
| `study_sessions` | `id` INTEGER PRIMARY KEY; `plan_id` INTEGER NOT NULL REFERENCES `study_plans(id)` ON DELETE CASCADE; `task_id` INTEGER NOT NULL REFERENCES `tasks(id)` ON DELETE CASCADE; `session_date` TEXT NOT NULL; `planned_hours` REAL NOT NULL CHECK (`planned_hours` > 0); `actual_hours` REAL NOT NULL DEFAULT 0; `status` TEXT NOT NULL DEFAULT 'planned'; `completed_at` TEXT |

## 4. Simulated Demonstration Dataset

This repository must use only clearly labeled simulated data.

| Type | Value |
|---|---|
| Student 1 | `demo.student1@example.edu` / demo password `demo1234`; daily limit 4 hours |
| Student 2 | `demo.student2@example.edu` / demo password `demo1234`; daily limit 3 hours |
| Instructor | `demo.instructor@example.edu` / demo password `demo1234`; presentation-only account |
| Courses | `SWE301` — Software Process and Methodologies; `SWE201` — Software Engineering Fundamentals |
| Overload task | `DEMO: Impossible Week Report` — 12 hours, due 3 days after seed date, 2-hour daily limit |
| Normal tasks | `DEMO: SWE301 Sprint Review` — 6 hours before an upcoming deadline; `DEMO: SWE201 Study Notes` — 4 hours |

The exact dates are generated relative to the seed run date so the demonstration always begins with upcoming deadlines.
