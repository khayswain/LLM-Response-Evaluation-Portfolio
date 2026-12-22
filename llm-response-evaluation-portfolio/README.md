# LLM Response Evaluation Portfolio

A beginner-friendly, reproducible AI response evaluation project. All prompts, candidate responses and scores are synthetic practice examples, not results from a live model or independent raters.

## Contents
- `data/evaluations.csv`: 12 labeled examples across instruction following, accuracy, relevance and clarity.
- `docs/rubric.md`: scoring criteria and evaluation process.
- `scripts/summarize.py`: standard-library Python validation and score summary.

## Run locally
From the repository root, run:
```bash
python scripts/summarize.py
```
Python 3 is required; no external packages are needed. The script validates the schema, IDs and score ranges, then prints average scores by dimension and category.

## Method
Each example contains a prompt, candidate response, four scores from 1 to 5, and a rationale. Strong and weak responses illustrate evaluation decisions. Scores are subjective, not benchmark results.

## Limitations
Small, manually constructed dataset; no independent raters or inter-rater reliability measurement. Do not use these results to compare commercial models. Review and expand the examples to demonstrate your own evaluation process.
