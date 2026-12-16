# AGENTS.md — Standing rules for AI agents working on PyBI Studio

## Project identity
- App name: **PyBI Studio**
- Purpose: a Streamlit BI tool for non-programmers
- Entry point: `app.py` → `streamlit run app.py`

## Hard rules
1. **Never hardcode column names.** All logic must work with any dataset.
2. **Logic lives in `src/`, UI lives in `pages/`.** Pages only call `src/` functions and display results.
3. **Keep files under ~200 lines.** Split into helpers if a file grows.
4. **Every function must have a docstring** explaining what it does and why.
5. **Clear error messages** for every failure — empty file, wrong format, too few rows, etc.
6. **Do not add new libraries** without asking the user first.
7. **Build one module at a time**, then stop and explain before continuing.
8. **Do not edit files outside the active module** without asking.
9. **Log all user prompts.** Every new prompt or question from the user must be appended to `user_prompts.txt` and `pybi-studio/reports/user_prompts.txt`.

## Self-annealing
When something breaks:
1. Read the error message and stack trace.
2. Fix the script and test it.
3. Update this directive with what was learned.

## Stack
- Streamlit · pandas · Plotly · scikit-learn · numpy · openpyxl
