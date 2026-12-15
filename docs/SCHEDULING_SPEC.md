# Scheduling Specification (Issue #3)

## 1. Purpose

The Rule-Based Scheduling Engine generates a study plan for a student's active tasks without exceeding that student's configurable daily study-hour limit. It implements FR-03 and FR-06 for W1.

## 2. Exact Even-Spread Algorithm

1. Start with the plan start date equal to today.
2. Reject or omit tasks whose estimated hours are `<= 0` or whose due date is before today.
3. Sort active tasks by due date ascending, then priority descending (`high`, `medium`, `low`) and task id.
4. Initialize the occupied-hours map to zero for every date from today through the latest valid due date.
5. For each task:
   - Build the available date list from today through the task due date, inclusive.
   - Calculate remaining capacity as the sum of `daily_limit - occupied_hours[date]` for those dates.
   - If capacity is less than the estimated hours (using a 0.01 tolerance), mark the task unschedulable and add an overload warning; do not partially schedule it.
   - Otherwise, calculate `target_per_day = estimated_hours / number_of_available_dates`.
   - Visit the available dates from earliest to latest. Allocate `min(target_per_day, remaining_capacity_at_date)` without exceeding capacity.
   - If this leaves any task hours unscheduled, distribute the remainder over dates that still have capacity, earliest first.
6. Save one `StudySession` per date/task allocation greater than zero.
7. The plan end date is the latest valid task due date or today when no tasks exist.
8. The overload warning must name the task and the unavailable-fit condition.

Past-due tasks and zero-hour tasks are excluded. A plan with no valid tasks returns an empty session list and a clear empty-plan warning rather than an error.

## 3. Overload Rules

- **Daily limit exceeded:** A task is unschedulable when its estimated effort exceeds total remaining capacity before or on the due date.
- **Past due date:** Exclude the task and report it as an invalid edge case.
- **Zero tasks:** Return a successful empty plan.
- **Zero-hour task:** Reject the task with a validation warning.
- **Negative limit:** Reject plan generation and raise a clear validation error.

## 4. Worked Test Cases

### Case 1: Normal spread

- Start date: `2026-12-15`
- Daily limit: 4 hours
- Task: 6 hours due `2026-12-17`
- Available dates: 3
- Target per date: 2 hours
- Expected sessions: 2 hours on 15th, 16th, and 17th.

### Case 2: Overload warning

- Start date: `2026-12-15`
- Daily limit: 2 hours
- Task: 12 hours due `2026-12-17`
- Available capacity: 6 hours
- Expected: 0 sessions for the task and warning `Task ... cannot fit before 2026-12-17 at the configured daily limit`.

### Case 3: Empty task list

- Start date: `2026-12-15`
- Daily limit: 4 hours
- Tasks: none
- Expected: no sessions and one empty-plan response.

### Case 4: Zero/past-deadline edge cases

- Zero-hour task due after today: reject.
- Positive-hour task due `2026-12-14` on start date `2026-12-15`: reject as past due.
- Expected: no sessions and explicit validation warnings.
