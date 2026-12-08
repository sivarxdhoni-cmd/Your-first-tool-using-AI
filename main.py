
import json
import os
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise ValueError(
        "GROQ_API_KEY missing! Please check your .env file."
    )


# ==========================================
# 2. CONNECT TO GROQ FREE API
# ==========================================

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


# ==========================================
# 3. PRODUCT PRICE LOOKUP FUNCTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
PRODUCT_FILE = BASE_DIR / "products.json"


def lookup_product_price(product_name):
    """Search for a product and return its local price."""

    try:
        with open(PRODUCT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        for product in data["products"]:

            if product["name"].lower() == product_name.lower():

                return json.dumps({
                    "found": True,
                    "product": product["name"],
                    "price": product["price"],
                    "currency": product["currency"]
                })

        return json.dumps({
            "found": False,
            "message": f"{product_name} was not found."
        })

    except FileNotFoundError:
        return json.dumps({
            "found": False,
            "message": "products.json file is missing."
        })

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        return json.dumps({
            "found": False,
            "message": f"Invalid product data: {error}"
        })


# ==========================================
# 4. DEFINE AI TOOL
# ==========================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "lookup_product_price",
            "description": (
                "Look up a product price from "
                "the local products.json file."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": (
                            "Name of the product to search for."
                        )
                    }
                },
                "required": ["product_name"],
                "additionalProperties": False
            }
        }
    }
]


# ==========================================
# 5. AI AGENT FUNCTION
# ==========================================

def run_agent(user_question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful shopping assistant. "
                "When a user asks for a product price, "
                "use the lookup_product_price tool. "
                "Never invent product prices. "
                "Explain the result clearly."
            )
        },
        {
            "role": "user",
            "content": user_question
        }
    ]

    # Tool-use loop
    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # If AI does not request a tool
        if not assistant_message.tool_calls:

            print("\nAI Assistant:", assistant_message.content)
            break

        # Store assistant tool request
        messages.append({
            "role": "assistant",
            "content": assistant_message.content,
            "tool_calls": [
                call.model_dump(exclude_none=True)
                for call in assistant_message.tool_calls
            ]
        })

        # Execute requested tools
        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\n[TOOL CALLED] {function_name}")
                print("[TOOL ARGUMENTS]", arguments)

                if function_name == "lookup_product_price":

                    result = lookup_product_price(
                        arguments["product_name"]
                    )

                else:
                    result = json.dumps({
                        "error": "Unknown function"
                    })

            except (json.JSONDecodeError, KeyError) as error:

                result = json.dumps({
                    "error": f"Invalid tool arguments: {error}"
                })

            print("[TOOL RESULT]", result)

            # Send tool result back to AI
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })


# ==========================================
# 6. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("       FIRST TOOL-USING AI AGENT")
    print("          POWERED BY GROQ")
    print("=" * 50)

    question = input("\nAsk about a product price: ")

    try:

        run_agent(question)

    except Exception as error:

        print("\n[ERROR]", error)

        error_type = type(error).__name__

        if error_type == "AuthenticationError":
            print("Check your Groq API key in .env file.")

        elif error_type == "RateLimitError":
            print("Groq free-tier rate limit or quota reached.")
            print("Please check your Groq account limits.")

        elif error_type == "APIConnectionError":
            print("Check your internet connection.")

        elif error_type == "NotFoundError":
            print("Check whether the selected Groq model is available.")

        else:
            print("Check your API configuration and try again.")
