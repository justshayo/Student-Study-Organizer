from datetime import date, timedelta

from app.domain.scheduler import RuleBasedSchedulingEngine


def make_task(task_id, title, due_date, effort, priority="medium"):
    return {
        "id": task_id,
        "title": title,
        "due_date": due_date,
        "estimated_hours": effort,
        "priority": priority,
    }


def test_normal_spread():
    engine = RuleBasedSchedulingEngine()
    start = date(2026, 12, 15)
    task = make_task(1, "Normal", start + timedelta(days=2), 6)
    result = engine.generate([task], 4, start)

    allocations = [session["planned_hours"] for session in result["sessions"]]
    assert allocations == [2.0, 2.0, 2.0]
    assert result["warnings"] == []


def test_overload_warning():
    engine = RuleBasedSchedulingEngine()
    start = date(2026, 12, 15)
    task = make_task(1, "Impossible", start + timedelta(days=2), 12)
    result = engine.generate([task], 2, start)

    assert result["sessions"] == []
    assert len(result["warnings"]) == 1
    assert "cannot fit" in result["warnings"][0]


def test_empty_tasks():
    engine = RuleBasedSchedulingEngine()
    start = date(2026, 12, 15)
    result = engine.generate([], 4, start)

    assert result["sessions"] == []
    assert result["warnings"] == []
    assert result["end_date"] == start


def test_zero_and_past_deadline_edges():
    engine = RuleBasedSchedulingEngine()
    start = date(2026, 12, 15)
    tasks = [
        make_task(1, "Zero", start + timedelta(days=2), 0),
        make_task(2, "Past", start - timedelta(days=1), 2),
    ]
    result = engine.generate(tasks, 4, start)

    assert result["sessions"] == []
    assert len(result["warnings"]) == 2
    assert "greater than zero" in result["warnings"][0]
    assert "past" in result["warnings"][1]


def test_twenty_tasks_complete_under_three_seconds():
    import time

    engine = RuleBasedSchedulingEngine()
    start = date.today()
    tasks = [
        make_task(
            index,
            f"Task {index}",
            start + timedelta(days=(index % 7) + 1),
            2,
            "medium",
        )
        for index in range(1, 21)
    ]

    began = time.perf_counter()
    result = engine.generate(tasks, 8, start)
    elapsed = time.perf_counter() - began

    assert result["sessions"]
    assert elapsed < 3.0
