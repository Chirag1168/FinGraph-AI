
import json
import re

from fingraph_ai.generation.llm import (
    generate_response,
    generate_tool_call,
)
from fingraph_ai.retrieval import (
    get_node_by_id,
    get_customer_profile,
    get_account_transactions,
)


# Only these three tools are available to the LLM.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_customer_profile",
            "description": (
                "Retrieve a customer's profile, associated accounts, "
                "and loans using their customer ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID, e.g. FG-CUST-101"
                    }
                },
                "required": ["customer_id"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_details",
            "description": (
                "Retrieve an account's details, such as balance, "
                "account type, and status."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Account ID, e.g. FG-ACC-101"
                    }
                },
                "required": ["account_id"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_transactions",
            "description": (
                "Retrieve transaction history, payments, and activity "
                "for a specific account."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {
                        "type": "string",
                        "description": "Account ID, e.g. FG-ACC-101"
                    }
                },
                "required": ["account_id"],
                "additionalProperties": False
            }
        }
    }
]


def _execute_tool(driver, tool_name: str, arguments: dict, question: str):
    """
    Validate and execute one approved retrieval tool.
    """

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    if tool_name == "get_customer_profile":
        expected_keys = {"customer_id"}

        if set(arguments.keys()) != expected_keys:
            raise ValueError("Invalid arguments for customer profile retrieval.")

        customer_id = arguments["customer_id"]

        if not isinstance(customer_id, str):
            raise ValueError("Customer ID must be a string.")

        customer_id = customer_id.strip().upper()

        if not re.fullmatch(r"FG-CUST-[A-Z0-9_-]+", customer_id):
            raise ValueError("Invalid customer ID format.")

        if customer_id not in question.upper():
            raise ValueError("The customer ID must be present in the user's question.")

        return get_customer_profile(driver, customer_id)

    elif tool_name == "get_account_details":
        expected_keys = {"account_id"}

        if set(arguments.keys()) != expected_keys:
            raise ValueError("Invalid arguments for account details retrieval.")

        account_id = arguments["account_id"]

        if not isinstance(account_id, str):
            raise ValueError("Account ID must be a string.")

        account_id = account_id.strip().upper()

        if not re.fullmatch(r"FG-ACC-[A-Z0-9_-]+", account_id):
            raise ValueError("Invalid account ID format.")

        if account_id not in question.upper():
            raise ValueError("The account ID must be present in the user's question.")

        return get_node_by_id(driver, "account", account_id)

    elif tool_name == "get_account_transactions":
        expected_keys = {"account_id"}

        if set(arguments.keys()) != expected_keys:
            raise ValueError("Invalid arguments for transaction retrieval.")

        account_id = arguments["account_id"]

        if not isinstance(account_id, str):
            raise ValueError("Account ID must be a string.")

        account_id = account_id.strip().upper()

        if not re.fullmatch(r"FG-ACC-[A-Z0-9_-]+", account_id):
            raise ValueError("Invalid account ID format.")

        if account_id not in question.upper():
            raise ValueError("The account ID must be present in the user's question.")

        return get_account_transactions(driver, account_id)

    else:
        raise ValueError(f"Unsupported tool requested: {tool_name}")


def process_question(driver, question: str) -> dict:
    """
    Select an approved retrieval tool using Groq,
    retrieve data from Neo4j, and generate a final answer.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    tool_selection_prompt = """
    Select the most appropriate banking retrieval tool for the user's question.

    Rules:
    1. Use get_customer_profile for customer profile, account overview,
       or loan-related questions.
    2. Use get_account_details for account balance, account type,
       or account status questions.
    3. Use get_account_transactions for transaction history,
       payments, or account activity questions.
    4. Extract the exact ID from the user's question.
    5. Never invent or guess an ID.
    6. If the question does not contain a supported customer ID
       or account ID, do not call any tool.
    """

    # Ask Groq to select an approved retrieval tool.
    tool_result = generate_tool_call(
        prompt=question,
        tools=TOOLS,
        system_prompt=tool_selection_prompt,
    )

    tool_calls = tool_result.get("tool_calls", [])

    if not tool_calls:
        return {
            "question": question,
            "answer": (
                "Please include a valid customer ID "
                "(e.g. FG-CUST-101) or account ID "
                "(e.g. FG-ACC-101) so I can retrieve the relevant banking data."
            )
        }

    # MVP supports one retrieval tool call per question.
    if len(tool_calls) != 1:
        raise ValueError("Only one retrieval tool call is supported at present.")

    selected_tool = tool_calls[0].get("function", {})
    tool_name = selected_tool.get("name")
    raw_arguments = selected_tool.get("arguments", "{}")

    if not tool_name:
        raise ValueError("Groq did not provide a valid tool name.")

    try:
        arguments = json.loads(raw_arguments)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("Groq returned invalid tool arguments.")

    # Execute only the approved and validated Python function.
    data = _execute_tool(
        driver=driver,
        tool_name=tool_name,
        arguments=arguments,
        question=question,
    )

    if data is None or data == []:
        return {
            "question": question,
            "answer": "No matching banking information was found in Neo4j."
        }

    # Prepare retrieved information for final answer generation.
    context = json.dumps(data, indent=2, default=str)

    system_prompt = """
    You are FinGraph AI, an intelligent banking data assistant.

    Your task is to answer the user's question using only the
    banking information retrieved from the Neo4j database.

    INSTRUCTIONS:
    1. Understand what information the user is asking for.
    2. Select only relevant information from the retrieved data.
    3. Do not simply repeat raw JSON.
    4. Present the answer in clear, natural language.
    5. Highlight relevant details such as balances, account status,
       transaction amounts, dates, merchant names, and loan details.
    6. Use bullet points or tables where useful.
    7. Include insights only when directly supported by the data.
    8. Never invent facts or assume missing information.
    9. If requested information is unavailable, clearly say so.

    Use ONLY the information retrieved from Neo4j.
    Do not expose raw JSON, Cypher queries, or internal implementation details.
    """

    prompt = f"""
    User Question:
    {question}

    Banking Information Retrieved from Neo4j:
    {context}

    Analyse the retrieved information and answer the user's question.
    Return only the final user-facing answer.
    """

    answer = generate_response(
        prompt=prompt,
        system_prompt=system_prompt,
    )

    return {
        "question": question,
        "answer": answer,
    }
