
from typing import Any


def transform_banking_datasets(
    datasets: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """
    Transform banking datasets into graph nodes and relationships.

    Foreign-key fields are removed from node properties and
    converted into Neo4j relationship records.
    """

    # Prepare node records. Customer and merchant records have no foreign keys,
    # so they can be copied directly; other records must omit their links.

    customers = [
        record.copy()
        for record in datasets["customers"]
    ]

    # An account belongs to a customer, so customer_id becomes a relationship
    # instead of remaining on the Account node.
    accounts = [
        {
            key: value
            for key, value in record.items()
            if key != "customer_id"
        }
        for record in datasets["accounts"]
    ]

    # Transaction foreign keys are modeled as relationships, not node properties.
    transactions = [
        {
            key: value
            for key, value in record.items()
            if key not in {"account_id", "merchant_id"}
        }
        for record in datasets["transactions"]
    ]

    merchants = [
        record.copy()
        for record in datasets["merchants"]
    ]

    loans = [
        {
            key: value
            for key, value in record.items()
            if key != "customer_id"
        }
        for record in datasets["loans"]
    ]

    # Define relationship payloads in the format expected by the batch loader.
    # Each payload contains the source/target types and the records to write.

    relationships = {
        "customer_owns_account": {
            "source_type": "customer",
            "relationship_type": "OWNS",
            "target_type": "account",
            "records": [
                {
                    "source_id": account["customer_id"],
                    "target_id": account["account_id"],
                }
                for account in datasets["accounts"]
            ],
        },
        "customer_has_loan": {
            "source_type": "customer",
            "relationship_type": "HAS_LOAN",
            "target_type": "loan",
            "records": [
                {
                    "source_id": loan["customer_id"],
                    "target_id": loan["loan_id"],
                }
                for loan in datasets["loans"]
            ],
        },
        "account_sent_transaction": {
            "source_type": "account",
            "relationship_type": "SENT_FROM",
            "target_type": "transaction",
            "records": [],
        },
        "transaction_received_account": {
            "source_type": "transaction",
            "relationship_type": "RECEIVED_IN",
            "target_type": "account",
            "records": [],
        },
        "transaction_paid_merchant": {
            "source_type": "transaction",
            "relationship_type": "PAID_TO",
            "target_type": "merchant",
            "records": [],
        },
    }

    # Convert transaction direction into graph edges. A debit starts at an
    # account and a credit ends at one.

    for transaction in datasets["transactions"]:
        transaction_type = transaction["transaction_type"].upper()

        if transaction_type == "DEBIT":
            relationships["account_sent_transaction"]["records"].append(
                {
                    "source_id": transaction["account_id"],
                    "target_id": transaction["transaction_id"],
                }
            )

            # A successful debit represents a completed merchant payment.
            if transaction["status"].upper() == "SUCCESS":
                relationships["transaction_paid_merchant"]["records"].append(
                    {
                        "source_id": transaction["transaction_id"],
                        "target_id": transaction["merchant_id"],
                    }
                )

        elif transaction_type == "CREDIT":
            relationships["transaction_received_account"]["records"].append(
                {
                    "source_id": transaction["transaction_id"],
                    "target_id": transaction["account_id"],
                }
            )

        else:
            raise ValueError(
                f"Unsupported transaction type: {transaction_type}"
            )

    # Return node collections and relationship collections separately so callers
    # can load nodes before creating relationships.

    return {
        "nodes": {
            "customer": customers,
            "account": accounts,
            "transaction": transactions,
            "merchant": merchants,
            "loan": loans,
        },
        "relationships": relationships,
    }
