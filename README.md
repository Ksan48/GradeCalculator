# GradeCalculator

## Overview

GradeCalculator is an interactive command-line tool for calculating course grades from weighted assignment categories. It supports manual entry of completed assignments, shows your current grade based on completed work, and provides estimated grade ranges for the remainder of the course.

## Features

- Uses fixed course weights by default:
  - Attendance: 5%
  - Assignments: 20%
  - Quizzes: 10%
  - Exam 1: 20%
  - Exam 2: 20%
  - Final Exam: 25%
- Validates that custom base category weights add up to 100%
- Add completed assignments manually in the terminal
- Optional extra credit categories can be added as bonus items
- View current weighted average and course percent so far
- Get a low/high grade estimate for the remaining assignments
- See percentage and letter grade output

## Run the app

From the project root:

```bash
python main.py
```

Or, after installing the package:

```bash
pip install -e .
gradecalculator
```

## Example workflow

1. Choose whether to use default sample weights or enter your own fixed weights.
2. Enter each completed assignment with category, points earned, and points possible.
3. Review the summary showing current grade, course progress, remaining weight, and estimate range.

## Testing

Run tests with:

```bash
python -m pytest
```
