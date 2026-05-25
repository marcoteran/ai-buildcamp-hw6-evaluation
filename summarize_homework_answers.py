import argparse
import csv
import json
from pathlib import Path


TARGET_QUESTION = "Can I substitute almond milk in the pancakes?"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else None


def read_labels():
    if not Path("labels.csv").exists():
        return None
    with open("labels.csv", newline="", encoding="utf-8") as f:
        return {row["question"]: row for row in csv.DictReader(f)}


def judged_map(rows):
    return {row["question"]: row for row in rows} if rows else {}


def disagreement_count(labels, judged):
    if not labels or not judged:
        return None
    shared = set(labels) & set(judged)
    return sum(
        labels[question]["label"].lower() != judged[question].get("judge_label", "").lower()
        for question in shared
    )


def main():
    parser = argparse.ArgumentParser(description="Print answers needed for the homework form.")
    parser.add_argument(
        "--cost-options",
        nargs="*",
        type=float,
        help="Optional form answer choices for cost; prints the nearest option.",
    )
    args = parser.parse_args()

    results = read_json("results.json")
    labels = read_labels()
    original = judged_map(read_json("results_judged.json"))
    improved = judged_map(read_json("results_judged_improved.json"))
    synthetic = read_json("synthetic_results_judged.json")
    almond_result = next((r for r in results or [] if r["question"] == TARGET_QUESTION), None)
    almond_human = labels.get(TARGET_QUESTION) if labels else None
    almond_judge = original.get(TARGET_QUESTION)

    print("Homework answer summary")
    print("=======================")
    if almond_human:
        if almond_human["label"].lower() == "good":
            hallucination = "No (human label: good)"
        elif almond_human.get("comment", "").strip():
            hallucination = f"Yes (human label: bad; comment: {almond_human['comment']})"
        else:
            hallucination = "Human label is bad, but add a comment confirming hallucination."
        print(f"Q1 almond milk hallucination: {hallucination}")
    else:
        print("Q1 almond milk hallucination: missing labels.csv. Run: uv run python label_results_cli.py")

    if almond_result and almond_result.get("cost") is not None:
        cost = almond_result["cost"]
        cost_answer = f"${cost:.6f}"
        if args.cost_options:
            closest = min(args.cost_options, key=lambda option: abs(option - cost))
            cost_answer += f"; closest supplied option: ${closest:.6f}"
        else:
            cost_answer += "; pass form choices with --cost-options to compute the closest option"
        print(f"Q2 almond milk cost: {cost_answer}")
    else:
        print("Q2 almond milk cost: missing results.json. Run: uv run python run_scenarios.py")

    if labels:
        print(f"Q3 human-labeled bad scenarios: {sum(row['label'].lower() == 'bad' for row in labels.values())}")
    else:
        print("Q3 human-labeled bad scenarios: missing labels.csv. Run: uv run python label_results_cli.py")

    if original:
        print(f"Q4 original judge bad labels: {sum(row.get('judge_label') == 'bad' for row in original.values())}")
    else:
        print("Q4 original judge bad labels: missing results_judged.json. Run: uv run python judge.py")

    if almond_human and almond_judge:
        human = almond_human["label"].lower()
        judge = almond_judge.get("judge_label", "").lower()
        agreement = "agree" if human == judge else "disagree"
        print(f"Q5 almond milk agreement: human={human}, judge={judge} ({agreement})")
        print(f"Q6 judge reasoning: {almond_judge.get('judge_reasoning', '')}")
    else:
        print("Q5 almond milk agreement: requires labels.csv and results_judged.json.")
        print("Q6 judge reasoning: requires results_judged.json. Run: uv run python judge.py")

    before = disagreement_count(labels, original)
    after = disagreement_count(labels, improved)
    if before is not None and after is not None:
        print(f"Q7 disagreements before and after: {before} before, {after} after")
    else:
        print("Q7 disagreements before and after: run labeling, judge.py, and run_improved_judge.py.")

    if synthetic is not None:
        bad = sum(row.get("judge_label") == "bad" for row in synthetic)
        percent = (bad / len(synthetic) * 100) if synthetic else 0
        print(f"Q8 synthetic bad percentage: {percent:.2f}% ({bad}/{len(synthetic)})")
    else:
        print("Q8 synthetic bad percentage: run generate_synthetic_scenarios.py and run_synthetic_pipeline.py.")


if __name__ == "__main__":
    main()
