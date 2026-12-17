
from datetime import date

from pydantic import BaseModel, Field, ValidationError


class Invoice(BaseModel):

    invoice_number: str

    vendor: str

    date: date

    amount: float = Field(gt=0)

    gst_percent: float = Field(ge=0, le=28)


print("Invoice Pydantic model created successfully!")


sample_json = """
{
    "invoice_number": "INV-204",
    "vendor": "Sri Traders",
    "date": "2026-03-12",
    "amount": 45000,
    "gst_percent": 18
}
"""

try:

    invoice = Invoice.model_validate_json(sample_json)

    print("\nValidation successful!")
    print(invoice)

except ValidationError as error:

    print("\nValidation failed!")
    print(error)


print("\n========== INVALID INVOICE TEST ==========")

invalid_json = """
{
    "invoice_number": "INV-209",
    "vendor": "Test Traders",
    "date": "2026-03-17",
    "amount": 0,
    "gst_percent": 18
}
"""

try:

    invoice = Invoice.model_validate_json(invalid_json)

    print(invoice)

except ValidationError as error:

    print("Validation failed!")
    print(error)


import os

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def extract_invoice(text):

    error_feedback = ""

    for attempt in range(1, 4):

        print(f"\n========== ATTEMPT {attempt} ==========")

        prompt = f"""
        Extract invoice information from this text.

        Return ONLY valid JSON.

        Required fields:
        - invoice_number
        - vendor
        - date (YYYY-MM-DD)
        - amount (number greater than 0)
        - gst_percent (number between 0 and 28)

        Invoice text:
        {text}

        Previous validation error:
        {error_feedback}

        Correct all previous validation errors.
        Return the complete corrected JSON.
        """

        try:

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

            invoice = Invoice.model_validate_json(raw_output)

            print("Validation successful!")
            print(invoice)

            return invoice, attempt

        except ValidationError as error:

            print("Validation error!")
            print(error)

            error_feedback = str(error)

            if attempt == 3:
                print("\nMaximum attempts reached.")
                return None, 3

        except Exception as error:

            print("API or parsing error:", error)
            return None, 0

    return None, 3



test_invoices = [
    "Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45000 including 18% GST.",

    "Invoice INV-205 from Kumar Electronics dated 15 March 2026 for Rs. 25000 including 12% GST.",

    "Invoice INV-206 from ABC Solutions dated 18 March 2026 for Rs. 12500 including 5% GST.",

    "Invoice INV-207 from Raj Stores dated 20 March 2026 for Rs. 78000 including 28% GST.",

    """
    Invoice INV-208 from Tech World dated 25 March 2026.
    Original amount Rs. 9500.
    Temporary correction amount Rs. 0.
    Final payable amount Rs. 9500 including 0% GST.
    """
]

attempt_stats = {
    1: 0,
    2: 0,
    3: 0
}

failed_count = 0

# for index, invoice_text in enumerate(test_invoices, start=1):
# 
    # print(f"\n========== INVOICE {index} ==========")
# 
    # invoice, attempts_used = extract_invoice(invoice_text)
# 
    # if invoice is not None:

        # attempt_stats[attempts_used] += 1
# 
        # print(f"Passed on attempt {attempts_used}")
        # print(invoice)
# 
    # else:
# 
        # failed_count += 1
        # print("Invoice validation failed.")

# print("\n========== BONUS STATISTICS ==========")

# print("Passed on attempt 1:", attempt_stats[1])
# print("Passed on attempt 2:", attempt_stats[2])
# print("Passed on attempt 3:", attempt_stats[3])
# print("Total failed:", failed_count)


from unittest.mock import patch
from types import SimpleNamespace

invalid_response = SimpleNamespace(
    choices=[
        SimpleNamespace(
            message=SimpleNamespace(
                content='{"invoice_number":"INV-204","vendor":"Sri Traders","date":"2026-03-12","amount":0,"gst_percent":18}'
            )
        )
    ]
)

valid_response = SimpleNamespace(
    choices=[
        SimpleNamespace(
            message=SimpleNamespace(
                content='{"invoice_number":"INV-204","vendor":"Sri Traders","date":"2026-03-12","amount":45000,"gst_percent":18}'
            )
        )
    ]
)

print("\n========== LOCAL RETRY TEST ==========")

with patch.object(
    client.chat.completions,
    "create",
    side_effect=[invalid_response, valid_response]
):
    test_result = extract_invoice(
        "Invoice INV-204 from Sri Traders dated 12 March 2026, amount Rs. 45000, GST 18%."
    )

print("\n========== LOCAL TEST RESULT ==========")
print(test_result)

