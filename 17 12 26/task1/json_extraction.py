
import json
import os

from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

print("Groq API connected successfully!")


invoices = [
    "Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45,000 including 18% GST.",

    "Invoice INV-205 from Kumar Electronics dated 15 March 2026 for Rs. 25,000 including 12% GST.",

    "Invoice INV-206 from ABC Solutions dated 18 March 2026 for Rs. 12,500 including 5% GST.",

    "Invoice INV-207 from Raj Stores dated 20 March 2026 for Rs. 78,000 including 28% GST.",

    "Invoice INV-208 from Tech World dated 25 March 2026 for Rs. 9,500 including 0% GST."
]


def create_prompt(invoice_text):

    prompt = f"""
    Extract invoice information from the given text.

    Respond ONLY with valid JSON.
    No explanation.
    No markdown.

    Schema:
    {{
        "invoice_number": "string",
        "vendor": "string",
        "date": "YYYY-MM-DD",
        "amount": number,
        "gst_percent": number
    }}

    Invoice Text:
    {invoice_text}
    """

    return prompt


def extract_invoice(invoice_text):

    prompt = create_prompt(invoice_text)

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={
            "type": "json_object"
        },
        temperature=0
    )

    raw_output = response.choices[0].message.content

    parsed_output = json.loads(raw_output)

    return parsed_output


for index, invoice in enumerate(invoices, start=1):

    print(f"\n========== INVOICE {index} ==========")

    try:
        result = extract_invoice(invoice)

        print(json.dumps(result, indent=4))

    except Exception as error:
        print("Extraction failed:", error)


def test_without_json_mode(invoice_text):

    prompt = create_prompt(invoice_text)

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    raw_output = response.choices[0].message.content

    try:
        json.loads(raw_output)
        needs_cleaning = False

    except json.JSONDecodeError:
        needs_cleaning = True

    return raw_output, needs_cleaning



print("\n========== WITHOUT JSON MODE EXPERIMENT ==========")

cleaning_count = 0
valid_count = 0
api_failure_count = 0

for index, invoice in enumerate(invoices, start=1):

    try:
        raw_output, needs_cleaning = test_without_json_mode(invoice)

        print(f"\nInvoice {index}")
        print("Raw output:", raw_output)

        if needs_cleaning:
            cleaning_count += 1
            print("Status: Cleaning required")
        else:
            valid_count += 1
            print("Status: Valid JSON - No cleaning required")

    except Exception as error:
        api_failure_count += 1
        print(f"API failure: {error}")

        if getattr(error, "status_code", None) == 429:
            print("Rate limit reached. Stopping experiment.")
            break

print("\n========== CLEANING SUMMARY ==========")
print(f"Total invoices: {len(invoices)}")
print(f"Successful responses: {valid_count + cleaning_count}")
print(f"Outputs needing cleaning: {cleaning_count}")
print(f"Valid JSON without cleaning: {valid_count}")
print(f"API failures: {api_failure_count}")

if api_failure_count:
    print("Cleaning experiment incomplete due to API failures.")
