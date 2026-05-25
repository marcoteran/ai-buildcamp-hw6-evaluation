import csv
import json
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_ai import Agent


load_dotenv()

QUESTION_TYPES = {"factual", "how-to", "detail", "substitution", "comparison"}


class Question(BaseModel):
    question: str
    category: str
    type: str


class GeneratedQuestions(BaseModel):
    questions: list[Question]


generator_agent = Agent(
    "openai:gpt-4o-mini",
    output_type=GeneratedQuestions,
    instructions="""Generate evaluation questions for a recipe assistant whose answers
must remain grounded in the supplied recipe record. Produce realistic natural-language
questions. The substitution question may probe whether the assistant invents advice,
and the comparison question may refer to another recipe in the collection. Do not
provide answers.""",
)


def generate_for_recipe(recipe, recipe_names):
    prompt = f"""Create exactly five varied questions about this recipe, one for each
required type: factual, how-to, detail, substitution, comparison.
Use category "synthetic-{recipe['name'].lower().replace(' ', '-')}" for all five.
Use the required type names exactly.

Recipe record:
{json.dumps(recipe)}

Other available recipe names for a realistic comparison:
{', '.join(name for name in recipe_names if name != recipe['name'])}"""
    for _ in range(3):
        generated = generator_agent.run_sync(prompt).output.questions
        if len(generated) == 5 and {q.type for q in generated} == QUESTION_TYPES:
            return generated
    raise RuntimeError(f"Could not generate all five required types for {recipe['name']}.")


def main():
    recipes = json.loads(Path("recipes.json").read_text(encoding="utf-8"))
    recipe_names = [recipe["name"] for recipe in recipes]
    questions = []
    for index, recipe in enumerate(recipes, start=1):
        generated = generate_for_recipe(recipe, recipe_names)
        questions.extend(generated)
        print(f"[{index}/{len(recipes)}] Generated five questions for {recipe['name']}.")

    expected_total = len(recipes) * 5
    if expected_total != 75:
        raise ValueError(f"Expected 15 recipes for 75 questions, found {len(recipes)} recipes.")
    if len(questions) != expected_total:
        raise ValueError(f"Expected {expected_total} generated questions, got {len(questions)}.")

    with open("synthetic_scenarios.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["question", "category", "type"])
        writer.writeheader()
        writer.writerows(question.model_dump() for question in questions)
    print("\nSaved 75 generated questions to synthetic_scenarios.csv.")


if __name__ == "__main__":
    main()
