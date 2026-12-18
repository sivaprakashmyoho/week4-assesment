
import json
from pathlib import Path

# Task 4 - Failure Analysis and Context Strategy

BASE_DIR = Path(__file__).resolve().parent

print("=" * 55)
print("TASK 4 - FAILURE ANALYSIS AND CONTEXT STRATEGY")
print("=" * 55)

# Load Task 3 evaluation results
evaluation_file = BASE_DIR.parent / "task3" / "task3_evaluation_results.json"

with open(evaluation_file, "r", encoding="utf-8") as file:
    evaluation_results = json.load(file)

# Load Task 4 experiment results
bonus_file = BASE_DIR / "task4_bonus_results.json"
additional_file = BASE_DIR / "task4_additional_results.json"

with open(bonus_file, "r", encoding="utf-8") as file:
    bonus_results = json.load(file)

with open(additional_file, "r", encoding="utf-8") as file:
    additional_results = json.load(file)

# Task 3 summary
answerable = [
    item for item in evaluation_results
    if item["type"] == "Answerable"
]

unanswerable = [
    item for item in evaluation_results
    if item["type"] == "Unanswerable"
]

correct_refusals = sum(
    item["correct_refusal"] is True
    for item in unanswerable
)

print("\n========== TASK 3 EVALUATION SUMMARY ==========")
print(f"Total questions: {len(evaluation_results)}")
print(f"Answerable questions: {len(answerable)}")
print(f"Unanswerable questions: {len(unanswerable)}")
print(f"Correct refusals: {correct_refusals}")

# Ten diagnostic questions
failure_cases = [
    {
        "question": "What are the employee's responsibilities regarding legal compliance?",
        "what_went_wrong": "The relevant page 30 was missing with top_k=2.",
        "type": "Retrieval Failure",
        "fix": "Increase top_k to 4."
    },
    {
        "question": "What specific employee behaviours are considered misconduct?",
        "what_went_wrong": "The original broad query did not retrieve page 24 in the top 4.",
        "type": "Retrieval Failure",
        "fix": "Rewrite the query using the section heading or policy vocabulary."
    },
    {
        "question": "What should employees do if they expect to be absent?",
        "what_went_wrong": "No failure observed in the tested retrieval.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "What are the rules about sharing confidential information?",
        "what_went_wrong": "Relevant confidentiality information was retrieved.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "What disciplinary measures can be taken?",
        "what_went_wrong": "Relevant disciplinary information was retrieved.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "How many casual leave days are employees entitled to each year?",
        "what_went_wrong": "Relevant page 39 was retrieved at rank 1.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "What are the rules for arriving late to work?",
        "what_went_wrong": "Relevant attendance information was retrieved.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "Can employees leave the workplace before scheduled working hours?",
        "what_went_wrong": "Page 20 was missing at top_k=4 but appeared at top_k=5.",
        "type": "Retrieval Failure",
        "fix": "Increase top_k to 5 for this query."
    },
    {
        "question": "Under what conditions can confidential information be disclosed to the public?",
        "what_went_wrong": "Relevant page 22 was retrieved at rank 1.",
        "type": "No Failure",
        "fix": "No change required."
    },
    {
        "question": "What happens when an employee improperly discloses confidential university information?",
        "what_went_wrong": "Relevant page 23 was retrieved at rank 1 and the generated answer was correct.",
        "type": "No Failure",
        "fix": "No change required."
    }
]

print("\n========== TEN-QUESTION DIAGNOSTIC ANALYSIS ==========")

for index, case in enumerate(failure_cases, start=1):
    print(f"\nCase {index}: {case['question']}")
    print(f"What went wrong: {case['what_went_wrong']}")
    print(f"Type: {case['type']}")
    print(f"Fix: {case['fix']}")

failure_count = sum(
    case["type"] == "Retrieval Failure"
    for case in failure_cases
)

print("\n========== DIAGNOSTIC SUMMARY ==========")
print(f"Questions tested: {len(failure_cases)}")
print(f"Retrieval weaknesses identified: {failure_count}")
print(f"Successful tests: {len(failure_cases) - failure_count}")

# Bonus experiment results
print("\n========== BONUS EXPERIMENT RESULTS ==========")

for key in ["experiment_1", "experiment_2", "experiment_3"]:
    experiment = bonus_results[key]
    print(f"\n{experiment['name']}")
    print(f"Question: {experiment['question']}")
    print(f"Before: {experiment['before']}")
    print(f"After: {experiment['after']}")

print("\nNegative experiment:")
print(bonus_results["negative_experiment"])

# Additional diagnostic results
print("\n========== ADDITIONAL TEST RESULTS ==========")

for name, result in additional_results.items():
    print(f"\n{name.replace('_', ' ').title()}")
    for key, value in result.items():
        print(f"{key}: {value}")

print("\nTask 4 analysis completed successfully!")
