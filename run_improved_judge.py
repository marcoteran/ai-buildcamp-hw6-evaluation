import json
from pathlib import Path

from compare_alignment import compare_alignment, render_text_report
from judge_improved import run_improved_judge


def main():
    run_improved_judge()
    if Path("labels.csv").exists():
        report = compare_alignment("labels.csv", "results_judged_improved.json")
        Path("alignment_report_improved.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
        Path("alignment_report_improved.txt").write_text(
            render_text_report(report), encoding="utf-8"
        )
        print("\nImproved judge alignment against human labels:")
        print(render_text_report(report), end="")
        print("\nSaved alignment_report_improved.json and alignment_report_improved.txt.")
    else:
        print("\nlabels.csv not found; run labeling to generate improved alignment metrics.")


if __name__ == "__main__":
    main()
