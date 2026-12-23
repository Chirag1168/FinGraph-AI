
from typing import Any

from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


def get_node_by_id(
    driver: Driver,
    entity_type: str,
    node_id: str,
) -> dict[str, Any] | None:
    """
    Retrieve a banking entity node using its unique ID.
    """

    # Normalize the input so entity types are accepted consistently.
    entity_type = entity_type.lower()

    # Entity configuration supplies the Neo4j label and ID property.
    config = ENTITY_CONFIG.get(entity_type)

    if config is None:
        raise ValueError(
            f"Unsupported entity type: {entity_type}"
        )

    if not node_id:
        raise ValueError("Node ID cannot be empty")

    label = config["label"]
    id_property = config["id_property"]

    # Use a parameter for the user-provided ID instead of inserting it into
    # the Cypher query directly.
    query = f"""
    MATCH (n:{label} {{{id_property}: $node_id}})
    RETURN properties(n) AS node
    """

    # A context manager closes the Neo4j session automatically.
    with driver.session() as session:
        result = session.run(
            query,
            node_id=node_id,
        )

        # The query should return at most one record for a unique node ID.
        record = result.single()

        if record is None:
            return None

        return record["node"]



def get_customer_profile(
    driver: Driver,
    customer_id: str,
) -> dict[str, Any] | None:
    """
    Retrieve a customer along with their accounts and loans.
    """
    if not customer_id:
        raise ValueError("Customer ID cannot be empty")

    # OPTIONAL MATCH keeps the customer in the result even when it has no
    # accounts or loans. DISTINCT prevents duplicate properties from being
    # collected when multiple graph paths reach the same node.
    query = """
    MATCH (c:Customer {customer_id: $customer_id})

    OPTIONAL MATCH (c)-[:OWNS]->(a:Account)
    WITH c, collect(DISTINCT properties(a)) AS accounts

    OPTIONAL MATCH (c)-[:HAS_LOAN]->(l:Loan)

    RETURN
        properties(c) AS customer,
        accounts,
        collect(DISTINCT properties(l)) AS loans
    """

    # A context manager closes the Neo4j session automatically.
    with driver.session() as session:
        result = session.run(query, customer_id=customer_id)
        record = result.single()

        if record is None:
            return None

        # Return the related lists under clear keys for API consumers.
        return {
            "customer": record["customer"],
            "accounts": record["accounts"],
            "loans": record["loans"],
        }



def get_account_transactions(
    driver: Driver,
    account_id: str,
) -> list[dict[str, Any]]:
    """
    Retrieve transactions associated with an account,
    including merchant details.
    """
    if not account_id:
        raise ValueError("Account ID cannot be empty")

    query = """
    MATCH (a:Account {account_id: $account_id})

    OPTIONAL MATCH (a)-[:SENT_FROM]->(sent:Transaction)
    OPTIONAL MATCH (received:Transaction)-[:RECEIVED_IN]->(a)

    WITH [
        t IN (collect(DISTINCT sent) + collect(DISTINCT received))
        WHERE t IS NOT NULL
    ] AS transactions

    UNWIND transactions AS t

    OPTIONAL MATCH (t)-[:PAID_TO]->(m:Merchant)

    WITH t, m
    ORDER BY t.transaction_date DESC

    RETURN
        properties(t) AS transaction,
        properties(m) AS merchant
    """

    with driver.session() as session:
        result = session.run(query, account_id=account_id)

        return [
            {
                "transaction": record["transaction"],
                "merchant": record["merchant"],
            }
            for record in result
        ]
