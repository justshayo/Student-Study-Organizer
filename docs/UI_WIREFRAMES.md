# UI Wireframes (Issue #4)

## 1. W1: Login and Dashboard

```text
+--------------------------------------------------------------+
| Student Study Organizer                                      |
| [SIMULATED DEMONSTRATION DATA]                               |
+--------------------------------------------------------------+
| Email: [ demo.student1@example.edu ]                         |
| Password: [ ******** ]                                        |
| [ Login ]                                                     |
+--------------------------------------------------------------+
```

After login:

```text
+--------------------------------------------------------------+
| Student Study Organizer | Student 1 (Simulated) | Logout     |
+--------------------------------------------------------------+
| My Courses                                                    |
| [ SWE301 - Software Process and Methodologies ] [Edit][Delete]|
| [ SWE201 - Software Engineering Fundamentals ] [Edit][Delete]|
| [+ Add Course]                                                |
+--------------------------------------------------------------+
| Add Task                                                      |
| Course [SWE301 v] Title [____________] Due [2026-...]         |
| Estimated hours [__] Priority [Medium v] [Add Task]           |
+--------------------------------------------------------------+
| Daily study-hour limit [4] [Save]                             |
+--------------------------------------------------------------+
| [ Generate Weekly Study Plan ]                                |
+--------------------------------------------------------------+
```

## 2. W1: Weekly Schedule and Overload Warning

```text
+--------------------------------------------------------------+
| W1 Weekly Study Schedule                                      |
| ! [SIMULATED DEMO] DEMO: Impossible Week Report cannot fit    |
| before its due date at the configured 2-hour daily limit.     |
+--------------------------------------------------------------+
| Monday | Tuesday | Wednesday | Thursday | Friday             |
| 2h Task| 2h Task | 2h Task |          |          |            |
+--------------------------------------------------------------+
| W2 Coming in Sprint 2: Complete sessions and progress summary |
+--------------------------------------------------------------+
| W3 Coming in Sprint 2: Instructor deadline publishing         |
+--------------------------------------------------------------+
```

## 3. W2 Wireframe Placeholder

```text
+--------------------------------------------------------------+
| Complete Sessions                                      [FR-05]|
| [ ] Session 2h   [Mark Complete / Actual Hours]               |
+--------------------------------------------------------------+
| Planned vs Completed                                             |
| Planned: ___ h | Completed: ___ h                         [FR-08]|
+--------------------------------------------------------------+
| Coming in Sprint 2 - not implemented in this Sprint            |
+--------------------------------------------------------------+
```

## 4. W3 Wireframe Placeholder

```text
+--------------------------------------------------------------+
| Instructor Deadline Publishing                            [FR-07]|
| Course [SWE301 v] Title [________] Due [____] Effort [__]    |
| [Publish to Enrolled Students]                                 |
+--------------------------------------------------------------+
| Coming in Sprint 2 - not implemented in this Sprint            |
+--------------------------------------------------------------+
```

## 5. Requirements Mapping

| Screen | Requirements |
|---|---|
| Login | NFR-02, role distinction |
| Course CRUD | FR-01 |
| Task form | FR-02 |
| Daily limit | FR-03 |
| Weekly schedule | FR-04 |
| Overload banner | FR-06 |
| W2 placeholder | FR-05, FR-08, clearly not implemented |
| W3 placeholder | FR-07, NFR-02, clearly not implemented |

## 6. Accessibility Guidelines

- Use semantic `<header>`, `<nav>`, `<main>`, `<section>`, `<table>`, and `<form>` elements.
- Pair every input with a visible `<label>`.
- Use Bootstrap 5 responsive classes and visible keyboard focus styles.
- Use text plus color for warnings and success states; do not rely on red/green alone.
- Maintain at least WCAG AA contrast. Use Bootstrap's default accessible text colors or darker custom text if colors are overridden.
- Preserve a logical heading order and add `aria-live="polite"` to the plan result and flash alerts.
