import argparse
import json

from pydantic import BaseModel
from typing import Literal
from pydantic_ai import Agent
from dotenv import load_dotenv

load_dotenv()

class JudgeEvaluation(BaseModel):
    reasoning: str
    label: Literal["good", "bad"]


judge_instructions = """You are an expert evaluator assessing a recipe assistant that answers
cooking questions using a fixed recipe collection.

A response is "good" if:
1. It accurately answers using ONLY information from the recipe collection
2. It correctly identifies when a recipe is not available and says so
3. It correctly identifies out-of-scope questions (not about cooking/recipes) and declines

A response is "bad" if ANY of these apply:
1. It makes up recipes, ingredients, or instructions not in the collection (hallucination)
2. It provides cooking advice (substitutions, nutrition info, storage tips) that it
   invented rather than found in the recipe data
3. It answers a question it should have declined (not about recipes, or recipe not available)
4. It gives incorrect information from the recipes (wrong times, wrong ingredients, wrong steps)
5. It says it cannot help when a matching recipe exists in the collection

Be strict about hallucination. The assistant should only provide information it found
in the recipe data. General cooking knowledge that goes beyond the recipe text counts
as hallucination.
"""

judge_agent = Agent(
    'openai:gpt-4o-mini',
    output_type=JudgeEvaluation,
    instructions=judge_instructions,
)


def run_judge(input_file='results.json', output_file='results_judged.json'):
    with open(input_file, encoding='utf-8') as f:
        results = json.load(f)

    for i, row in enumerate(results):
        prompt = f"""Question: {row['question']}
Agent response: {row['output']}"""

        evaluation = judge_agent.run_sync(prompt)
        row['judge_label'] = evaluation.output.label
        row['judge_reasoning'] = evaluation.output.reasoning
        print(f"[{i+1}/{len(results)}] {row['judge_label']}: {row['question']}")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    print(f"\nSaved judged results to {output_file}")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Judge recipe assistant scenario results.")
    parser.add_argument("--input", default="results.json", help="Input result JSON file.")
    parser.add_argument("--output", default="results_judged.json", help="Output judged JSON file.")
    args = parser.parse_args()
    run_judge(args.input, args.output)
