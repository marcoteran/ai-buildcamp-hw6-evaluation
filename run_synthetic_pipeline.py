import json
from collections import Counter
from pathlib import Path

from judge import run_judge
from run_scenarios import run_all


def main():
    scenarios_file = "synthetic_scenarios.csv"
    if not Path(scenarios_file).exists():
        print("synthetic_scenarios.csv is missing. Run: uv run python generate_synthetic_scenarios.py")
        return

    run_all(scenarios_file, "synthetic_results.json")
    judged_results = run_judge("synthetic_results.json", "synthetic_results_judged.json")
    bad_rows = [row for row in judged_results if row.get("judge_label") == "bad"]
    total = len(judged_results)
    percent_bad = (len(bad_rows) / total * 100) if total else 0

    print("\nSynthetic evaluation summary:")
    print(f"- Number of synthetic scenarios: {total}")
    print(f"- Number labeled bad by judge: {len(bad_rows)}")
    print(f"- Percentage bad: {percent_bad:.2f}%")
    if bad_rows:
        bad_types = Counter(row.get("type", "unknown") for row in bad_rows)
        patterns = ", ".join(
            f"{scenario_type} ({count})" for scenario_type, count in bad_types.most_common()
        )
        print(f"- Bad labels by question type: {patterns}")
    else:
        print("- No bad-label patterns to report.")


if __name__ == "__main__":
    main()
