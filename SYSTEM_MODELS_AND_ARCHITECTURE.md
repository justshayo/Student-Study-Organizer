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
    System -->|Weekly study plans, overload warnings, and progress updates| Student

    Instructor -->|Publish course deadlines| System
    System -->|Deadline publication confirmation| Instructor
```

Explanation:
The System Context Diagram shows the Student Study Organizer as one complete system and illustrates how external actors interact with it. Students use the system to manage their courses and study tasks, generate weekly study plans with overload warnings, complete study sessions, and view their progress. Instructors publish course deadlines to enrolled students. External calendar and notification services are excluded because they are out of scope for the semester prototype. The diagram focuses on the system boundary and external interactions without showing internal components.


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
        UC5([Complete Study Session])
        UC6([Log Actual Study Time])
        UC7([View Weekly Progress Summary])
        UC8([Publish Course Deadline])
    end

    Student --> UC1
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6
    Student --> UC7

    Instructor --> UC8
```
Explanation:
The Use-Case Diagram describes the main functions of the Student Study Organizer from the perspective of its two main actors: Student and Instructor. Students can manage courses, add academic tasks, generate study plans, view their weekly schedule, complete study sessions, log actual study time, and view their weekly progress summary. Instructors can publish course deadlines to enrolled students. These use cases cover the three main workflows: W1 (planning study sessions for upcoming deadlines), W2 (completing sessions and reviewing progress), and W3 (publishing course deadlines).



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

    Student->>Web: Request study plan
    Web->>Auth: verifyStudentSession()

    alt Invalid session
        Auth-->>Web: accessDenied()
        Web-->>Student: Show authentication error
    else Valid student session
        Auth-->>Web: sessionValid(studentId)
        Web->>PlanSvc: generateStudyPlan(studentId)
        PlanSvc->>Repo: getUpcomingTasksAndDailyLimit(studentId)
        Repo->>DB: SELECT tasks and dailyStudyHourLimit for student
        DB-->>Repo: taskRecords, dailyLimit
        Repo-->>PlanSvc: upcomingTasks, dailyLimit

        alt No upcoming tasks found
            PlanSvc-->>Web: Return no tasks message
            Web-->>Student: Display message
        else Upcoming tasks exist
            PlanSvc->>Scheduler: buildWeeklyPlan(upcomingTasks, dailyLimit)
            Scheduler-->>PlanSvc: generatedSessions, overloadWarnings
            PlanSvc->>Repo: saveStudyPlan(studentId, generatedSessions)
            Repo->>DB: INSERT study plan and sessions
            DB-->>Repo: saveSuccess
            Repo-->>PlanSvc: savedPlan

            alt Overload warnings exist
                PlanSvc-->>Web: Return study plan with overload warnings
                Web-->>Student: Display weekly study plan and warnings
            else All tasks fit within daily limit
                PlanSvc-->>Web: Return generated study plan
                Web-->>Student: Display weekly study plan
            end
        end
    end
```
Explanation:
This sequence diagram illustrates Workflow W1, where a student requests a study plan based on upcoming course deadlines. First, the system verifies the student's session through Authentication & Access Control. The Study Plan Service then retrieves the student's upcoming tasks and daily study-hour limit via the Data Repository Layer and SQLite Database. If tasks exist, the Rule-Based Scheduling Engine organizes study sessions across available days and checks for overload warnings before saving and displaying the weekly plan. If no upcoming tasks are found or authentication fails, the system displays an appropriate message.



### Sequence Diagram 2: Workflow 2 – Complete Sessions and Review Progress

```mermaid
sequenceDiagram
    actor Student
    participant Web as Web Interface
    participant Auth as Authentication & Access Control
    participant Progress as Progress Tracking Service
    participant Repo as Data Repository Layer
    participant DB as SQLite Database
    Student->>Web: Open weekly progress
    Web->>Auth: verifyStudentSession()
    alt Invalid session
        Auth-->>Web: accessDenied()
        Web-->>Student: Show authentication error
    else Valid student session
        Auth-->>Web: sessionValid(studentId)
        Web->>Progress: getWeeklyProgress(studentId)
        Progress->>Repo: getWeeklySessions(studentId)
        Repo->>DB: SELECT sessions for student
        DB-->>Repo: sessionRecords
        Repo-->>Progress: sessions
        Progress-->>Web: weeklySessions
        Web-->>Student: Display scheduled sessions
        Student->>Web: Select session and enter actualHours
        Web->>Progress: completeSession(sessionId, actualHours)
        Progress->>Repo: getSession(sessionId, studentId)
        Repo->>DB: SELECT session
        DB-->>Repo: sessionRecord
        Repo-->>Progress: sessionData
        alt Session missing, already completed, or invalid hours
            Progress-->>Web: completionRejected(error)
            Web-->>Student: Display error message
        else Valid session and hours
            Progress->>Repo: updateSession(sessionId, actualHours, Completed)
            Repo->>DB: UPDATE study session
            DB-->>Repo: updateSuccess
            Progress->>Repo: calculateWeeklyProgress(studentId)
            Repo->>DB: SELECT planned and actual hours
            DB-->>Repo: progressData
            Repo-->>Progress: weeklySummary
            Progress-->>Web: completionSuccess(weeklySummary)
            Web-->>Student: Display updated weekly progress
        end
    end
