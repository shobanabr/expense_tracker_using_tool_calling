# AI-Powered Expense Tracker – LLM Tool Calling

An AI-powered Expense Tracker that enables users to manage expense data using natural language. Built to explore **LLM Tool Calling (Function Calling)** and its integration with Python functions and PostgreSQL database operations.

Instead of manually writing SQL queries or navigating forms, users can interact with the application using simple natural language instructions.

## Overview

The application uses an LLM to understand user intent, identify the appropriate tool/function, and invoke Python functions to perform the requested database operations.

## Architecture & Data Flow

```text
       CSV File
           |
           v
   PostgreSQL Database
           |
           v
    User Natural Language
           |
           v
      OpenAI LLM
           |
           v
   Tool / Function Selection
           |
           v
      Python Functions
           |
           v
   PostgreSQL Operations
           |
           v
    Updated CSV Export
```

## Key Features

- **Natural Language Interaction:** Manage expenses using conversational instructions.
- **LLM Tool Calling:** Dynamically selects the appropriate Python function based on user intent.
- **Add Expenses:** Insert new expense records.
- **Retrieve Expenses:** Query and filter expense data.
- **Update Expenses:** Modify existing expense records.
- **Delete Expenses:** Remove expense records.
- **CSV Integration:** Load expense data from CSV into PostgreSQL and export updated records back to CSV.

## Database Operations

The application supports the following SQL operations:

| SQL Operation | Functionality |
|---|---|
| SELECT | Retrieve and filter expense records |
| INSERT | Add new expense records |
| UPDATE | Modify existing records |
| DELETE | Remove expense records |
| MERGE / UPSERT | Insert or update records based on matching conditions |

## Technology Stack

| Component | Technology |
|---|---|
| LLM | GPT-5.6-Sol |
| Programming Language | Python |
| Tool Calling | OpenAI Function / Tool Calling |
| Database | PostgreSQL |
| User Interface | Streamlit |
| Data Source & Export | CSV |

## How Tool Calling Works

1. The user submits a request in natural language.
2. The LLM interprets the request and identifies the required operation.
3. The LLM selects the appropriate tool and provides its arguments.
4. Python invokes the corresponding function.
5. The function executes the required SQL operation against PostgreSQL.
6. The application returns the result to the user.
7. Updated expense data can be exported as a CSV file.

## Example User Requests

```text
Add ₹500 for groceries today.

Show all expenses for this month.

Update my last restaurant expense to ₹800.

Delete the incorrect expense entry.

Show my total spending on groceries.
```

## Learning Outcomes

- Hands-on experience with LLM Tool Calling.
- Understanding how LLMs select and invoke backend functions.
- Integrating Python functions with PostgreSQL.
- Connecting natural language interfaces with structured data systems.
- Building an AI-powered data application using Streamlit.

## Running the Application

Clone the repository:

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables for the OpenAI API and PostgreSQL connection.

Run the Streamlit application:

```bash
streamlit run app.py
```

## Demo

Add your project demonstration video or GIF here.

---

**Project Focus:** Generative AI | LLM Tool Calling | AI Engineering | Data Engineering

Built as a hands-on learning project to explore how LLMs can bridge natural language interfaces with traditional data systems.
