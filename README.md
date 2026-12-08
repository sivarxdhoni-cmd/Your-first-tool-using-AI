
# Your First Tool-Using AI

## Project Overview
This project demonstrates an AI assistant that uses
function calling to retrieve product prices from a
local JSON file.

## Technologies Used
- Python
- OpenAI API
- JSON
- Function Calling

## How It Works

1. User asks a product price question.
2. The AI receives the question.
3. The AI decides to call lookup_product_price.
4. Python executes the requested function.
5. The function searches products.json.
6. The result is returned to the AI.
7. The AI generates a final response.

## Tool-Use Loop

User Question
     |
     v
AI Model
     |
     v
Function Call Request
     |
     v
Python Executes Function
     |
     v
Local JSON Database
     |
     v
Tool Result Sent to AI
     |
     v
AI Final Answer

## Installation

pip install -r requirements.txt

## Configuration

Create a .env file and add your OpenAI API key.

## Run

python main.py

## Example

Input:
What is the price of Laptop?

Output:
The Laptop costs INR 55000.

## Learning Outcome

Learned how AI models use function calling
to interact with external data and how
tool-use loops work.
