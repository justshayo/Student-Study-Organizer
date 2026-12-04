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

<!-- TODO (Renad): Add the System Context Mermaid diagram showing Student Study Organizer as one central system, Student and Instructor actors, external services/authentication, and major information flows (no internal classes or components). -->

**Explanation:**
<!-- TODO (Renad): Add a short paragraph explaining what the diagram shows, which workflows/requirements it represents, and any important assumptions. -->

---

## 2. Use-Case Diagram

<!-- TODO (Renad): Add the Use-Case Mermaid diagram showing Student and Instructor actors, associations, and at least six goal-based use cases covering Workflows W1, W2, and W3. -->

**Explanation:**
<!-- TODO (Renad): Add a short paragraph explaining what the diagram shows, which workflows/requirements it represents, and any important assumptions. -->

---

## 3. Sequence Diagrams

### Sequence Diagram 1: Workflow 1 – Plan Study for Upcoming Deadlines

<!-- TODO (Renad): Add the Sequence Diagram for Workflow 1 (Student adds courses/tasks and generates a study plan, including an alt path for overload warnings or invalid inputs). -->

**Explanation:**
<!-- TODO (Renad): Add a short paragraph explaining what the diagram shows, which workflow/requirements it represents, and any important assumptions. -->

### Sequence Diagram 2: Workflow 2 – Complete Sessions and Review Progress

<!-- TODO (Deemah): Add the Sequence Diagram for Workflow 2 (Student marks study sessions complete, logs actual time, and views the weekly progress summary, including an alt/error path). -->

**Explanation:**
<!-- TODO (Deemah): Add a short paragraph explaining what the diagram shows, which workflow/requirements it represents, and any important assumptions. -->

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
            Repo-->>DeadlineSvc: tasksCreatedCount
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

---

## 4. Class / Domain Model

<!-- TODO (Deemah): Add the Class / Domain Model Mermaid diagram showing 6–10 domain entities (e.g., User, Student, Instructor, Course, Enrollment, Task, StudySession, StudyPlan), key attributes, relationships, and multiplicities (1, 0..1, 1..*). -->

**Explanation:**
<!-- TODO (Deemah): Add a short paragraph explaining what the diagram shows, which workflows/requirements it represents, and any important assumptions. -->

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
        Models["Domain Entities<br/>(User, Student, Instructor, Course, Enrollment, Task, StudySession)"]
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

    Scheduler --> Repo
    Models --> Repo
    Repo --> SQLite
```

**Explanation:**
This architecture diagram shows the internal structure of the **Student Study Organizer** using a **4-tier Layered Architecture** across the Presentation, Application, Domain/Business Rules, and Data Access layers, covering all three workflows (**W1–W3**), functional requirements (**FR-01`–`FR-08**), and non-functional requirements (**NFR-01`–`NFR-03**). Requests from `Student` and `Instructor` actors enter through the `Web Interface`, pass through `Authentication & Access Control`, and are routed to dedicated workflow services (`Study Plan Service` for W1, `Progress Tracking Service` for W2, and `Deadline Service` for W3). All persistence is isolated behind the `Data Repository Layer` connected to a local `SQLite Database` running on simulated demonstration data, with no external calendar or notification services.

### Architectural Pattern Justification

We selected a **Layered Architecture** pattern because it aligns cleanly with our chosen web stack (Flask/Django, Bootstrap, and SQLite) and divides the system into clear, independent responsibilities that three students can build and test incrementally. Our components map directly to four layers: the **Presentation Layer** (`Web Interface`) renders weekly views and forms; the **Application Layer** coordinates authentication and the three workflows (`Study Plan Service` for W1, `Progress Tracking Service` for W2, and `Deadline Service` for W3); the **Domain Layer** isolates the `Rule-Based Scheduling Engine` and core domain entities; and the **Data Layer** (`Data Repository Layer` and `SQLite Database`) handles persistence and salted credential storage.

A key **benefit** of this pattern is separation of concerns and testability: we can unit-test the rule-based scheduling algorithm and overload warnings (`FR-03`, `FR-06`, `NFR-01`) directly in the Domain Layer without running the web interface, and swap or refine scheduling rules without touching database queries. A **limitation** is that simple CRUD operations (such as listing courses in `FR-01`) must pass through every layer, introducing minor boilerplate code compared to a monolithic script, though this overhead is negligible for our 20-task prototype scale.

---

## 6. Workflow Coverage Table

| Workflow | Related Use Case(s) | Sequence Diagram | Main Domain Entities | Main Architecture Component(s) |
|---|---|---|---|---|
| **W1: Plan study for upcoming deadlines** (`FR-01`, `FR-02`, `FR-03`, `FR-04`, `FR-06`, `NFR-01`) | Manage Courses, Add Academic Task, Generate Study Plan, View Weekly Schedule | Sequence Diagram 1: Plan Study for Upcoming Deadlines | `Student`, `Course`, `Task`, `StudySession` | `Web Interface`, `Study Plan Service`, `Rule-Based Scheduling Engine`, `Data Repository Layer` |
| **W2: Complete sessions and review progress** (`FR-05`, `FR-08`) | Complete Study Session, Log Actual Study Time, View Weekly Progress Summary | Sequence Diagram 2: Complete Sessions and Review Progress | `Student`, `Task`, `StudySession` | `Web Interface`, `Progress Tracking Service`, `Data Repository Layer` |
| **W3: Publish a course deadline** (`FR-07`, `NFR-02`) | Publish Course Deadline | Sequence Diagram 3: Publish a Course Deadline | `Instructor`, `Course`, `Enrollment`, `Task` | `Web Interface`, `Authentication & Access Control`, `Deadline Service`, `Data Repository Layer` |
