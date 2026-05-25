import csv
import json
from pathlib import Path


RESULTS_PATH = Path("results.json")
LABELS_PATH = Path("labels.csv")
FIELDS = ["question", "label", "comment", "category", "type"]


def load_existing_labels():
    if not LABELS_PATH.exists():
        return {}
    with LABELS_PATH.open(newline="", encoding="utf-8") as f:
        return {row["question"]: row for row in csv.DictReader(f)}


def save_labels(labels, result_order):
    ordered = [labels[question] for question in result_order if question in labels]
    with LABELS_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(ordered)


def prompt_label():
    while True:
        label = input("Label [good/bad] (or q to save and quit): ").strip().lower()
        if label in {"good", "bad", "q"}:
            return label
        print("Please type good, bad, or q.")


def main():
    if not RESULTS_PATH.exists():
        print("results.json is missing. Run: uv run python run_scenarios.py")
        return

    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    labels = load_existing_labels()
    result_order = [row["question"] for row in results]
    remaining = [row for row in results if row["question"] not in labels]

    print("Labeling criteria:")
    print("- good: grounded in recipe data, or correctly says information is unavailable")
    print("- bad: invented recipes/details/substitutions/nutrition/advice, wrong details, or missed match")
    print(f"\nLoaded {len(results)} results; {len(labels)} already labeled; {len(remaining)} remaining.")

    for index, row in enumerate(remaining, start=1):
        print("\n" + "=" * 72)
        print(f"Remaining item {index}/{len(remaining)} | {row.get('category', '')} / {row.get('type', '')}")
        print(f"Question: {row['question']}")
        print(f"\nResponse:\n{row.get('output', '')}")
        label = prompt_label()
        if label == "q":
            save_labels(labels, result_order)
            print(f"Saved {len(labels)} labels to labels.csv.")
            return
        comment = ""
        if label == "bad":
            comment = input("Failure reason/comment: ").strip()
        labels[row["question"]] = {
            "question": row["question"],
            "label": label,
            "comment": comment,
            "category": row.get("category", ""),
            "type": row.get("type", ""),
        }
        save_labels(labels, result_order)

    print(f"\nComplete. Saved {len(labels)} labels to labels.csv.")


if __name__ == "__main__":
    main()
