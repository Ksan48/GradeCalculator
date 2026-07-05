from gradecalculator.core import (
    AssignmentRecord,
    calculate_grade_summary,
    letter_grade,
)


def test_letter_grade_thresholds() -> None:
    assert letter_grade(98.0) == "A"
    assert letter_grade(89.0) == "B"
    assert letter_grade(79.0) == "C"
    assert letter_grade(69.0) == "D"
    assert letter_grade(59.0) == "E"


def test_calculate_grade_summary_with_completed_assignments() -> None:
    assignments = [
        AssignmentRecord(name="A1", category="Assignments", earned=45, possible=50),
        AssignmentRecord(name="Q1", category="Quizzes", earned=18, possible=20),
    ]

    weights = {
        "Attendance": 0.05,
        "Assignments": 0.20,
        "Quizzes": 0.10,
        "Exam 1": 0.20,
        "Exam 2": 0.20,
        "Final Exam": 0.25,
    }
    summary = calculate_grade_summary(assignments, weights)

    assert summary.completed_weight == 0.2 + 0.1
    assert summary.current_course_percent > 0
    assert summary.normalized_current_grade > 0
    assert summary.projected_max_percent >= summary.projected_min_percent


def test_calculate_grade_summary_with_extra_credit() -> None:
    assignments = [
        AssignmentRecord(name="HW1", category="Homework", earned=10, possible=10),
        AssignmentRecord(name="Bonus", category="Extra Credit", earned=1, possible=1),
    ]

    summary = calculate_grade_summary(
        assignments,
        {"Homework": 1.0},
        {"Extra Credit": 0.05},
    )

    assert summary.extra_credit_current_bonus == 5.0
    assert summary.projected_min_percent == 105.0
    assert summary.projected_max_percent == 105.0


def test_calculate_grade_summary_with_missing_assignments() -> None:
    assignments = [
        AssignmentRecord(name="Attendance1", category="Attendance", earned=5, possible=5),
    ]

    weights = {
        "Attendance": 0.05,
        "Assignments": 0.20,
        "Quizzes": 0.10,
        "Exam 1": 0.20,
        "Exam 2": 0.20,
        "Final Exam": 0.25,
    }
    summary = calculate_grade_summary(assignments, weights)

    assert summary.completed_weight == 0.05
    assert summary.projected_min_percent == summary.current_course_percent
    assert summary.projected_max_percent > summary.projected_min_percent


def test_calculate_grade_summary_with_attendance_weight() -> None:
    summary = calculate_grade_summary(
        [],
        {"Assignments": 0.95},
        attendance_weight=0.05,
        attendance_score=90.0,
    )

    assert summary.current_course_percent == 4.5
    assert summary.projected_min_percent == 4.5
    assert summary.projected_max_percent == 99.5
