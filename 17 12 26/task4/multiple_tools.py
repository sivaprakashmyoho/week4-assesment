
# ==========================================
# TASK 4 - MULTIPLE TOOLS AND ERROR HANDLING
# ==========================================

import json

import os

from groq import Groq
from dotenv import load_dotenv

# ==========================================
# 1. GROQ API CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found!")

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-20b"

print("Groq API connected successfully!")

# ==========================================
# 1. ORDER DATABASE
# ==========================================

orders = {
    1042: {
        "order_id": 1042,
        "status": "Shipped"
    },

    1043: {
        "order_id": 1043,
        "status": "Processing"
    },

    1044: {
        "order_id": 1044,
        "status": "Delivered"
    }
}


# ==========================================
# 2. GET ORDER STATUS TOOL
# ==========================================

def get_order_status(order_id):

    order = orders.get(order_id)

    if order is None:

        return {
            "success": False,
            "error": f"Order {order_id} not found."
        }

    return {
        "success": True,
        "order": order
    }


# ==========================================
# 3. CALCULATE DISCOUNT TOOL
# ==========================================

def calculate_discount(amount, percent):

    if amount < 0 or percent < 0 or percent > 100:

        return {
            "success": False,
            "error": "Invalid amount or discount percentage."
        }

    discount = amount * percent / 100

    final_amount = amount - discount

    return {
        "success": True,
        "original_amount": amount,
        "discount_percent": percent,
        "discount_amount": round(discount, 2),
        "final_amount": round(final_amount, 2)
    }


# ==========================================
# 4. LOCAL FUNCTION TESTS
# ==========================================

print("========== ORDER STATUS TEST ==========")

print(json.dumps(get_order_status(1042), indent=4))


print("\n========== DISCOUNT CALCULATION TEST ==========")

print(json.dumps(calculate_discount(8000, 15), indent=4))


print("\n========== UNKNOWN ORDER TEST ==========")

print(json.dumps(get_order_status(9999), indent=4))


# ==========================================
# 5. MULTIPLE TOOL DEFINITIONS
# ==========================================

tools = [

    {
        "type": "function",

        "function": {
            "name": "get_order_status",

            "description": "Get the current status of an order using its order ID.",

            "parameters": {
                "type": "object",

                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "The ID of the order."
                    }
                },

                "required": ["order_id"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",

        "function": {
            "name": "calculate_discount",

            "description": "Calculate discount amount and final price.",

            "parameters": {
                "type": "object",

                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Original price amount."
                    },

                    "percent": {
                        "type": "number",
                        "description": "Discount percentage."
                    }
                },

                "required": ["amount", "percent"],
                "additionalProperties": False
            }
        }
    }

]


print("\n========== MULTIPLE TOOL SCHEMAS ==========")

print(json.dumps(tools, indent=4))

# ==========================================
# 6. ASK MODEL TO USE MULTIPLE TOOLS
# ==========================================
user_question = (
    "You MUST call BOTH tools. "
    "First call get_order_status with order_id 1042. "
    "Then call calculate_discount with amount 8000 and percent 15. "
    "Do not answer until both tools have been called."
)

messages = [
    {
        "role": "user",
        "content": user_question
    }
]

print("\n========== USER QUESTION ==========")
print(user_question)

response = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    tools=tools,
    tool_choice="auto",
    parallel_tool_calls=True
)

assistant_message = response.choices[0].message

print("\n========== MODEL TOOL SELECTION ==========")

if assistant_message.tool_calls:

    for tool_call in assistant_message.tool_calls:

        print("Tool name:", tool_call.function.name)
        print("Arguments:", tool_call.function.arguments)

else:
    print("The model did not select any tools.")
    print("Model response:", assistant_message.content)

# ==========================================
# 7. AVAILABLE FUNCTIONS
# ==========================================

available_functions = {
    "get_order_status": get_order_status,
    "calculate_discount": calculate_discount
}

print("\nAvailable functions:")
for function_name in available_functions:
    print("-", function_name)

# ==========================================
# 8. EXECUTE BOTH TOOLS
# ==========================================

print("\n========== EXECUTING MULTIPLE TOOLS ==========")

tool_results = {}

# Execute order status tool
order_result = available_functions["get_order_status"](
    order_id=1042
)

tool_results["get_order_status"] = order_result

# Execute discount calculation tool
discount_result = available_functions["calculate_discount"](
    amount=8000,
    percent=15
)

tool_results["calculate_discount"] = discount_result

print("\n========== STRUCTURED TOOL RESULTS ==========")

print(json.dumps(tool_results, indent=4))

# ==========================================
# 9. SEND TOOL RESULTS TO GROQ
# ==========================================

messages.append({
    "role": "user",
    "content": (
        "Here are the results from both tools:\n"
        + json.dumps(tool_results, indent=4)
        + "\nPlease summarize these results clearly."
    )
})

final_response = client.chat.completions.create(
    model=MODEL,
    messages=messages
)

print("\n========== FINAL AI RESPONSE ==========")

print(final_response.choices[0].message.content)

# ==========================================
# 10. UNKNOWN ORDER ERROR HANDLING
# ==========================================

print("\n========== UNKNOWN ORDER ERROR HANDLING ==========")

unknown_order_result = get_order_status(9999)

print(json.dumps(unknown_order_result, indent=4))

# ==========================================
# 11. UNKNOWN TOOL ERROR HANDLING
# ==========================================

def execute_tool(tool_name, arguments):

    function = available_functions.get(tool_name)

    if function is None:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}"
        }

    return function(**arguments)


print("\n========== UNKNOWN TOOL TEST ==========")

unknown_tool_result = execute_tool(
    "delete_customer",
    {"customer_id": 10}
)

print(json.dumps(unknown_tool_result, indent=4))

# ==========================================
# 12. WRITE ACTION CONFIRMATION
# ==========================================

def confirm_write_action(action_description):

    confirmation = input(
        f"\nConfirm write action: {action_description}? (yes/no): "
    )

    if confirmation.lower().strip() == "yes":
        return {
            "success": True,
            "confirmed": True,
            "message": "User confirmed the action."
        }

    return {
        "success": False,
        "confirmed": False,
        "message": "Action cancelled. User confirmation required."
    }


print("\n========== WRITE ACTION CONFIRMATION TEST ==========")

confirmation_result = confirm_write_action(
    "Update customer information"
)

print(json.dumps(confirmation_result, indent=4))

# ==========================================
# 13. SAVE CONVERSATION LOG
# ==========================================

conversation_log = {
    "user_question": user_question,

    "model_selected_tool": {
        "name": assistant_message.tool_calls[0].function.name,
        "arguments": assistant_message.tool_calls[0].function.arguments
    },

    "executed_tools": tool_results,

    "final_ai_response": final_response.choices[0].message.content,

    "unknown_order_test": unknown_order_result,

    "unknown_tool_test": unknown_tool_result,

    "write_confirmation_test": confirmation_result
}

with open(
    "task4/conversation_log.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        conversation_log,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nConversation log saved successfully!")