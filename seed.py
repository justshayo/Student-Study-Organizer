from datetime import date, timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

from app import create_app
from app.application.study_plan_service import StudyPlanService


DEMO_PASSWORD = "demo1234"


def seed_database(database_path):
    app = create_app({"DATABASE": str(database_path), "TESTING": False})
    repository = app.extensions["data_repository"]
    repository.initialize()
    connection = repository.connect()
    try:
        student1_user_id = connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'student')
            """,
            (
                "Demo Student One",
                "demo.student1@example.edu",
                generate_password_hash(DEMO_PASSWORD),
            ),
        ).lastrowid
        student1_id = connection.execute(
            "INSERT INTO students (user_id, daily_study_hour_limit) "
            "VALUES (?, ?)",
            (student1_user_id, 2.0),
        ).lastrowid

        student2_user_id = connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'student')
            """,
            (
                "Demo Student Two",
                "demo.student2@example.edu",
                generate_password_hash(DEMO_PASSWORD),
            ),
        ).lastrowid
        student2_id = connection.execute(
            "INSERT INTO students (user_id, daily_study_hour_limit) "
            "VALUES (?, ?)",
            (student2_user_id, 3.0),
        ).lastrowid

        instructor_user_id = connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'instructor')
            """,
            (
                "Demo Instructor",
                "demo.instructor@example.edu",
                generate_password_hash(DEMO_PASSWORD),
            ),
        ).lastrowid
        instructor_id = connection.execute(
            "INSERT INTO instructors (user_id) VALUES (?)",
            (instructor_user_id,),
        ).lastrowid

        swe301_id = connection.execute(
            "INSERT INTO courses (instructor_id, name, code) VALUES (?, ?, ?)",
            (instructor_id, "Software Process and Methodologies", "SWE301"),
        ).lastrowid
        swe201_id = connection.execute(
            "INSERT INTO courses (instructor_id, name, code) VALUES (?, ?, ?)",
            (instructor_id, "Software Engineering Fundamentals", "SWE201"),
        ).lastrowid
        cs310_id = connection.execute(
            "INSERT INTO courses (instructor_id, name, code) VALUES (?, ?, ?)",
            (instructor_id, "Data Structures and Algorithms", "CS310"),
        ).lastrowid
        swe202_id = connection.execute(
            "INSERT INTO courses (instructor_id, name, code) VALUES (?, ?, ?)",
            (instructor_id, "Simulated Student Two Course", "SWE202"),
        ).lastrowid

        today = date.today()
        for student_id in (student1_id,):
            connection.execute(
                "INSERT INTO enrollments "
                "(student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
                (student_id, swe301_id, today.isoformat()),
            )
            connection.execute(
                "INSERT INTO enrollments "
                "(student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
                (student_id, swe201_id, today.isoformat()),
            )
            connection.execute(
                "INSERT INTO enrollments "
                "(student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
                (student_id, cs310_id, today.isoformat()),
            )
        connection.execute(
            "INSERT INTO enrollments "
            "(student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
            (student2_id, swe202_id, today.isoformat()),
        )

        connection.execute(
            """
            INSERT INTO tasks
                (student_id, course_id, title, due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, 'high')
            """,
            (
                student1_id,
                swe301_id,
                "DEMO: Impossible Week Report",
                (today + timedelta(days=3)).isoformat(),
                12.0,
            ),
        )
        connection.execute(
            """
            INSERT INTO tasks
                (student_id, course_id, title, due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, 'medium')
            """,
            (
                student1_id,
                swe301_id,
                "DEMO: SWE301 Sprint Review",
                (today + timedelta(days=8)).isoformat(),
                6.0,
            ),
        )
        connection.execute(
            """
            INSERT INTO tasks
                (student_id, course_id, title, due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, 'medium')
            """,
            (
                student1_id,
                swe201_id,
                "DEMO: SWE201 Study Notes",
                (today + timedelta(days=5)).isoformat(),
                4.0,
            ),
        )
        connection.execute(
            """
            INSERT INTO tasks
                (student_id, course_id, title, due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, 'medium')
            """,
            (
                student1_id,
                cs310_id,
                "DEMO: CS310 Data Structures Problem Set",
                (today + timedelta(days=10)).isoformat(),
                6.0,
            ),
        )
        connection.execute(
            """
            INSERT INTO tasks
                (student_id, course_id, title, due_date, estimated_hours, priority)
            VALUES (?, ?, ?, ?, ?, 'low')
            """,
            (
                student2_id,
                swe202_id,
                "DEMO: Student Two Practice Task",
                (today + timedelta(days=6)).isoformat(),
                3.0,
            ),
        )
        connection.commit()
    finally:
        connection.close()

    StudyPlanService(repository).generate_for_student(student1_id)


if __name__ == "__main__":
    database_path = (
        Path(__file__).resolve().parent / "instance" / "student_study.db"
    )
    database_path.parent.mkdir(parents=True, exist_ok=True)
    seed_database(database_path)
    print(f"Seeded clearly labeled simulated demo data at {database_path}")
