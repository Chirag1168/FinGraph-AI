
import json
import re

from fingraph_ai.generation.llm import generate_response
from fingraph_ai.retrieval import (
    get_node_by_id,
    get_customer_profile,
    get_account_transactions,
)


def process_question(driver, question: str) -> dict:
    """
    Retrieve relevant banking data from Neo4j
    and generate a natural-language answer using Ollama.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    # Identify supported banking IDs.
    customer_match = re.search(
        r"FG-CUST-[A-Za-z0-9_-]+",
        question,
        re.IGNORECASE,
    )

    account_match = re.search(
        r"FG-ACC-[A-Za-z0-9_-]+",
        question,
        re.IGNORECASE,
    )

    # Retrieve customer profile.
    if customer_match:
        customer_id = customer_match.group(0).upper()
        data = get_customer_profile(driver, customer_id)

        if data is None:
            return {
                "question": question,
                "answer": f"No customer found with ID {customer_id}.",
            }

    # Retrieve account transactions or account details.
    elif account_match:
        account_id = account_match.group(0).upper()

        if re.search(r"transaction|history|activity|payment", question, re.IGNORECASE):
            data = get_account_transactions(driver, account_id)
        else:
            data = get_node_by_id(driver, "account", account_id)

        if not data:
            return {
                "question": question,
                "answer": f"No account data found for {account_id}.",
            }

    else:
        return {
            "question": question,
            "answer": (
                "Please include a valid customer ID "
                "(e.g. FG-CUST-101) or account ID "
                "(e.g. FG-ACC-101) in your question."
            ),
        }

    # Convert retrieved graph data into model-readable context.
    context = json.dumps(data, indent=2, default=str)

    system_prompt = """
    You are FinGraph AI, a banking graph intelligence assistant.

    Answer the user's question using ONLY the banking data provided.
    Do not invent customer details, transactions, balances or amounts.
    If information is unavailable, clearly say so.
    Explain the results in simple, clear language.
    Never expose internal database queries.
    """

    prompt = f"""
    User question:
    {question}

    Retrieved banking data from Neo4j:
    {context}

    Explain the relevant information to the user.
    """

    answer = generate_response(
        prompt=prompt,
        system_prompt=system_prompt,
    )

    return {
        "question": question,
        "answer": answer,
        "data": data,
    }
