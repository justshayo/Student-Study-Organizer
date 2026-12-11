# SWE301 Assignment 3: System Models and Software Architecture

- **Project title:** Student Study Organizer
- **Group:** B
- **Team members:**
  - Shaikhah Nayef Alajmi
  - Deemah Meshal Althaher
  - Renad Adil Alotaibi
- **GitHub repository URL:** [https://github.com/justshayo/Student-Study-Organizer](https://github.com/justshayo/Student-Study-Organizer)

---

## 1. System Context Diagram

```mermaid
flowchart LR
    Student[Student]
    Instructor[Instructor]
    System((Student Study Organizer))

    Student -->|Manage courses, tasks, and study sessions| System
    System -->|Weekly study plans, overload warnings, and progress summaries| Student

    Instructor -->|Publish course deadlines| System
    System -->|Deadline publication confirmation| Instructor
```

**Explanation:**
The System Context Diagram shows the **Student Study Organizer** as a single system and defines its boundary with external actors. **Students** interact with the system to manage courses and tasks, generate weekly study plans, log completed study sessions, and review progress summaries. **Instructors** interact with the system to publish course deadlines for enrolled students. External calendar services, email/push notification services, and university single sign-on are intentionally excluded from this boundary because they are out of scope for the semester prototype.

---

## 2. Use-Case Diagram

```mermaid
flowchart LR
    Student[Student]
    Instructor[Instructor]

    subgraph System["Student Study Organizer"]
        UC1([Manage Courses])
        UC2([Add Academic Task])
        UC3([Generate Study Plan])
        UC4([View Weekly Schedule])
        UC5([Complete Study Session & Log Study Time])
        UC6([View Weekly Progress Summary])
        UC7([Publish Course Deadline])
    end

    Student --- UC1
    Student --- UC2
    Student --- UC3
    Student --- UC4
    Student --- UC5
    Student --- UC6

    Instructor --- UC7
```

**Explanation:**
The Use-Case Diagram describes the core functions of the **Student Study Organizer** from the perspective of its two actors: **Student** and **Instructor**. Association lines show actor participation in each goal rather than execution order. Students manage courses (`FR-01`), add academic tasks (`FR-02`), generate a rule-based study plan with overload warnings (`FR-03`, `FR-06`), view their weekly schedule (`FR-04`), complete study sessions and log actual time (`FR-05`), and view their weekly progress summary (`FR-08`). Instructors publish course deadlines to enrolled students (`FR-07`). Together, these use cases cover all three project workflows (**W1–W3**).

---

## 3. Sequence Diagrams

### Sequence Diagram 1: Workflow 1 – Plan Study for Upcoming Deadlines

```mermaid
sequenceDiagram
    actor Student
    participant Web as Web Interface
    participant Auth as Authentication & Access Control
    participant PlanSvc as Study Plan Service
    participant Scheduler as Rule-Based Scheduling Engine
    participant Repo as Data Repository Layer
    participant DB as SQLite Database

    Student->>Web: requestStudyPlan()
    Web->>Auth: verifyStudentSession()

    alt Invalid session
        Auth-->>Web: accessDenied("Authentication required")
        Web-->>Student: showError("Please log in to generate a study plan")
    else Valid student session
        Auth-->>Web: sessionValid(studentId)
        Web->>PlanSvc: generateStudyPlan(studentId)
        PlanSvc->>Repo: getUpcomingTasksAndDailyLimit(studentId)
        Repo->>DB: SELECT tasks, dailyStudyHourLimit WHERE studentId = ?
        DB-->>Repo: taskRecords, dailyLimit
        Repo-->>PlanSvc: upcomingTasks, dailyLimit

        alt No upcoming tasks found
            PlanSvc-->>Web: noTasksFound()
            Web-->>Student: displayMessage("No upcoming tasks to schedule")
        else Upcoming tasks exist
            PlanSvc->>Scheduler: buildWeeklyPlan(upcomingTasks, dailyLimit)
            Scheduler-->>PlanSvc: generatedSessions, overloadWarnings
            PlanSvc->>Repo: saveStudyPlan(studentId, generatedSessions)
            Repo->>DB: INSERT INTO study_plans, study_sessions (...)
            DB-->>Repo: saveSuccess
            Repo-->>PlanSvc: savedPlan

            alt Overload warnings exist
                PlanSvc-->>Web: planWithWarnings(savedPlan, overloadWarnings)
                Web-->>Student: displayWeeklyPlanWithWarnings(savedPlan, overloadWarnings)
            else All tasks fit within daily limit
                PlanSvc-->>Web: planReady(savedPlan)
                Web-->>Student: displayWeeklyPlan(savedPlan)
            end
        end
    end
```

**Explanation:**
This sequence diagram illustrates **Workflow 1 (W1: Plan study for upcoming deadlines)** and covers **FR-03**, **FR-04**, **FR-06**, and **NFR-01**/**NFR-02**. When a `Student` requests a study plan, the `Web Interface` first verifies the session via `Authentication & Access Control`. For a valid session, the `Study Plan Service` retrieves the student's upcoming tasks and configured daily study-hour limit from the `SQLite Database` through the `Data Repository Layer`. If upcoming tasks exist, the `Rule-Based Scheduling Engine` spreads remaining effort across available days before each due date and flags any tasks that exceed the daily limit. The generated plan is persisted and displayed in the weekly view, along with overload warnings when applicable.

- **Functional requirements covered:** `FR-03` (Generate study sessions), `FR-04` (Display weekly view), `FR-06` (Overload warning).
- **Alternative paths:** Invalid authentication, no upcoming tasks found, and overload warning triggered.

---

### Sequence Diagram 2: Workflow 2 – Complete Sessions and Review Progress

```mermaid
sequenceDiagram
    actor Student
    participant Web as Web Interface
    participant Auth as Authentication & Access Control
    participant Progress as Progress Tracking Service
    participant Repo as Data Repository Layer
    participant DB as SQLite Database

    Student->>Web: openWeeklyProgress()
    Web->>Auth: verifyStudentSession()

    alt Invalid session
        Auth-->>Web: accessDenied("Authentication required")
        Web-->>Student: showError("Authentication required")
    else Valid student session
        Auth-->>Web: sessionValid(studentId)
        Web->>Progress: getWeeklyProgress(studentId)
        Progress->>Repo: getWeeklySessions(studentId)
        Repo->>DB: SELECT sessions WHERE studentId = ?
        DB-->>Repo: sessionRecords
        Repo-->>Progress: sessions
        Progress-->>Web: weeklySessions
        Web-->>Student: displayScheduledSessions(weeklySessions)

        Student->>Web: selectSessionAndLogHours(sessionId, actualHours)
        Web->>Progress: completeSession(studentId, sessionId, actualHours)
        Progress->>Repo: getSession(sessionId, studentId)
        Repo->>DB: SELECT session WHERE sessionId = ? AND studentId = ?
        DB-->>Repo: sessionRecord
        Repo-->>Progress: sessionData

        alt Session missing, already completed, or invalid hours
            Progress-->>Web: completionRejected(errorMessage)
            Web-->>Student: displayError(errorMessage)
        else Valid session and hours
            Progress->>Repo: updateSession(sessionId, actualHours, "Completed")
            Repo->>DB: UPDATE study_sessions SET actualHours = ?, status = 'Completed'
            DB-->>Repo: updateSuccess
            Progress->>Repo: calculateWeeklyProgress(studentId)
            Repo->>DB: SELECT plannedHours, actualHours WHERE studentId = ?
            DB-->>Repo: progressData
            Repo-->>Progress: weeklySummary
            Progress-->>Web: completionSuccess(weeklySummary)
            Web-->>Student: displayUpdatedWeeklyProgress(weeklySummary)
        end
    end
```

**Explanation:**
This sequence diagram illustrates **Workflow 2 (W2: Complete sessions and review progress)** and covers **FR-05**, **FR-08**, and **NFR-02**. After `Authentication & Access Control` verifies the student's session, the `Progress Tracking Service` retrieves the student's scheduled study sessions via the `Data Repository Layer`. When the student selects a session and submits actual study hours, the service validates that the session exists, belongs to the student, is not already completed, and has valid hours. If valid, the system updates the session status to `Completed`, recalculates planned versus actual weekly hours, and displays the updated summary. Otherwise, an error message is shown.

- **Functional requirements covered:** `FR-05` (Complete a study session and log actual study time), `FR-08` (View weekly progress summary).
- **Alternative paths:** Invalid authentication, session does not exist, session already completed, and invalid actual study hours.

---

### Sequence Diagram 3: Workflow 3 – Publish a Course Deadline

```mermaid
sequenceDiagram
    actor Instructor
    participant Web as Web Interface
    participant Auth as Authentication & Access Control
    participant DeadlineSvc as Deadline Service
    participant Repo as Data Repository Layer
    participant DB as SQLite Database

    Instructor->>Web: submitCourseDeadline(courseId, title, dueDate, estHours)
    Web->>Auth: verifyInstructorSession()

    alt Session invalid or not Instructor role
        Auth-->>Web: accessDenied("Authentication required")
        Web-->>Instructor: showError("Unauthorized: please log in with an instructor account")
    else Valid Instructor session
        Auth-->>Web: sessionValid(instructorId)
        Web->>DeadlineSvc: publishDeadline(instructorId, courseId, title, dueDate, estHours)
        DeadlineSvc->>Repo: getCourseAndEnrollments(courseId)
        Repo->>DB: SELECT course, studentIds WHERE courseId = ?
        DB-->>Repo: courseRecord, enrolledStudentIds
        Repo-->>DeadlineSvc: courseData, enrolledStudentIds

        alt Instructor owns course AND dueDate is in the future
            loop For each studentId in enrolledStudentIds
                DeadlineSvc->>Repo: createStudentTask(studentId, courseId, title, dueDate, estHours)
                Repo->>DB: INSERT INTO tasks (...)
                DB-->>Repo: taskId
            end
            DeadlineSvc-->>Web: publishSuccess(tasksCreatedCount)
            Web-->>Instructor: showConfirmation("Deadline published to enrolled students")
        else Instructor does not own course OR past dueDate
            DeadlineSvc-->>Web: publishRejected(errorMessage)
            Web-->>Instructor: showError("Unable to publish: verify course ownership and future due date")
        end
    end
```

**Explanation:**
This sequence diagram illustrates **Workflow 3 (W3: Publish a course deadline)** and satisfies functional requirement **FR-07** as well as role-based access control from **NFR-02**. When an `Instructor` submits a new assignment or exam deadline, the `Web Interface` first checks session validity and role permissions with `Authentication & Access Control`, rejecting unauthenticated or non-instructor requests immediately. For a valid instructor session, the `Deadline Service` retrieves the course and its enrolled students via the `Data Repository Layer`. If the instructor teaches the course and the due date is valid, the system inserts a corresponding `Task` record into the `SQLite Database` for every enrolled student; otherwise, it rejects the request with an error message. This diagram assumes that student enrollments (`Enrollment`) are already populated in the database.

- **Functional requirements covered:** `FR-07` (Publish a course deadline to enrolled students).
- **Alternative paths:** Invalid or non-instructor session, instructor does not own the course, or past due date.

---

## 4. Class / Domain Model

### Entities and Attributes

| Class | Attributes |
|---|---|
| **User** | `userID`, `name`, `email`, `passwordHash`, `role` |
| **Student** | `studentID`, `dailyStudyHourLimit` |
| **Instructor** | `instructorID` |
| **Course** | `courseID`, `courseName`, `courseCode` |
| **Enrollment** | `enrollmentID`, `enrollmentDate` |
| **Task** | `taskID`, `title`, `dueDate`, `estimatedHours`, `priority`, `status` |
| **StudyPlan** | `planID`, `startDate`, `endDate`, `dailyHourLimit` |
| **StudySession** | `sessionID`, `sessionDate`, `plannedHours`, `actualHours`, `status`, `completedAt` |

### Relationships and Multiplicities

- `User` → `Student`: Inheritance
- `User` → `Instructor`: Inheritance
- `Student` → `Enrollment`: One-to-Many (`1` to `0..*`)
- `Course` → `Enrollment`: One-to-Many (`1` to `0..*`)
- `Instructor` → `Course`: One-to-Many (`1` to `0..*`)
- `Course` → `Task`: One-to-Many (`1` to `0..*`)
- `Student` → `StudyPlan`: One-to-Many (`1` to `0..*`)
- `StudyPlan` → `StudySession`: One-to-Many (`1` to `0..*`)
- `Task` → `StudySession`: One-to-Many (`1` to `0..*`)

```mermaid
classDiagram
    User <|-- Student
    User <|-- Instructor

    Student "1" -- "0..*" Enrollment
    Course "1" -- "0..*" Enrollment
    Instructor "1" -- "0..*" Course

    Course "1" -- "0..*" Task
    Student "1" -- "0..*" StudyPlan

    StudyPlan "1" -- "0..*" StudySession
    Task "1" -- "0..*" StudySession

    class User {
        +int userID
        +string name
        +string email
        +string passwordHash
        +string role
    }

    class Student {
        +int studentID
        +int dailyStudyHourLimit
    }

    class Instructor {
        +int instructorID
    }

    class Course {
        +int courseID
        +string courseName
        +string courseCode
    }

    class Enrollment {
        +int enrollmentID
        +date enrollmentDate
    }

    class Task {
        +int taskID
        +string title
        +date dueDate
        +float estimatedHours
        +string priority
        +string status
    }

    class StudyPlan {
        +int planID
        +date startDate
        +date endDate
        +int dailyHourLimit
    }

    class StudySession {
        +int sessionID
        +date sessionDate
        +float plannedHours
        +float actualHours
        +string status
        +datetime completedAt
    }
```

**Explanation:**
The Class / Domain Model represents the main entities of the **Student Study Organizer** and their relationships. The `User` class holds common account fields shared by `Student` and `Instructor`. Students enroll in courses through `Enrollment`, while instructors own courses and publish `Task` deadlines to enrolled students. Each student generates one or more `StudyPlan` instances containing multiple `StudySession` records linked back to specific tasks.

---

## 5. Software Architecture

```mermaid
flowchart TB
    subgraph Actors ["External Actors"]
        Student["Student"]
        Instructor["Instructor"]
    end

    subgraph Presentation ["Presentation Layer"]
        WebUI["Web Interface<br/>(HTML / Bootstrap / Chart.js)"]
    end

    subgraph Application ["Application Layer"]
        AuthSvc["Authentication & Access Control<br/>(Session & Role Verification)"]
        PlanSvc["Study Plan Service<br/>(Handles W1: Course/Task CRUD & Scheduling)"]
        ProgressSvc["Progress Tracking Service<br/>(Handles W2: Session Logging & Summary)"]
        DeadlineSvc["Deadline Service<br/>(Handles W3: Instructor Deadline Publishing)"]
    end

    subgraph Domain ["Domain & Business Rules Layer"]
        Scheduler["Rule-Based Scheduling Engine<br/>(Even-Spread Algorithm & Overload Checks)"]
        Models["Domain Entities<br/>(User, Student, Instructor, Course, Enrollment, Task, StudyPlan, StudySession)"]
    end

    subgraph Data ["Data Access & Storage Layer"]
        Repo["Data Repository Layer<br/>(ORM / Query Abstraction)"]
        SQLite[("SQLite Database<br/>(Simulated Dataset)")]
    end

    Student --> WebUI
    Instructor --> WebUI

    WebUI --> AuthSvc
    WebUI --> PlanSvc
    WebUI --> ProgressSvc
    WebUI --> DeadlineSvc

    PlanSvc --> Scheduler
    PlanSvc --> Models
    ProgressSvc --> Models
    DeadlineSvc --> Models

    PlanSvc --> Repo
    ProgressSvc --> Repo
    DeadlineSvc --> Repo
    AuthSvc --> Repo

    Repo --> SQLite
```

**Explanation:**
This architecture diagram shows the internal structure of the **Student Study Organizer** using a **4-tier Layered Architecture** across the Presentation, Application, Domain/Business Rules, and Data Access layers, covering all three workflows (**W1–W3**), functional requirements (**FR-01–FR-08**), and non-functional requirements (**NFR-01–NFR-03**). Requests from `Student` and `Instructor` actors enter through the `Web Interface`, pass through `Authentication & Access Control`, and are routed to dedicated workflow services (`Study Plan Service` for W1, `Progress Tracking Service` for W2, and `Deadline Service` for W3). All persistence is isolated behind the `Data Repository Layer` connected to a local `SQLite Database` running on simulated demonstration data, with no external calendar or notification services.

### Architectural Pattern Justification

We selected a **Layered Architecture** because it fits our web stack (Flask/Django, Bootstrap, SQLite) and separates work cleanly across three developers. Our components map directly to four layers: **Presentation** (`Web Interface`), **Application** (`Authentication & Access Control`, `Study Plan Service`, `Progress Tracking Service`, `Deadline Service`), **Domain** (`Rule-Based Scheduling Engine`, domain entities), and **Data** (`Data Repository Layer`, `SQLite Database`).

A key **benefit** is testability: we can unit-test the scheduling engine and overload rules (`FR-03`, `FR-06`) independently of the UI and database. A **limitation** is minor boilerplate for simple CRUD operations (`FR-01`) passing through all four layers, though this overhead is negligible at our prototype scale.

---

## 6. Workflow Coverage Table

| Workflow | Related Use Case(s) | Sequence Diagram | Main Domain Entities | Main Architecture Component(s) |
|---|---|---|---|---|
| **W1: Plan study for upcoming deadlines** (`FR-01`, `FR-02`, `FR-03`, `FR-04`, `FR-06`, `NFR-01`) | Manage Courses, Add Academic Task, Generate Study Plan, View Weekly Schedule | Sequence Diagram 1: Plan Study for Upcoming Deadlines | `Student`, `Course`, `Task`, `StudyPlan`, `StudySession` | `Web Interface`, `Authentication & Access Control`, `Study Plan Service`, `Rule-Based Scheduling Engine`, `Data Repository Layer`, `SQLite Database` |
| **W2: Complete sessions and review progress** (`FR-05`, `FR-08`) | Complete Study Session & Log Study Time, View Weekly Progress Summary | Sequence Diagram 2: Complete Sessions and Review Progress | `Student`, `Task`, `StudyPlan`, `StudySession` | `Web Interface`, `Authentication & Access Control`, `Progress Tracking Service`, `Data Repository Layer`, `SQLite Database` |
| **W3: Publish a course deadline** (`FR-07`, `NFR-02`) | Publish Course Deadline | Sequence Diagram 3: Publish a Course Deadline | `Instructor`, `Course`, `Enrollment`, `Task` | `Web Interface`, `Authentication & Access Control`, `Deadline Service`, `Data Repository Layer`, `SQLite Database` |
