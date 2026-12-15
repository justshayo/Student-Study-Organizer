import sqlite3

from werkzeug.security import check_password_hash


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


def test_student1_cannot_access_student2_courses_tasks_or_plans(client, repository):
    login(client)

    student2 = repository.get_student_for_user(
        repository.get_user_by_email("demo.student2@example.edu")["id"]
    )
    student2_courses = repository.list_courses(student2["id"])

    assert student2_courses
    student2_course_id = student2_courses[0]["id"]

    student2_tasks = repository.list_tasks(student2["id"])
    assert student2_tasks
    student2_task_id = student2_tasks[0]["id"]

    denied_requests = [
        ("/courses/{}/edit".format(student2_course_id), "post"),
        ("/courses/{}/delete".format(student2_course_id), "post"),
        ("/tasks/{}/delete".format(student2_task_id), "post"),
        ("/plans/{}".format(student2["id"]), "get"),
    ]

    for path, method in denied_requests:
        response = (
            client.post(path)
            if method == "post"
            else client.get(path)
        )
        assert response.status_code in (403, 404)
