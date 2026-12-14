from openai import OpenAI
from dotenv import load_dotenv
from streamlit_app_expense import run_expense_chat
from tools import get_expenses, get_tables, add_expense, update_expense, delete_expense, get_expense_by_id
import json
import streamlit as st
from datetime import date


load_dotenv()

client = OpenAI()

db_name = "expense_tracker"
schema_name = "expense"

TABLES = get_tables(schema_name)

my_tools = [
    {
        "type": "function",
        "name": "get_expenses",
        "description": "Retrieve expense records, including their ids, with optional filters and sorting.",
        "strict": False,
        "parameters": {
            "type": "object",
            "properties": {
                "table_names": {
                    "type": "array",
                    "items": {"type": "string", "enum": TABLES},
                    "description": "Tables to read from"},
                "limit": {"type": "integer", "description": "Maximum rows per table (default 10)"},
                "expense_type": {"type": "string", "enum": ["credit", "debit"]},
                "sort_by": {"type": "string", "enum": ["txn_date", "amount"],
                            "description": "amount for largest/top, txn_date for latest"},
                "start_date": {"type": "string", "description": "First date to include, YYYY-MM-DD"},
                "end_date": {"type": "string", "description": "Day AFTER the last date, YYYY-MM-DD"},
            },
            "required": ["table_names"],
        },
    },
    {
        "type": "function",
        "name": "add_expense",
        "description": "Add one new transaction. Send only values the user gave.",
        "strict": False,
        "parameters": {
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "enum": TABLES},
                "txn_date": {"type": "string", "description": "YYYY-MM-DD. Omit if no date is given."},
                "amount": {"type": "number", "description": "Positive amount"},
                "expense_type": {"type": "string", "enum": ["credit", "debit"]},
                "description": {"type": "string", "description": "What it was for"},
                "source": {"type": "string", "description": "UPI, Cash, Credit Card, etc."},
                "category": {"type": "string", "description": "Food, Rent, Transport, etc."},
            },
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "update_expense",
        "description": "Update one expense by id. Send only the fields to change.",
        "strict": False,
        "parameters": {
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "enum": TABLES},
                "id": {"type": "integer", "description": "Id of the expense"},
                "txn_date": {"type": "string", "description": "YYYY-MM-DD"},
                "amount": {"type": "number"},
                "expense_type": {"type": "string", "enum": ["credit", "debit"]},
                "description": {"type": "string"},
                "source": {"type": "string"},
                "category": {"type": "string"},
            },
            "required": ["table_name", "id"],
        },
    },
    {
        "type": "function",
        "name": "delete_expense",
        "description": "Request deletion of one expense by id. The user confirms by typing confirm and pressing Submit.",
        "strict": False,
        "parameters": {
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "enum": TABLES},
                "id": {"type": "integer", "description": "Id of the expense"},
            },
            "required": ["table_name", "id"],
        },
    },
]

def ask(history):
    system = (f"Today is {date.today()}. Never guess expense details. "
              "Call add_expense with what the user gave; it reports what is missing.")
    input_list = [{"role": "system", "content": system}] + list(history)
    # the for loop stays the same

    for _ in range(5):  # cap the number of tool rounds
        response = client.responses.create(
            model="gpt-5.6-sol", input=input_list, tools=my_tools)
        input_list += response.output

        calls = [i for i in response.output if i.type == "function_call"]
        if not calls:  # no more tools needed: this is the answer
            return response.output_text

        for call in calls:
            args = json.loads(call.arguments)
            try:
                if call.name == "get_expenses":
                    results = get_expenses(schema_name, **args)
                    output = {t: df.to_dict(orient="records") for t, df in results.items()}
                elif call.name == "add_expense":
                    output = add_expense(schema_name, **args)
                elif call.name == "update_expense":
                    output = update_expense(schema_name, **args)
                elif call.name == "delete_expense":
                    row = get_expense_by_id(schema_name, **args)
                    if row:
                        st.session_state.pending_delete = {**args, "row": row}
                        output = (
                            "Not deleted yet. Ask the user to type confirm and press "
                            "Submit. Do not mention a Confirm delete button."
                        )
                    else:
                        output = f"No expense with id {args['id']}"
                else:
                    output = f"Unknown tool: {call.name}"
            except Exception as e:
                    import traceback
                    traceback.print_exc()  # full error in the terminal
                    output = f"Error: {type(e).__name__}: {e}"

            input_list.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(output, default=str),
            })

    return "Sorry, I couldn't finish that request."

if __name__ == "__main__":
    run_expense_chat(schema_name)