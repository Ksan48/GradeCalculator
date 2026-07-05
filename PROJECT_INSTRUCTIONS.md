# GradeCalculator Project Instructions

## What was built

- Interactive command-line grade calculator for Python.
- Manual course category weight entry is required; category weights are not pre-populated.
- CLI prompts allow manual entry of completed assignments and optional extra credit.
- Default grade ranges are used for letters: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, E ≥ 0.
- Calculates:
  - current weighted average for completed work
  - current course percent so far
  - remaining course weight
  - projected minimum and maximum final grade range
  - letter grades for percentages
- Includes unit tests with `pytest`.

## File structure

- `main.py` — entrypoint for running the CLI.
- `gradecalculator/` — package code.
  - `__init__.py`
  - `core.py` — grade calculation logic.
  - `cli.py` — interactive terminal prompts and display.
- `tests/test_core.py` — unit tests for grading functions.
- `pyproject.toml` — packaging metadata and test dependencies.
- `README.md` — project description and usage.
- `.gitignore` — Python ignores.
- `PROJECT_INSTRUCTIONS.md` — this instruction summary.

## How to run

From the project root:

```bash
python3 main.py
```

Or install locally and use the console script:

```bash
pip install -e .
gradecalculator
```

## How to test

Install dependencies if needed:

```bash
python3 -m pip install pytest
```

Run tests:

```bash
python3 -m pytest -q
```

## Git history

- Completed initial package creation and CLI implementation.
- Added support for default fixed weights and optional extra credit.
- Added unit tests and verified all tests pass.
- Committed changes with a descriptive commit message.

## Notes for a new chat

- The project is ready for further enhancements.
- Use this file to explain what work has been done and what the current project structure is.
- The CLI currently validates custom base weights must sum to 100%.
