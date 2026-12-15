import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash


class DataRepositoryLayer:
    """SQLite-only persistence behind the domain and application layers."""

    def __init__(self, database_path):
        self.database_path = str(database_path)

    def connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        schema_path = Path(__file__).resolve().parents[2] / "schema.sql"
        connection = self.connect()
        try:
            connection.executescript(schema_path.read_text())
            connection.commit()
        finally:
            connection.close()

    def get_user_by_email(self, email):
        connection = self.connect()
        try:
            return connection.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
        finally:
            connection.close()

    def get_user_by_id(self, user_id):
        connection = self.connect()
        try:
            return connection.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()
        finally:
            connection.close()

    def get_student_for_user(self, user_id):
        connection = self.connect()
        try:
            return connection.execute(
                "SELECT * FROM students WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            connection.close()

    def get_student_by_id(self, student_id):
        connection = self.connect()
        try:
            return connection.execute(
                "SELECT * FROM students WHERE id = ?", (student_id,)
            ).fetchone()
        finally:
            connection.close()

    def get_instructor_for_user(self, user_id):
        connection = self.connect()
        try:
            return connection.execute(
                "SELECT * FROM instructors WHERE user_id = ?", (user_id,)
            ).fetchone()
        finally:
            connection.close()

    def set_daily_limit(self, student_id, daily_limit):
        connection = self.connect()
        try:
            connection.execute(
                "UPDATE students SET daily_study_hour_limit = ? WHERE id = ?",
                (daily_limit, student_id),
            )
            connection.commit()
        finally:
            connection.close()

    def list_courses(self, student_id):
        connection = self.connect()
        try:
            return connection.execute(
                """
                SELECT c.* FROM courses c
                JOIN enrollments e ON e.course_id = c.id
                WHERE e.student_id = ?
                ORDER BY c.code
                """,
                (student_id,),
            ).fetchall()
        finally:
            connection.close()

    def get_course(self, course_id, student_id):
        connection = self.connect()
        try:
            return connection.execute(
                """
                SELECT c.* FROM courses c
                JOIN enrollments e ON e.course_id = c.id
                WHERE c.id = ? AND e.student_id = ?
                """,
                (course_id, student_id),
            ).fetchone()
        finally:
            connection.close()

    def create_course(self, student_id, name, code):
        connection = self.connect()
        try:
            cursor = connection.execute(
                "INSERT INTO courses (name, code) VALUES (?, ?)",
                (name, code),
            )
            course_id = cursor.lastrowid
            connection.execute(
                "INSERT INTO enrollments (student_id, course_id, enrollment_date) "
                "VALUES (?, ?, date('now'))",
                (student_id, course_id),
            )
            connection.commit()
            return course_id
        except sqlite3.IntegrityError:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_course(self, course_id, student_id, name, code):
        connection = self.connect()
        try:
            ownership = connection.execute(
                "SELECT 1 FROM enrollments WHERE course_id = ? AND student_id = ?",
                (course_id, student_id),
            ).fetchone()
            if not ownership:
                return False
            cursor = connection.execute(
                "UPDATE courses SET name = ?, code = ? WHERE id = ?",
                (name, code, course_id),
            )
            connection.commit()
            return cursor.rowcount == 1
        except sqlite3.IntegrityError:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete_course(self, course_id, student_id):
        connection = self.connect()
        try:
            ownership = connection.execute(
                "SELECT 1 FROM enrollments WHERE course_id = ? AND student_id = ?",
                (course_id, student_id),
            ).fetchone()
            if not ownership:
                return False
            connection.execute("DELETE FROM courses WHERE id = ?", (course_id,))
            connection.commit()
            return True
        finally:
            connection.close()

    def list_tasks(self, student_id):
        connection = self.connect()
        try:
            return connection.execute(
                """
                SELECT t.*, c.code AS course_code
                FROM tasks t
                JOIN courses c ON c.id = t.course_id
                WHERE t.student_id = ? AND t.status = 'active'
                ORDER BY t.due_date, t.priority
                """,
                (student_id,),
            ).fetchall()
        finally:
            connection.close()

    def create_task(self, student_id, course_id, title, due_date,
                    estimated_hours, priority):
        connection = self.connect()
        try:
            course = connection.execute(
                "SELECT 1 FROM enrollments WHERE course_id = ? AND student_id = ?",
                (course_id, student_id),
            ).fetchone()
            if not course:
                return None
            cursor = connection.execute(
                """
                INSERT INTO tasks
                    (student_id, course_id, title, due_date, estimated_hours, priority)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (student_id, course_id, title, due_date,
                 estimated_hours, priority),
            )
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()

    def delete_task(self, task_id, student_id):
        connection = self.connect()
        try:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ? AND student_id = ?",
                (task_id, student_id),
            )
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()

    def save_study_plan(self, student_id, start_date, end_date,
                        daily_limit, sessions):
        connection = self.connect()
        try:
            connection.execute(
                "DELETE FROM study_plans WHERE student_id = ?", (student_id,)
            )
            cursor = connection.execute(
                """
                INSERT INTO study_plans
                    (student_id, start_date, end_date, daily_hour_limit, generated_at)
                VALUES (?, ?, ?, ?, datetime('now'))
                """,
                (student_id, start_date.isoformat(), end_date.isoformat(),
                 daily_limit),
            )
            plan_id = cursor.lastrowid
            for session in sessions:
                connection.execute(
                    """
                    INSERT INTO study_sessions
                        (plan_id, task_id, session_date, planned_hours)
                    VALUES (?, ?, ?, ?)
                    """,
                    (plan_id, session["task_id"],
                     session["session_date"].isoformat(),
                     session["planned_hours"]),
                )
            connection.commit()
            return plan_id
        finally:
            connection.close()

    def get_study_plan(self, plan_id, student_id):
        connection = self.connect()
        try:
            plan = connection.execute(
                "SELECT * FROM study_plans WHERE id = ? AND student_id = ?",
                (plan_id, student_id),
            ).fetchone()
            if not plan:
                return None
            sessions = connection.execute(
                """
                SELECT ss.*, t.title AS task_title, c.code AS course_code
                FROM study_sessions ss
                JOIN tasks t ON t.id = ss.task_id
                JOIN courses c ON c.id = t.course_id
                WHERE ss.plan_id = ?
                ORDER BY ss.session_date
                """,
                (plan_id,),
            ).fetchall()
            return plan, sessions
        finally:
            connection.close()

    def get_latest_study_plan(self, student_id):
        connection = self.connect()
        try:
            plan = connection.execute(
                """
                SELECT * FROM study_plans
                WHERE student_id = ?
                ORDER BY id DESC LIMIT 1
                """,
                (student_id,),
            ).fetchone()
            if not plan:
                return None
            sessions = connection.execute(
                """
                SELECT ss.*, t.title AS task_title, c.code AS course_code
                FROM study_sessions ss
                JOIN tasks t ON t.id = ss.task_id
                JOIN courses c ON c.id = t.course_id
                WHERE ss.plan_id = ?
                ORDER BY ss.session_date
                """,
                (plan["id"],),
            ).fetchall()
            return plan, sessions
        finally:
            connection.close()
