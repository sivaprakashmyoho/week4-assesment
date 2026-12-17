import time

from prompt_eval import (
    load_dataset,
    load_prompt,
    client,
    MODEL,
    extract_category
)

dataset = load_dataset()
failed_cases = [1, 3, 5, 6, 16, 19]

for case_number in failed_cases:
    record = dataset[case_number - 1]

    prompt = load_prompt(
        "classifier",
        "v1",
        ticket=record["ticket"]
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": "Classify the support ticket using the instructions."
            }
        ],
        temperature=0,
        max_completion_tokens=100
    )

    raw = response.choices[0].message.content

    print(f"\n========== CASE #{case_number} ==========")
    print("Ticket:", record["ticket"])
    print("Expected:", record["expected"])
    print("Raw response:", repr(raw))
    print("Extracted category:", extract_category(raw))

    time.sleep(7)
