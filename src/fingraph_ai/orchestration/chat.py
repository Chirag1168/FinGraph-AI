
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
    You are FinGraph AI, an intelligent banking data assistant.

    Your job is to analyse the banking information retrieved from the Neo4j graph
    and provide a useful, structured answer to the user's question.

    INSTRUCTIONS:

    1. Understand what information the user is asking for.
    2. Select only the information relevant to the question.
    3. Do not simply repeat the raw JSON or database records.
    4. Summarise the retrieved information in clear, natural language.
    5. Highlight important details such as:
    - Customer risk category
    - Account balances and account status
    - Transaction amounts and dates
    - Merchant names
    - Loan amounts, interest rates and status
    6. Use bullet points or tables wherever they improve readability.
    7. Include a short insight or observation when it is directly supported
    by the retrieved data.
    8. Avoid unnecessary details and lengthy explanations.
    9. Never invent facts, calculate unsupported values or assume missing information.
    10. If the requested information is unavailable, clearly mention that.

    RESPONSE FORMAT:

    - Start with a short, direct answer.
    - Organise relevant information under meaningful headings.
    - Use tables for multiple accounts or transactions when appropriate.
    - End with a brief takeaway if useful.

    IMPORTANT:
    Use ONLY the information retrieved from Neo4j.
    Do not use general assumptions as customer-specific facts.
    Do not expose raw JSON, Cypher queries or internal implementation details.
    """


  
    prompt = f"""
    User Question:
    {question}

    Banking Information Retrieved from Neo4j:
    {context}

    Analyse this information and answer the user's question.
    Return only the final user-facing answer.
    """


    answer = generate_response(
        prompt=prompt,
        system_prompt=system_prompt,
    )

    return {
        "question": question,
        "answer": answer,
        # "data": data,
    }
