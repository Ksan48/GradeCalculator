from dataclasses import dataclass
from typing import Dict, List, Optional

DEFAULT_GRADE_SCALE = {
    "A+": 97.0,
    "A": 93.0,
    "A-": 90.0,
    "B+": 87.0,
    "B": 83.0,
    "B-": 80.0,
    "C+": 77.0,
    "C": 73.0,
    "C-": 70.0,
    "D+": 67.0,
    "D": 63.0,
    "D-": 60.0,
    "F": 0.0,
}

DEFAULT_CATEGORY_WEIGHTS = {
    "Attendance": 0.05,
    "Assignments": 0.20,
    "Quizzes": 0.10,
    "Exam 1": 0.20,
    "Exam 2": 0.20,
    "Final Exam": 0.25,
}


@dataclass
class AssignmentRecord:
    name: str
    category: str
    earned: float
    possible: float
    completed: bool = True


@dataclass
class GradeSummary:
    normalized_current_grade: float
    current_course_percent: float
    completed_weight: float
    remaining_weight: float
    extra_credit_current_bonus: float
    completed_extra_credit_weight: float
    remaining_extra_credit_weight: float
    projected_min_percent: float
    projected_max_percent: float
    current_letter_grade: str
    course_letter_grade: str


def clamp_percentage(value: float) -> float:
    return max(0.0, min(100.0, value))


def letter_grade(score: float, grade_scale: Optional[Dict[str, float]] = None) -> str:
    grade_scale = grade_scale or DEFAULT_GRADE_SCALE
    score = clamp_percentage(score)
    for letter, threshold in sorted(grade_scale.items(), key=lambda item: -item[1]):
        if score >= threshold:
            return letter
    return "F"


def normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("Total category weight must be greater than zero.")
    return {category: value / total for category, value in weights.items()}


def calculate_category_totals(
    assignments: List[AssignmentRecord], weights: Dict[str, float]
) -> Dict[str, Dict[str, float]]:
    totals: Dict[str, Dict[str, float]] = {}
    for assignment in assignments:
        if not assignment.completed or assignment.possible <= 0:
            continue
        totals.setdefault(assignment.category, {"earned": 0.0, "possible": 0.0})
        totals[assignment.category]["earned"] += assignment.earned
        totals[assignment.category]["possible"] += assignment.possible
    return totals


def calculate_grade_summary(
    assignments: List[AssignmentRecord],
    weights: Dict[str, float],
    extra_weights: Optional[Dict[str, float]] = None,
) -> GradeSummary:
    extra_weights = extra_weights or {}
    weights = normalize_weights(weights)
    category_totals = calculate_category_totals(assignments, weights)
    extra_totals = calculate_category_totals(assignments, extra_weights)

    total_course_percent = 0.0
    completed_weight = 0.0
    for category, totals in category_totals.items():
        weight = weights.get(category, 0.0)
        if totals["possible"] <= 0 or weight <= 0:
            continue
        completed_weight += weight
        category_percent = totals["earned"] / totals["possible"] * 100.0
        total_course_percent += category_percent * weight / 100.0

    remaining_weight = max(0.0, 1.0 - completed_weight)
    normalized_current_grade = (
        (total_course_percent / completed_weight * 100.0)
        if completed_weight > 0
        else 0.0
    )
    base_current_percent = total_course_percent * 100.0

    extra_credit_current_bonus = 0.0
    completed_extra_credit_weight = 0.0
    total_extra_credit_weight = sum(extra_weights.values())
    for category, totals in extra_totals.items():
        weight = extra_weights.get(category, 0.0)
        if totals["possible"] <= 0 or weight <= 0:
            continue
        completed_extra_credit_weight += weight
        extra_credit_current_bonus += totals["earned"] / totals["possible"] * weight * 100.0

    remaining_extra_credit_weight = max(0.0, total_extra_credit_weight - completed_extra_credit_weight)
    projected_min_percent = max(0.0, base_current_percent + extra_credit_current_bonus)
    projected_max_percent = max(
        0.0,
        projected_min_percent + remaining_weight * 100.0 + remaining_extra_credit_weight * 100.0,
    )

    return GradeSummary(
        normalized_current_grade=clamp_percentage(normalized_current_grade),
        current_course_percent=clamp_percentage(projected_min_percent),
        completed_weight=completed_weight,
        remaining_weight=remaining_weight,
        extra_credit_current_bonus=extra_credit_current_bonus,
        completed_extra_credit_weight=completed_extra_credit_weight,
        remaining_extra_credit_weight=remaining_extra_credit_weight,
        projected_min_percent=projected_min_percent,
        projected_max_percent=projected_max_percent,
        current_letter_grade=letter_grade(normalized_current_grade),
        course_letter_grade=letter_grade(projected_min_percent),
    )
