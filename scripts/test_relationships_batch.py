from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.ingestion.batch import create_nodes_batch
from fingraph_ai.ingestion.relationships_batch import (
    create_relationships_batch,
)


def main():
    driver = get_neo4j_driver()

    accounts = [
        {
            "account_id": "FG-ACC-002",
            "account_type": "SAVINGS",
            "currency": "INR",
            "status": "ACTIVE",
        },
        {
            "account_id": "FG-ACC-003",
            "account_type": "CURRENT",
            "currency": "INR",
            "status": "ACTIVE",
        },
        {
            "account_id": "FG-ACC-004",
            "account_type": "SAVINGS",
            "currency": "INR",
            "status": "ACTIVE",
        },
    ]

    relationships = [
        {
            "source_id": "FG-CUST-001",
            "target_id": "FG-ACC-002",
        },
        {
            "source_id": "FG-CUST-002",
            "target_id": "FG-ACC-003",
        },
        {
            "source_id": "FG-CUST-003",
            "target_id": "FG-ACC-004",
        },
    ]

    try:
        # Step 1: Create accounts in a batch
        create_nodes_batch(
            driver=driver,
            entity_type="account",
            records=accounts,
        )

        # Step 2: Create relationships in one transaction
        processed = create_relationships_batch(
            driver=driver,
            source_type="customer",
            relationship_type="OWNS",
            target_type="account",
            records=relationships,
        )

        print(f"Successfully created {processed} relationships.")

    finally:
        driver.close()


if __name__ == "__main__":
    main()