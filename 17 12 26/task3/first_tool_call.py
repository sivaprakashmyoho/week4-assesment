
# ==========================================
# TASK 3 - FIRST TOOL CALL
# ==========================================

# 1. Customer database

customers = {
    1: {
        "id": 1,
        "name": "Arun",
        "plan": "Basic",
        "city": "Chennai"
    },
    2: {
        "id": 2,
        "name": "Priya",
        "plan": "Premium",
        "city": "Coimbatore"
    },
    3: {
        "id": 3,
        "name": "Kumar",
        "plan": "Standard",
        "city": "Madurai"
    }
}


# 2. Customer lookup function

def get_customer(customer_id):

    customer = customers.get(customer_id)

    if customer is None:
        return {
            "error": f"Customer {customer_id} not found."
        }

    return customer


# 3. Test the function locally

print("========== CUSTOMER FUNCTION TEST ==========")

result = get_customer(2)

print(result)


# ==========================================
# 4. TOOL DEFINITION (JSON SCHEMA)
# ==========================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Get customer information using customer ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "The ID of the customer."
                    }
                },
                "required": ["customer_id"],
                "additionalProperties": False
            }
        }
    }
]

print("\n========== TOOL SCHEMA ==========")
print(tools)


# ==========================================
# 5. GROQ API CONNECTION
# ==========================================

import os
import json

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# ==========================================
# 6. SEND USER MESSAGE WITH TOOL SCHEMA
# ==========================================

messages = [
    {
        "role": "user",
        "content": "Tell me the plan of customer 2"
    }
]

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)


# ==========================================
# 7. DETECT MODEL TOOL CALL
# ==========================================

assistant_message = response.choices[0].message

print("\n========== MODEL RESPONSE ==========")

if assistant_message.tool_calls:

    for tool_call in assistant_message.tool_calls:

        print("Tool called:", tool_call.function.name)
        print("Arguments:", tool_call.function.arguments)

else:

    print("No tool call detected.")
    print("Model response:", assistant_message.content)


# ==========================================
# 8. EXECUTE THE TOOL
# ==========================================

for tool_call in assistant_message.tool_calls:

    tool_name = tool_call.function.name

    tool_arguments = json.loads(
        tool_call.function.arguments
    )

    if tool_name == "get_customer":

        tool_result = get_customer(
            customer_id=tool_arguments["customer_id"]
        )

        print("\n========== TOOL EXECUTION ==========")
        print("Tool result:", tool_result)

        # Add the assistant tool-call message
        messages.append(assistant_message)

        # Send the function result back to the model
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result)
            }
        )


# ==========================================
# 9. GET FINAL NATURAL-LANGUAGE ANSWER
# ==========================================

final_response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=messages
)

final_answer = final_response.choices[0].message.content

print("\n========== FINAL ANSWER ==========")
print("Final:", final_answer)
