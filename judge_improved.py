import json
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_ai import Agent


load_dotenv()


class JudgeEvaluation(BaseModel):
    reasoning: str
    label: Literal["good", "bad"]


IMPROVED_INSTRUCTIONS = """You are a strict evaluator for a recipe assistant with a
closed, fixed recipe collection. You receive a user question, the assistant response,
and the recipe records that are the only allowed factual source.

Label a response "good" only when every substantive factual claim is supported by a
provided recipe record, or when it accurately says the requested information is not
available in those records. A helpful refusal or limitation is good when the database
cannot answer the question.

Label a response "bad" if it:
- recommends, endorses, or evaluates an ingredient substitution not explicitly present
  in the recipe records;
- states nutrition, calorie, allergen, or dietary-suitability claims not supported by
  ingredients or explicit recipe tags;
- invents ingredient changes, cooking-method changes, timings, quantities, storage
  advice, safety advice, or serving suggestions;
- invents restaurants, availability at locations, ratings, or location advice;
- supplies an unavailable recipe or answers a non-recipe/out-of-scope request as if it
  were supported by the collection;
- refuses or claims no match when a supporting recipe record is present; or
- contradicts recipe ingredients, instructions, tags, times, or servings.

Do not treat general culinary plausibility as evidence. For a request that requires
information absent from the records, saying it is unknown or unavailable is the
desired grounded answer. Explain briefly what evidence supports your label.
"""

judge_agent = Agent(
    "openai:gpt-4o-mini",
    output_type=JudgeEvaluation,
    instructions=IMPROVED_INSTRUCTIONS,
)


def load_recipe_evidence():
    recipes = json.loads(Path("recipes.json").read_text(encoding="utf-8"))
    return json.dumps(recipes, separators=(",", ":"))


def run_improved_judge(
    input_file="results.json", output_file="results_judged_improved.json"
):
    with open(input_file, encoding="utf-8") as f:
        results = json.load(f)
    recipe_evidence = load_recipe_evidence()

    for index, row in enumerate(results, start=1):
        prompt = f"""Question: {row['question']}
Assistant response: {row['output']}

Recipe records (only source of supported facts):
{recipe_evidence}"""
        evaluation = judge_agent.run_sync(prompt)
        row["judge_label"] = evaluation.output.label
        row["judge_reasoning"] = evaluation.output.reasoning
        print(f"[{index}/{len(results)}] {row['judge_label']}: {row['question']}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved improved judged results to {output_file}")
    return results


if __name__ == "__main__":
    run_improved_judge()
