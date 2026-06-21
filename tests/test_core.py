from gradecalculator.core import (
    AssignmentRecord,
    calculate_grade_summary,
    DEFAULT_CATEGORY_WEIGHTS,
    letter_grade,
)


def test_letter_grade_thresholds() -> None:
    assert letter_grade(98.0) == "A+"
    assert letter_grade(94.0) == "A"
    assert letter_grade(91.0) == "A-"
    assert letter_grade(85.0) == "B"
    assert letter_grade(74.0) == "C"
    assert letter_grade(58.0) == "F"


def test_calculate_grade_summary_with_completed_assignments() -> None:
    assignments = [
        AssignmentRecord(name="A1", category="Assignments", earned=45, possible=50),
        AssignmentRecord(name="Q1", category="Quizzes", earned=18, possible=20),
    ]

    summary = calculate_grade_summary(assignments, DEFAULT_CATEGORY_WEIGHTS)

    assert summary.completed_weight == DEFAULT_CATEGORY_WEIGHTS["Assignments"] + DEFAULT_CATEGORY_WEIGHTS["Quizzes"]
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

    summary = calculate_grade_summary(assignments, DEFAULT_CATEGORY_WEIGHTS)

    assert summary.completed_weight == DEFAULT_CATEGORY_WEIGHTS["Attendance"]
    assert summary.projected_min_percent == summary.current_course_percent
    assert summary.projected_max_percent > summary.projected_min_percent
