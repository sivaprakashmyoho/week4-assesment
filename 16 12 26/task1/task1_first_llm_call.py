
import os
import time
from groq import Groq, RateLimitError, APITimeoutError
from groq import APIConnectionError, APIStatusError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

# Initialize Groq client
client = Groq(
    api_key=API_KEY,
    timeout=30.0,
    max_retries=0
)

MODEL = "openai/gpt-oss-20b"

# Store token usage
usage_summary = []


def ask_llm(prompt, temperature=0):
    """Send a prompt to Groq and return response text."""

    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "Answer clearly and concisely in 3 to 5 sentences."
                        },
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_completion_tokens=1000,
                    reasoning_effort="low"
                )

            answer = response.choices[0].message.content

            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens

            print(f"A: {answer}")
            print(
                f"Tokens -> input: {input_tokens}, "
                f"output: {output_tokens}"
            )

            usage_summary.append({
                "input": input_tokens,
                "output": output_tokens
            })

            return answer

        except (
            RateLimitError,
            APITimeoutError,
            APIConnectionError
        ) as error:

            if attempt == 0:
                print(f"Temporary API error: {error}")
                print("Retrying once...")
                time.sleep(2)
            else:
                print(f"Request failed after one retry: {error}")
                raise

        except APIStatusError as error:
            print(f"API error: {error}")
            raise


# Three different questions
questions = [
    "What is RAG in one line?",
    "Explain Python decorators in simple words.",
    "What is the difference between SQL and NoSQL?"
]

for number, question in enumerate(questions, start=1):
    print(f"\nQuestion {number}")
    print(f"Q: {question}")

    ask_llm(question, temperature=0)


# Calculate usage summary
total_input = sum(item["input"] for item in usage_summary)
total_output = sum(item["output"] for item in usage_summary)

print("\n========== USAGE SUMMARY ==========")
print(f"Successful API calls: {len(usage_summary)}")
print(f"Total input tokens: {total_input}")
print(f"Total output tokens: {total_output}")
print(f"Total tokens used: {total_input + total_output}")
print("===================================")
