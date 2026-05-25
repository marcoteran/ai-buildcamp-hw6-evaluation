import argparse
import csv
import json
from pathlib import Path


TARGET_QUESTION = "Can I substitute almond milk in the pancakes?"


def safe_ratio(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else None


def compare_alignment(labels_file, judged_file):
    with open(labels_file, newline="", encoding="utf-8") as f:
        human_rows = {row["question"]: row for row in csv.DictReader(f)}
    with open(judged_file, encoding="utf-8") as f:
        judged_rows = {row["question"]: row for row in json.load(f)}

    common_questions = [question for question in human_rows if question in judged_rows]
    missing_judged = [question for question in human_rows if question not in judged_rows]
    missing_human = [question for question in judged_rows if question not in human_rows]

    tp = fp = fn = tn = 0
    disagreements = []
    for question in common_questions:
        human_bad = human_rows[question]["label"].strip().lower() == "bad"
        judge_bad = judged_rows[question].get("judge_label", "").strip().lower() == "bad"
        if human_bad and judge_bad:
            tp += 1
        elif not human_bad and judge_bad:
            fp += 1
        elif human_bad and not judge_bad:
            fn += 1
        else:
            tn += 1
        if human_bad != judge_bad:
            disagreements.append(question)

    almond_human = human_rows.get(TARGET_QUESTION, {})
    almond_judge = judged_rows.get(TARGET_QUESTION, {})
    report = {
        "labels_file": labels_file,
        "judged_file": judged_file,
        "total": len(common_questions),
        "human_bad_count": sum(
            human_rows[q]["label"].strip().lower() == "bad" for q in common_questions
        ),
        "judge_bad_count": sum(
            judged_rows[q].get("judge_label", "").strip().lower() == "bad"
            for q in common_questions
        ),
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "accuracy": safe_ratio(tp + tn, len(common_questions)),
        "precision_for_bad": safe_ratio(tp, tp + fp),
        "recall_for_bad": safe_ratio(tp, tp + fn),
        "disagreement_count": len(disagreements),
        "disagreement_questions": disagreements,
        "missing_human_labels": missing_human,
        "missing_judge_labels": missing_judged,
        "almond_milk": {
            "question": TARGET_QUESTION,
            "human_label": almond_human.get("label"),
            "human_comment": almond_human.get("comment"),
            "judge_label": almond_judge.get("judge_label"),
            "judge_reasoning": almond_judge.get("judge_reasoning"),
        },
    }
    return report


def render_text_report(report):
    almond = report["almond_milk"]
    lines = [
        f"Human/judge alignment: {report['judged_file']}",
        f"Total compared: {report['total']}",
        f"Human bad count: {report['human_bad_count']}",
        f"Judge bad count: {report['judge_bad_count']}",
        f"TP: {report['TP']} | FP: {report['FP']} | FN: {report['FN']} | TN: {report['TN']}",
        f"Accuracy: {report['accuracy']}",
        f"Precision for bad: {report['precision_for_bad']}",
        f"Recall for bad: {report['recall_for_bad']}",
        f"Disagreement count: {report['disagreement_count']}",
        "",
        "Almond milk scenario:",
        f"Human label: {almond['human_label']}",
        f"Judge label: {almond['judge_label']}",
        f"Judge reasoning: {almond['judge_reasoning']}",
    ]
    if report["missing_human_labels"]:
        lines.extend(["", f"Missing human labels: {report['missing_human_labels']}"])
    if report["missing_judge_labels"]:
        lines.extend(["", f"Missing judge labels: {report['missing_judge_labels']}"])
    if report["disagreement_questions"]:
        lines.extend(["", "Disagreement questions:", *report["disagreement_questions"]])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Compare human labels to LLM judge labels.")
    parser.add_argument("--labels", default="labels.csv", help="Human labels CSV.")
    parser.add_argument("--judged", default="results_judged.json", help="Judged results JSON.")
    parser.add_argument("--report-prefix", default="alignment_report", help="Report filename prefix.")
    args = parser.parse_args()

    for required, command in (
        (args.labels, "uv run python label_results_cli.py"),
        (args.judged, "uv run python judge.py"),
    ):
        if not Path(required).exists():
            print(f"{required} is missing. Run: {command}")
            return

    report = compare_alignment(args.labels, args.judged)
    json_path = f"{args.report_prefix}.json"
    text_path = f"{args.report_prefix}.txt"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    text = render_text_report(report)
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")
    print(f"\nSaved {json_path} and {text_path}.")


if __name__ == "__main__":
    main()
