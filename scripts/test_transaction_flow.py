
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node
from fingraph_ai.graph.relationships import create_relationship


def main():
    driver = get_neo4j_driver()

    transaction = {
        "transaction_id": "FG-TXN-001",
        "amount": 2500.00,
        "currency": "INR",
        "timestamp": "2026-12-23T10:30:00",
        "transaction_type": "DEBIT",
        "status": "SUCCESS",
    }

    merchant = {
        "merchant_id": "FG-MER-001",
        "name": "Amazon",
        "category": "E_COMMERCE",
        "location": "India",
    }

    try:
        # Step 1: Create Transaction node
        create_node(
            driver=driver,
            entity_type="transaction",
            properties=transaction,
        )

        # Step 2: Create Merchant node
        create_node(
            driver=driver,
            entity_type="merchant",
            properties=merchant,
        )

        # Step 3: Connect Account to Transaction
        create_relationship(
            driver=driver,
            source_type="account",
            source_id="FG-ACC-001",
            relationship_type="SENT_FROM",
            target_type="transaction",
            target_id="FG-TXN-001",
        )

        # Step 4: Connect Transaction to Merchant
        create_relationship(
            driver=driver,
            source_type="transaction",
            source_id="FG-TXN-001",
            relationship_type="PAID_TO",
            target_type="merchant",
            target_id="FG-MER-001",
        )

        print("Transaction flow created successfully!")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
