from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class User:
    id: int
    name: str
    email: str
    password_hash: str
    role: str


@dataclass
class Student:
    id: int
    user_id: int
    daily_study_hour_limit: float


@dataclass
class Instructor:
    id: int
    user_id: int


@dataclass
class Course:
    id: int
    instructor_id: Optional[int]
    name: str
    code: str


@dataclass
class Enrollment:
    id: int
    student_id: int
    course_id: int
    enrollment_date: str


@dataclass
class Task:
    id: int
    student_id: int
    course_id: int
    title: str
    due_date: date
    estimated_hours: float
    priority: str
    status: str = "active"


@dataclass
class StudyPlan:
    id: int
    student_id: int
    start_date: date
    end_date: date
    daily_hour_limit: float
    generated_at: str


@dataclass
class StudySession:
    id: int
    plan_id: int
    task_id: int
    session_date: date
    planned_hours: float
    actual_hours: float = 0.0
    status: str = "planned"
    completed_at: Optional[str] = None
