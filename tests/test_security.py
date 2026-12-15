import sqlite3

from werkzeug.security import check_password_hash

from app.application.study_plan_service import StudyPlanService


def login(client, email="demo.student1@example.edu"):
    return client.post(
        "/login",
        data={"email": email, "password": "demo1234"},
        follow_redirects=False,
    )


def test_password_hashes_are_salted(repository):
    connection = repository.connect()
    try:
        hashes = [
            row["password_hash"]
            for row in connection.execute("SELECT password_hash FROM users")
        ]
    finally:
        connection.close()

    assert len(hashes) == 3
    assert len(set(hashes)) == 3
    assert all(hash_value.startswith(("scrypt:", "pbkdf2:")) for hash_value in hashes)
    assert all(check_password_hash(hash_value, "demo1234") for hash_value in hashes)


def test_logged_out_root_redirects_to_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_seeded_dashboard_shows_overload_warning_before_generation(client):
    login(client)
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"Overload warning" in response.data
    assert b"DEMO: Impossible Week Report" in response.data
    assert b"cannot fit before" in response.data


def test_generating_plan_keeps_overload_warning_visible(client):
    login(client)
    response = client.post("/plans/generate", follow_redirects=True)

    assert response.status_code == 200
    assert b"Overload warning" in response.data
    assert b"DEMO: Impossible Week Report" in response.data
    assert b"cannot fit before" in response.data


def test_student1_cannot_view_edit_or_delete_student2_data(client, repository):
    student2 = repository.get_student_for_user(
        repository.get_user_by_email("demo.student2@example.edu")["id"]
    )
    student2_courses = repository.list_courses(student2["id"])

    assert student2_courses
    student2_course_id = student2_courses[0]["id"]

    student2_tasks = repository.list_tasks(student2["id"])
    assert student2_tasks
    student2_task_id = student2_tasks[0]["id"]

    student2_plan = StudyPlanService(repository).generate_for_student(student2["id"])
    assert student2_plan["plan_id"]

    login(client)
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert b"Simulated Student Two Course" not in dashboard.data
    assert b"DEMO: Student Two Practice Task" not in dashboard.data

    denied_requests = [
        ("edit Student 2's course", client.post(
            "/courses/{}/edit".format(student2_course_id)
        )),
        ("delete Student 2's course", client.post(
            "/courses/{}/delete".format(student2_course_id)
        )),
        ("delete Student 2's task", client.post(
            "/tasks/{}/delete".format(student2_task_id)
        )),
        ("view Student 2's study plan", client.get(
            "/plans/{}".format(student2["id"])
        )),
    ]

    for action, response in denied_requests:
        assert response.status_code in (403, 404), action
