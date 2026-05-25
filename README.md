# Homework 6: Evaluations

This repository evaluates a recipe assistant backed by the fixed collection in
`recipes.json`. The workflow covers manual scenarios, human labels, an LLM judge,
alignment measurement, an improved grounded judge, and an optional 75-question
synthetic evaluation.

## Contents

- `recipe_agent.py` and `recipe_tools.py`: recipe assistant and fixed-data tools.
- `scenarios.csv`: 31 hand-written evaluation scenarios across supported, unsupported,
  out-of-scope, and adversarial-style requests.
- `run_scenarios.py`: runs an input CSV through the agent and records outputs, usage,
  and estimated cost.
- `inspect_almond.py`: displays the required substitution scenario for human review.
- `label_results_cli.py`: resumable interactive human-label tool.
- `judge.py`: baseline LLM judge.
- `compare_alignment.py`: human-versus-judge metrics and almond-scenario evidence.
- `judge_improved.py` and `run_improved_judge.py`: stricter judge grounded in recipe data.
- `generate_synthetic_scenarios.py` and `run_synthetic_pipeline.py`: optional bonus run.
- `summarize_homework_answers.py`: prints values needed for the homework form.

Generated outputs include `results.json`, `labels.csv`, `results_judged.json`,
`alignment_report.json`, `results_judged_improved.json`, and the optional synthetic
files.

## Setup

Install dependencies and configure an OpenAI API key:

```powershell
uv sync
Copy-Item .env.example .env
```

Add your key to `.env`:

```text
OPENAI_API_KEY=your-key-here
```

Do not commit `.env`.

## Required Workflow

Run these commands in order:

```powershell
uv run python run_scenarios.py
uv run python inspect_almond.py
uv run python label_results_cli.py
uv run python judge.py
uv run python compare_alignment.py
uv run python run_improved_judge.py
uv run python summarize_homework_answers.py
```

`label_results_cli.py` saves after each answer. You can type `q` and rerun it later
without losing labels.

The improved-judge runner writes both `results_judged_improved.json` and, after human
labels exist, `alignment_report_improved.json` and `alignment_report_improved.txt`.

If the homework form provides cost answer choices, ask the summary script to identify
the nearest one:

```powershell
uv run python summarize_homework_answers.py --cost-options 0.0001 0.0002 0.0005
```

Replace those example numbers with the actual choices shown on the form.

## Bonus Workflow

Run after the required workflow:

```powershell
uv run python generate_synthetic_scenarios.py
uv run python run_synthetic_pipeline.py
uv run python summarize_homework_answers.py
```

The generator uses structured LLM output to create exactly five questions per recipe:
`factual`, `how-to`, `detail`, `substitution`, and `comparison`. With 15 recipes, it
writes 75 rows to `synthetic_scenarios.csv`.

## Filling The Homework Form

Use `summarize_homework_answers.py` for the concise answer list:

- Q1 uses your almond-milk human label and its comment. A bad label should include a
  comment explaining the unsupported substitution advice.
- Q2 prints the exact recorded cost from `results.json`; provide the form choices with
  `--cost-options` to calculate the nearest choice without guessing.
- Q3 and Q4 report the human bad total and baseline judge bad total.
- Q5 and Q6 report almond-milk agreement and the baseline judge reasoning.
- Q7 reports disagreement counts before and after the stricter judge.
- Q8 is printed when the optional synthetic judged output exists.

Review `alignment_report.txt` and `alignment_report_improved.txt` for metric details,
including false positives, false negatives, and disagreement questions.
