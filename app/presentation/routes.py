from datetime import date

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app.application.auth import AuthenticationAndAccessControl, login_session
from app.application.study_plan_service import StudyPlanService


presentation = Blueprint("presentation", __name__)


def repository():
    from flask import current_app
    return current_app.extensions["data_repository"]


def auth_control():
    return AuthenticationAndAccessControl(repository())


def get_current_student():
    user = auth_control().current_user()
    if not user or user["role"] != "student":
        abort(403)
    student = repository().get_student_for_user(user["id"])
    if not student:
        abort(403)
    return user, student


@presentation.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = auth_control().login(
            request.form.get("email", ""),
            request.form.get("password", ""),
        )
        if user:
            login_session(user)
            return redirect(url_for("presentation.dashboard"))
        flash("Invalid simulated demonstration account or password.", "danger")
    return render_template("login.html")


@presentation.route("/logout")
def logout():
    session.clear()
    flash("Logged out of the simulated demonstration.", "success")
    return redirect(url_for("presentation.login"))


@presentation.route("/")
def index():
    if not session.get("user_id"):
        return redirect(url_for("presentation.login"))
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/dashboard")
def dashboard():
    user, student = get_current_student()
    courses = repository().list_courses(student["id"])
    tasks = repository().list_tasks(student["id"])
    plan_data = repository().get_latest_study_plan(student["id"])
    plan = plan_data[0] if plan_data else None
    sessions = plan_data[1] if plan_data else []
    preview = StudyPlanService(repository()).preview_for_student(student["id"])
    return render_template(
        "dashboard.html",
        user=user,
        student=student,
        courses=courses,
        tasks=tasks,
        plan=plan,
        sessions=sessions,
        warnings=preview["warnings"],
    )


@presentation.route("/courses", methods=["POST"])
def add_course():
    _, student = get_current_student()
    name = request.form.get("name", "").strip()
    code = request.form.get("code", "").strip().upper()
    if not name or not code:
        flash("Course name and code are required.", "danger")
        return redirect(url_for("presentation.dashboard"))
    try:
        repository().create_course(student["id"], name, code)
        flash("Course created.", "success")
    except Exception:
        flash("A course with that code already exists.", "danger")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/courses/<int:course_id>/edit", methods=["POST"])
def edit_course(course_id):
    _, student = get_current_student()
    if not repository().get_course(course_id, student["id"]):
        abort(404)
    name = request.form.get("name", "").strip()
    code = request.form.get("code", "").strip().upper()
    if not name or not code:
        flash("Course name and code are required.", "danger")
        return redirect(url_for("presentation.dashboard"))
    try:
        updated = repository().update_course(course_id, student["id"], name, code)
    except Exception:
        flash("A course with that code already exists.", "danger")
        return redirect(url_for("presentation.dashboard"))
    if not updated:
        abort(404)
    flash("Course updated.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/courses/<int:course_id>/delete", methods=["POST"])
def delete_course(course_id):
    _, student = get_current_student()
    if not repository().delete_course(course_id, student["id"]):
        abort(404)
    flash("Course deleted.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/tasks", methods=["POST"])
def add_task():
    _, student = get_current_student()
    course_id = request.form.get("course_id", type=int)
    title = request.form.get("title", "").strip()
    due_date = request.form.get("due_date", "").strip()
    estimated_hours = request.form.get("estimated_hours", type=float)
    priority = request.form.get("priority", "medium")

    if not course_id or not title or not due_date:
        flash("Course, title, and due date are required.", "danger")
        return redirect(url_for("presentation.dashboard"))
    if estimated_hours is None or estimated_hours <= 0:
        flash("Estimated hours must be greater than zero.", "danger")
        return redirect(url_for("presentation.dashboard"))
    try:
        parsed_due = date.fromisoformat(due_date)
    except ValueError:
        flash("Due date is invalid.", "danger")
        return redirect(url_for("presentation.dashboard"))
    if parsed_due < date.today():
        flash("Due date cannot be in the past.", "danger")
        return redirect(url_for("presentation.dashboard"))
    if priority not in {"low", "medium", "high"}:
        flash("Priority is invalid.", "danger")
        return redirect(url_for("presentation.dashboard"))

    task_id = repository().create_task(
        student["id"], course_id, title, due_date,
        estimated_hours, priority,
    )
    if not task_id:
        abort(404)
    flash("Task added.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    _, student = get_current_student()
    if not repository().delete_task(task_id, student["id"]):
        abort(404)
    flash("Task deleted.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/daily-limit", methods=["POST"])
def set_daily_limit():
    _, student = get_current_student()
    daily_limit = request.form.get("daily_limit", type=float)
    if daily_limit is None or daily_limit <= 0:
        flash("Daily study-hour limit must be greater than zero.", "danger")
        return redirect(url_for("presentation.dashboard"))
    repository().set_daily_limit(student["id"], daily_limit)
    flash("Daily study-hour limit updated.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/plans/generate", methods=["POST"])
def generate_plan():
    _, student = get_current_student()
    result = StudyPlanService(repository()).generate_for_student(student["id"])
    for warning in result["warnings"]:
        flash(warning, "warning")
    if not result["sessions"] and not result["warnings"]:
        flash("No active tasks are available. Add a task to create a study plan.",
              "info")
    elif result["sessions"]:
        flash("Weekly study plan generated.", "success")
    return redirect(url_for("presentation.dashboard"))


@presentation.route("/plans/<int:student_id>")
def view_plan(student_id):
    _, student = get_current_student()
    if student_id != student["id"]:
        abort(404)
    plan_data = repository().get_study_plan(
        repository().get_latest_study_plan(student["id"])[0]["id"],
        student["id"],
    ) if repository().get_latest_study_plan(student["id"]) else None
    if not plan_data:
        abort(404)
    return render_template(
        "plan.html",
        user=student,
        plan=plan_data[0],
        sessions=plan_data[1],
    )
