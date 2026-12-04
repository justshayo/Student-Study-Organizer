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
