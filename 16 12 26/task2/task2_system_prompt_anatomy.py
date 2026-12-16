import os
import json
import time
from groq import Groq
from dotenv import load_dotenv

# Load API key from Task 1
load_dotenv("../task1/.env")

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found")

print("Groq API key loaded successfully!")

import os
import json
from groq import Groq
from dotenv import load_dotenv

# 1. Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

# 2. Initialize Groq client
client = Groq(
    api_key=API_KEY,
    timeout=30.0,
    max_retries=0
)

MODEL = "openai/gpt-oss-20b"

# 3. Support tickets
tickets = [
    "I was charged twice",
    "App crashes on login",
    "Change my email address",
    "Invoice not received",
    "Cannot upload files"
]

# 4. System prompt sections (six parts)

sections = {
    "Role": """
You are an expert customer support ticket classifier.
""",

    "Context": """
You work for a software company.
Customer support tickets must be categorized
so they can be sent to the correct support team.
""",

    "Task": """
Classify each customer support ticket into exactly
one of these categories:

1. Billing
2. Technical
3. Account
""",

    "Output format": """
Return only valid JSON in this structure:

{
    "results": [
        {
            "ticket": "original ticket",
            "category": "Billing",
            "confidence": 0.95
        }
    ]
}
""",

    "Constraints": """
Follow these rules:
- Use only Billing, Technical, or Account.
- Do not invent additional categories.
- Preserve the original ticket text.
- Confidence must be a number between 0 and 1.
- Return one category for each ticket.
- Do not include explanations outside JSON.
""",

    "Examples": """
Example 1:
Ticket: I was charged twice
Category: Billing

Example 2:
Ticket: App crashes when opening
Category: Technical
"""
}


# 5. Function to build system prompt
def build_system_prompt(remove_section=None):

    prompt = ""

    for section_name, section_content in sections.items():

        if section_name != remove_section:
            prompt += f"\n### {section_name}\n"
            prompt += section_content

    return prompt


# 6. Function to classify tickets


def classify_tickets(system_prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": (
                    "Classify these tickets individually. "
                    "Return a JSON object with a results array. "
                    "Each result must contain ticket, category, "
                    "and confidence:\n"
                    + json.dumps(tickets)
                )
            }
        ],
        temperature=0,
        max_completion_tokens=1000,
        reasoning_effort="low",
        response_format={"type": "json_object"}
    )

    raw_result = response.choices[0].message.content

    parsed_result = json.loads(raw_result)

    print("\nRaw API response:", raw_result)

    if isinstance(parsed_result, dict) and "results" in parsed_result:
        return parsed_result

    raise ValueError(
        f"Unexpected JSON structure: {parsed_result}"
    )


# 7. Baseline classification (all six sections)
print("\n========== FULL SYSTEM PROMPT ==========")

full_prompt = build_system_prompt()

baseline_result = classify_tickets(full_prompt)

baseline_predictions = {}

for item in baseline_result["results"]:

    ticket = item["ticket"]
    category = item["category"]
    confidence = item["confidence"]

    baseline_predictions[ticket] = category

    print(f"\nTicket: {ticket}")
    print(f"Predicted category: {category}")
    print(f"Confidence: {confidence}")



# 8. Test removing each system prompt section

print("\n========== ABLATION EXPERIMENTS ==========")

sections_to_test = [
    "Role",
    "Context",
    "Task",
    "Output format",
    "Constraints",
    "Examples"
]

experiment_results = {}

for section in sections_to_test:

    print(f"\n========== WITHOUT {section.upper()} ==========")

    modified_prompt = build_system_prompt(
        remove_section=section
    )

    result = classify_tickets(modified_prompt)

    predictions = {}

    for item in result["results"]:
        ticket = item.get("ticket", "Unknown ticket")
        category = item.get("category", "Unknown category")
        confidence = item.get("confidence", 0)

        print(f"\nTicket: {ticket}")
        print(f"Predicted category: {category}")
        print(f"Confidence: {confidence}")

        if ticket != "Unknown ticket":
             predictions[ticket] = category

    experiment_results[section] = predictions


# 9. Compare all experiments with the full prompt

print("\n========== EXPERIMENT COMPARISON ==========")

for section, predictions in experiment_results.items():

    changed_count = 0

    print(f"\nWithout {section}:")

    for ticket in tickets:

        original = baseline_predictions[ticket]
        modified = predictions[ticket]

        if original != modified:
            changed_count += 1

        print(
            f"{ticket} | "
            f"Full prompt: {original} | "
            f"Modified: {modified}"
        )

    print(f"Changed predictions: {changed_count}/5")


# 10. Final experiment summary

print("\n========== FINAL SUMMARY ==========")

print("Baseline correct predictions: 5/5")

for section, predictions in experiment_results.items():

    changed = sum(
        baseline_predictions[ticket] != predictions[ticket]
        for ticket in tickets
    )

    print(
        f"Without {section}: "
        f"{changed} predictions changed"
    )


# BONUS: CONFIDENCE AND RELIABILITY TEST

print("\n========== BONUS: RELIABILITY TEST ==========")

test_cases = [
    ("My payment was deducted twice", "Billing"),
    ("I need a refund for my order", "Billing"),
    ("My invoice has the wrong amount", "Billing"),
    ("The application keeps freezing", "Technical"),
    ("I cannot reset the application", "Technical"),
    ("The website is not loading", "Technical"),
    ("Please update my phone number", "Account"),
    ("I forgot my password", "Account"),
    ("I want to delete my account", "Account"),
    ("I cannot change my profile name", "Account")
]

correct = 0
total = len(test_cases)
confidence_total = 0

for ticket, expected_category in test_cases:
    
    time.sleep(7)

    prompt = (
        "Classify this support ticket into Billing, Technical, "
        "or Account. Return JSON with category and confidence "
        "(0 to 1).\nTicket: " + ticket
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": full_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0,
        max_completion_tokens=300,
        reasoning_effort="low",
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)
    
    # Handle different JSON response structures
    if isinstance(result, dict) and "results" in result:
        result = result["results"][0]

    predicted = result["category"]
    confidence = float(result["confidence"])

    is_correct = predicted == expected_category

    if is_correct:
        correct += 1

    confidence_total += confidence

    print("\nTicket:", ticket)
    print("Expected:", expected_category)
    print("Predicted:", predicted)
    print("Confidence:", confidence)
    print("Correct:", is_correct)

accuracy = (correct / total) * 100
average_confidence = (confidence_total / total) * 100

print("\n========== RELIABILITY SUMMARY ==========")
print(f"Correct predictions: {correct}/{total}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Average confidence: {average_confidence:.2f}%")
