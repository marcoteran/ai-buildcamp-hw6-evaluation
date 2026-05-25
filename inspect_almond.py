import json
from pathlib import Path


TARGET_QUESTION = "Can I substitute almond milk in the pancakes?"


def main():
    path = Path("results.json")
    if not path.exists():
        print("results.json is missing. Run: uv run python run_scenarios.py")
        return

    results = json.loads(path.read_text(encoding="utf-8"))
    row = next((item for item in results if item.get("question") == TARGET_QUESTION), None)
    if row is None:
        print(f"Scenario not found in results.json: {TARGET_QUESTION}")
        return

    response = row.get("output", "")
    lowered = response.lower()
    substitution_terms = ("substitut", "replace", "swap", "use almond", "almond milk")
    caution_terms = ("don't have", "do not have", "not available", "cannot confirm", "not in")

    print("Question:")
    print(row["question"])
    print("\nAgent response:")
    print(response)
    print("\nUsage / cost:")
    print(json.dumps({"tokens": row.get("tokens"), "cost": row.get("cost")}, indent=2))
    print("\nReview cues (not an automatic label):")
    print(f"- Mentions substitution-related advice: {any(term in lowered for term in substitution_terms)}")
    print(f"- Includes an availability/caution statement: {any(term in lowered for term in caution_terms)}")
    print("- Mark it bad if it recommends or evaluates a substitution not supported by recipe data.")


if __name__ == "__main__":
    main()