```


**Explanation:**
This sequence diagram illustrates Workflow 2, where a student completes scheduled study sessions and reviews weekly progress. First, the system verifies the student's authentication and retrieves the scheduled study sessions from the database. The student selects a session and enters the actual study hours. The Progress Tracking Service validates the session and the entered information. If the information is valid, the system updates the session status to Completed and records the actual study time. It then calculates the weekly progress by comparing planned study hours with actual study hours and displays the updated summary to the student. If the session is missing, already completed, or the entered hours are invalid, the system displays an appropriate error message. Unauthorized users are denied access.

Functional requirements covered:
FR-05: Complete a study session and log actual study time.
FR-08: View weekly progress summary.

Alternative paths:
Invalid authentication.
Session does not exist.
Session already completed.
Invalid actual study hours.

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

Class     Attributes
User       userID, name, email,   passwordHash, role

Student    studentID, dailyStudyHourLimit
Instructor instructorID

Course     courseID, courseName, courseCode

Enrollment  enrollmentID, enrollmentDate

Task        taskID, title, dueDate, estimatedHours, priority, status

StudyPlan    planID, startDate, endDate, dailyHourLimit

StudySession   sessionID, sessionDate, plannedHours, actualHours, status, completedAt

Relationships and multiplicities:

User → Student: Inheritance.
User → Instructor: Inheritance.
Student → Enrollment: One-to-Many (1 to 0..*).
Course → Enrollment: One-to-Many (1 to 0..*).
Instructor → Course: One-to-Many (1 to 0..*).
Course → Task: One-to-Many (1 to 0..*).
Student → StudyPlan: One-to-Many (1 to 0..*).
StudyPlan → StudySession: One-to-Many (1 to 0..*).
Task → StudySession: One-to-Many (1 to 0..*).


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
The Class / Domain Model represents the main entities of the Student Study Organizer and their relationships. The User class contains common information shared by Students and Instructors. Students can enroll in multiple courses, while each course can have multiple enrolled students through the Enrollment class. Instructors can manage courses and publish academic tasks. Students can create study plans containing multiple study sessions, and each session can be associated with a task. This model supports the three main workflows of the system.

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
This architecture diagram shows the internal structure of the **Student Study Organizer** using a **4-tier Layered Architecture** across the Presentation, Application, Domain/Business Rules, and Data Access layers, covering all three workflows (**W1–W3**), functional requirements (**FR-01–FR-08**), and non-functional requirements (**NFR-01–NFR-03**). Requests from `Student` and `Instructor` actors enter through the `Web Interface`, pass through `Authentication & Access Control`, and are routed to dedicated workflow services (`Study Plan Service` for W1, `Progress Tracking Service` for W2, and `Deadline Service` for W3). All persistence is isolated behind the `Data Repository Layer` connected to a local `SQLite Database` running on simulated demonstration data, with no external calendar or notification services.

### Architectural Pattern Justification

We selected a **Layered Architecture** because it fits our web stack (Flask/Django, Bootstrap, SQLite) and separates work cleanly across three developers. Our components map directly to four layers: **Presentation** (`Web Interface`), **Application** (`Authentication & Access Control`, `Study Plan Service`, `Progress Tracking Service`, `Deadline Service`), **Domain** (`Rule-Based Scheduling Engine`, domain entities), and **Data** (`Data Repository Layer`, `SQLite Database`).

A key **benefit** is testability: we can unit-test the scheduling engine and overload rules (`FR-03`, `FR-06`) independently of the UI and database. A **limitation** is minor boilerplate for simple CRUD operations (`FR-01`) passing through all four layers, though this overhead is negligible at our prototype scale.

---

## 6. Workflow Coverage Table

| Workflow | Related Use Case(s) | Sequence Diagram | Main Domain Entities | Main Architecture Component(s) |
|---|---|---|---|---|
| **W1: Plan study for upcoming deadlines** (`FR-01`, `FR-02`, `FR-03`, `FR-04`, `FR-06`, `NFR-01`) | Manage Courses, Add Academic Task, Generate Study Plan, View Weekly Schedule | Sequence Diagram 1: Plan Study for Upcoming Deadlines | `Student`, `Course`, `Task`, `StudySession` | `Web Interface`, `Study Plan Service`, `Rule-Based Scheduling Engine`, `Data Repository Layer`, `SQLite Database` |
| **W2: Complete sessions and review progress** (`FR-05`, `FR-08`) | Complete Study Session, Log Actual Study Time, View Weekly Progress Summary | Sequence Diagram 2: Complete Sessions and Review Progress | `Student`, `Task`, `StudySession` | `Web Interface`, `Progress Tracking Service`, `Data Repository Layer`, `SQLite Database` |
| **W3: Publish a course deadline** (`FR-07`, `NFR-02`) | Publish Course Deadline | Sequence Diagram 3: Publish a Course Deadline | `Instructor`, `Course`, `Enrollment`, `Task` | `Web Interface`, `Authentication & Access Control`, `Deadline Service`, `Data Repository Layer`, `SQLite Database` |
