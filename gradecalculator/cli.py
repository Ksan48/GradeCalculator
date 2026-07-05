from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .core import (
    DEFAULT_GRADE_SCALE,
    GradeSummary,
    AssignmentRecord,
    calculate_grade_summary,
    letter_grade,
    normalize_weights,
)


def prompt_yes_no(prompt: str) -> bool:
    while True:
        answer = input(f"{prompt} [y/n]: ").strip().lower()
        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        print("Please enter 'y' or 'n'.")


def prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("This value cannot be empty.")


def prompt_float(prompt: str, min_value: float = 0.0, max_value: float = 1000000.0) -> float:
    while True:
        try:
            value = float(input(f"{prompt}: ").strip())
        except ValueError:
            print("Please enter a valid number.")
            continue
        if value < min_value or value > max_value:
            print(f"Please enter a value between {min_value} and {max_value}.")
            continue
        return value


def prompt_grade_scale() -> Dict[str, float]:
    print("\nGrade ranges:")
    for letter, threshold in DEFAULT_GRADE_SCALE.items():
        print(f"  {letter}: {threshold:.0f}% and above")

    if prompt_yes_no("Keep the default grade ranges?"):
        return DEFAULT_GRADE_SCALE

    print("\nEnter custom minimum percentages for each grade.")
    custom_scale: Dict[str, float] = {}
    previous_threshold = 100.0
    for letter in ("A", "B", "C", "D", "E"):
        while True:
            threshold = prompt_float(
                f"Minimum percentage for {letter} [{DEFAULT_GRADE_SCALE[letter]:.0f}]",
                min_value=0.0,
                max_value=previous_threshold,
            )
            if letter != "A" and threshold >= previous_threshold:
                print("Thresholds must decrease from A to E.")
                continue
            custom_scale[letter] = threshold
            previous_threshold = threshold
            break
    return custom_scale


def prompt_attendance() -> Tuple[Optional[float], Optional[float]]:
    if not prompt_yes_no("Does attendance count toward your final grade? [y/n]"):
        return None, None

    weight_percent = prompt_float("Attendance weight (%)", min_value=0.0, max_value=100.0)
    if prompt_yes_no("Will you receive full attendance credit? [y/n]"):
        return weight_percent / 100.0, 100.0

    total_classes = prompt_float("How many total class meetings are there?", min_value=0.01)
    attended_classes = prompt_float(
        "How many classes did you attend?",
        min_value=0.0,
    )
    attendance_score = attended_classes / total_classes * 100.0
    return weight_percent / 100.0, attendance_score


def prompt_extra_credit_weights() -> Dict[str, float]:
    extra_weights: Dict[str, float] = {}
    if not prompt_yes_no("Add optional extra credit categories?"):
        return extra_weights

    print("\nEnter optional extra credit categories.")
    while True:
        category_name = prompt_non_empty("Extra credit category name")
        weight_percent = prompt_float(
            f"Maximum bonus weight for {category_name} (%)",
            min_value=0.0,
            max_value=100.0,
        )
        extra_weights[category_name] = weight_percent / 100.0
        if not prompt_yes_no("Add another extra credit category?"):
            break
    return extra_weights


def prompt_category_weights(
    attendance_weight: Optional[float] = None,
) -> Tuple[Dict[str, float], Dict[str, float]]:
    while True:
        weights: Dict[str, float] = {}
        target_total = 1.0 - attendance_weight if attendance_weight else 1.0
        print(f"\nEnter base category weights. Total must add to {target_total * 100:.0f}%.")
        while True:
            category_name = prompt_non_empty("Category name")
            weight_percent = prompt_float(
                f"Weight for {category_name} (%)", min_value=0.0, max_value=100.0
            )
            weights[category_name] = weight_percent / 100.0
            if not prompt_yes_no("Add another category?"):
                break

        total_weight = sum(weights.values())
        if abs(total_weight - target_total) > 1e-6:
            print(
                f"\nThe total weight is {total_weight * 100:.2f}%. Please re-enter the category weights so they sum to {target_total * 100:.0f}%.\n"
            )
            continue
        return weights, prompt_extra_credit_weights()


def prompt_assignments(weights: Dict[str, float], extra_weights: Dict[str, float]) -> List[AssignmentRecord]:
    print("\nEnter assignments for your course. Use the category names defined above.")
    assignments: List[AssignmentRecord] = []
    category_list = list(weights.keys()) + list(extra_weights.keys())

    while True:
        name = prompt_non_empty("Assignment name")
        print("Categories:")
        for index, category in enumerate(category_list, start=1):
            print(f"  {index}. {category}")

        category_index = int(
            prompt_float(
                "Choose a category by number",
                min_value=1,
                max_value=len(category_list),
            )
        )
        category = category_list[int(category_index) - 1]
        completed = prompt_yes_no("Is this assignment complete?")

        if completed:
            earned = prompt_float("Points earned", min_value=0.0)
            possible = prompt_float("Points possible", min_value=0.01)
        else:
            earned = 0.0
            possible = 0.0

        assignments.append(
            AssignmentRecord(
                name=name,
                category=category,
                earned=earned,
                possible=possible,
                completed=completed,
            )
        )
        if not prompt_yes_no("Add another assignment?"):
            break

    return assignments


def format_percent(value: float) -> str:
    return f"{value:.2f}%"


def print_grade_summary(summary: GradeSummary, grade_scale: Dict[str, float]) -> None:
    print("\nGrade summary:\n")
    print(f"Current weighted average for completed work: {format_percent(summary.normalized_current_grade)} ({summary.current_letter_grade})")
    print(f"Current overall course grade: {format_percent(summary.current_course_percent)}")
    if summary.completed_extra_credit_weight > 0 or summary.remaining_extra_credit_weight > 0:
        print(f"Current extra credit earned: {format_percent(summary.extra_credit_current_bonus)}")
        print(f"Completed extra credit weight: {summary.completed_extra_credit_weight * 100:.0f}%")
        print(f"Remaining extra credit opportunity: {summary.remaining_extra_credit_weight * 100:.0f}%")


def main() -> None:
    print("GradeCalculator interactive CLI")
    print("Enter your fixed category weights and completed assignments.")
    grade_scale = prompt_grade_scale()
    attendance_weight, attendance_score = prompt_attendance()
    weights, extra_weights = prompt_category_weights(attendance_weight)
    assignments = prompt_assignments(weights, extra_weights)
    summary = calculate_grade_summary(
        assignments,
        weights,
        extra_weights,
        grade_scale,
        attendance_weight,
        attendance_score,
    )
    print_grade_summary(summary, grade_scale)


if __name__ == "__main__":
    main()
