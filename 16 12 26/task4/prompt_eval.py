import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

# Project paths
BASE_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = BASE_DIR / "prompts"
DATASET_PATH = BASE_DIR / "data" / "golden.jsonl"

# Load the existing API key from Task 1
ENV_PATH = BASE_DIR.parent / "task1" / ".env"
load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found. Check task1/.env")

client = Groq(api_key=API_KEY)

MODEL = "openai/gpt-oss-20b"
VALID_CATEGORIES = {"Billing", "Technical", "Account"}

# Rate-limit protection
REQUEST_COUNT = 0


def load_prompt(name, version, **variables):
    """Load a prompt version and fill its template variables."""
    prompt_path = PROMPTS_DIR / f"{name}_{version}.txt"

    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt not found: {prompt_path}")

    prompt_text = prompt_path.read_text(encoding="utf-8-sig")

    for key, value in variables.items():
        prompt_text = prompt_text.replace(
            "{" + key + "}",
            str(value)
        )

    return prompt_text


def load_dataset():
    """Read all golden dataset records."""
    records = []

    with DATASET_PATH.open("r", encoding="utf-8-sig") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records



def extract_category(response_text):
    if not response_text:
        return None

    text = response_text.strip()

    # Handle numeric category responses from V1
    numeric_categories = {
        "1": "Billing",
        "2": "Technical",
        "3": "Account"
    }

    if text in numeric_categories:
        return numeric_categories[text]

    # Handle JSON responses from V2
    try:
        data = json.loads(text)

        if "category" in data:
            return data["category"]

        if "results" in data and data["results"]:
            return data["results"][0].get("category")

    except (json.JSONDecodeError, TypeError):
        pass

    # Handle plain-text category responses
    match = re.search(
        r"\b(Billing|Technical|Account)\b",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group(1).capitalize()

    return None



def classify_ticket(prompt):
    """Send one ticket to the Groq model."""
    global REQUEST_COUNT

    if REQUEST_COUNT > 0:
        time.sleep(7)

    REQUEST_COUNT += 1

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": "Classify the support ticket using the instructions."
            }
        ],
        temperature=0,
        max_completion_tokens=100
    )

    return response.choices[0].message.content


def run_eval(prompt_version):
    """Evaluate one prompt version against the golden dataset."""
    dataset = load_dataset()

    correct = 0
    failures = []

    print(f"\n========== EVALUATING {prompt_version.upper()} ==========")

    for index, record in enumerate(dataset, start=1):
        ticket = record["ticket"]
        expected = record["expected"]

        prompt = load_prompt(
            "classifier",
            prompt_version,
            ticket=ticket
        )

        raw_response = classify_ticket(prompt)
        predicted = extract_category(raw_response)

        if predicted == expected:
            correct += 1
            status = "PASS"
        else:
            status = "FAIL"
            failures.append({
                "case": index,
                "ticket": ticket,
                "expected": expected,
                "predicted": predicted
            })

        print(
            f"{index:02d}. {status} | "
            f"Expected: {expected} | Predicted: {predicted}"
        )

    accuracy = (correct / len(dataset)) * 100

    print(f"\n{prompt_version.upper()} RESULTS")
    print(f"Correct: {correct}/{len(dataset)}")
    print(f"Accuracy: {accuracy:.2f}%")

    if failures:
        print("\nFailing cases:")
        for failure in failures:
            print(
                f"Case #{failure['case']}: "
                f"Expected={failure['expected']}, "
                f"Predicted={failure['predicted']}"
            )
    else:
        print("\nNo failing cases.")

    return {
        "version": prompt_version,
        "correct": correct,
        "total": len(dataset),
        "accuracy": accuracy,
        "failures": failures
    }


def main():
    print("GROQ PROMPT EVALUATION")
    print(f"Model: {MODEL}")
    print(f"Dataset: {DATASET_PATH}")

    v1_results = run_eval("v1")
    v2_results = run_eval("v2")

    print("\n========== FINAL COMPARISON ==========")
    print(f"V1 Accuracy: {v1_results['accuracy']:.2f}%")
    print(f"V2 Accuracy: {v2_results['accuracy']:.2f}%")

    difference = v2_results["accuracy"] - v1_results["accuracy"]

    print(f"Accuracy difference: {difference:+.2f} percentage points")


if __name__ == "__main__":
    main()
