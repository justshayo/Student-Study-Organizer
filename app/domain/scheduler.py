from collections import defaultdict
from datetime import date, timedelta


class RuleBasedSchedulingEngine:
    """Even-spread scheduling engine for the 4-tier W1 implementation."""

    PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}

    def generate(self, tasks, daily_limit, start_date=None):
        if daily_limit is None or daily_limit <= 0:
            raise ValueError("Daily study-hour limit must be greater than zero.")

        start_date = start_date or date.today()
        occupied = defaultdict(float)
        sessions = []
        warnings = []

        valid_tasks = []
        for task in tasks:
            due = task["due_date"]
            effort = float(task["estimated_hours"])
            if effort <= 0:
                warnings.append(
                    f"Task '{task['title']}' was rejected because estimated hours must be greater than zero."
                )
            elif due < start_date:
                warnings.append(
                    f"Task '{task['title']}' was rejected because its due date is in the past."
                )
            else:
                valid_tasks.append(task)

        priority_sort = lambda task: (
            task["due_date"],
            self.PRIORITY_ORDER.get(task["priority"], 3),
            task["id"],
        )
        valid_tasks.sort(key=priority_sort)

        for task in valid_tasks:
            due = task["due_date"]
            effort = float(task["estimated_hours"])
            dates = []
            current = start_date
            while current <= due:
                dates.append(current)
                current += timedelta(days=1)

            capacity = sum(
                max(0.0, float(daily_limit) - occupied[current_date])
                for current_date in dates
            )
            if capacity + 0.01 < effort:
                warnings.append(
                    f"Task '{task['title']}' cannot fit before {due.isoformat()} "
                    f"at the configured daily limit of {daily_limit:g} hours."
                )
                continue

            remaining = effort
            target = effort / len(dates)

            # First distribute evenly over the available dates.
            for current_date in dates:
                if remaining <= 0.01:
                    break
                available = float(daily_limit) - occupied[current_date]
                allocation = min(target, available, remaining)
                if allocation > 0.01:
                    allocation = round(allocation, 2)
                    sessions.append({
                        "task_id": task["id"],
                        "session_date": current_date,
                        "planned_hours": allocation,
                    })
                    occupied[current_date] += allocation
                    remaining -= allocation

            # If rounding or prior overlap leaves a small remainder, fill it
            # earliest first across dates that still have capacity.
            for current_date in dates:
                if remaining <= 0.01:
                    break
                available = float(daily_limit) - occupied[current_date]
                allocation = min(available, remaining)
                if allocation > 0.01:
                    allocation = round(allocation, 2)
                    sessions.append({
                        "task_id": task["id"],
                        "session_date": current_date,
                        "planned_hours": allocation,
                    })
                    occupied[current_date] += allocation
                    remaining -= allocation

        end_date = max(
            (task["due_date"] for task in valid_tasks),
            default=start_date,
        )
        return {
            "start_date": start_date,
            "end_date": end_date,
            "sessions": sessions,
            "warnings": warnings,
        }
