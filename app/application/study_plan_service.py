from datetime import date

from app.domain.scheduler import RuleBasedSchedulingEngine


class StudyPlanService:
    def __init__(self, repository):
        self.repository = repository
        self.scheduler = RuleBasedSchedulingEngine()

    def _build_plan(self, student_id):
        student = self.repository.get_student_by_id(student_id)
        if not student:
            raise LookupError("Student not found")

        task_rows = self.repository.list_tasks(student_id)
        tasks = []
        for row in task_rows:
            due = date.fromisoformat(row["due_date"])
            tasks.append({
                "id": row["id"],
                "title": row["title"],
                "due_date": due,
                "estimated_hours": row["estimated_hours"],
                "priority": row["priority"],
            })

        result = self.scheduler.generate(
            tasks,
            float(student["daily_study_hour_limit"]),
            date.today(),
        )
        return student, result

    def preview_for_student(self, student_id):
        _, result = self._build_plan(student_id)
        return {
            "sessions": result["sessions"],
            "warnings": result["warnings"],
        }

    def generate_for_student(self, student_id):
        student, result = self._build_plan(student_id)
        plan_id = self.repository.save_study_plan(
            student_id,
            result["start_date"],
            result["end_date"],
            float(student["daily_study_hour_limit"]),
            result["sessions"],
        )
        return {
            "plan_id": plan_id,
            "sessions": result["sessions"],
            "warnings": result["warnings"],
        }
