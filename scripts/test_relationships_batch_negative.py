from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.ingestion.batch import create_nodes_batch
from fingraph_ai.ingestion.relationships_batch import (
    create_relationships_batch,
)


def main():
    driver = get_neo4j_driver()

    accounts = [
        {
            "account_id": "FG-ACC-005",
            "account_type": "SAVINGS",
            "currency": "INR",
            "status": "ACTIVE",
        },
        {
            "account_id": "FG-ACC-006",
            "account_type": "CURRENT",
            "currency": "INR",
            "status": "ACTIVE",
        },
        {
            "account_id": "FG-ACC-007",
            "account_type": "SAVINGS",
            "currency": "INR",
            "status": "ACTIVE",
        },
    ]

    relationships = [
        {
            "source_id": "FG-CUST-001",
            "target_id": "FG-ACC-005",
        },
        {
            "source_id": "FG-CUST-002",
            "target_id": "FG-ACC-006",
        },
        {
            "source_id": "FG-CUST-DOES-NOT-EXIST",
            "target_id": "FG-ACC-007",
        },
    ]

    try:
        # Create accounts first
        create_nodes_batch(
            driver=driver,
            entity_type="account",
            records=accounts,
        )

        # Attempt relationship creation
        try:
            create_relationships_batch(
                driver=driver,
                source_type="customer",
                relationship_type="OWNS",
                target_type="account",
                records=relationships,
            )

        except ValueError as error:
            print(f"Transaction rolled back: {error}")

        else:
            raise AssertionError(
                "Expected relationship transaction to fail."
            )

        # Verify that the first two relationships were also rolled back
        with driver.session() as session:
            result = session.run(
                """
                MATCH (c:Customer)-[r:OWNS]->(a:Account)
                WHERE a.account_id IN $account_ids
                RETURN count(r) AS relationship_count
                """,
                account_ids=["FG-ACC-005", "FG-ACC-006"],
            )

            count = result.single()["relationship_count"]

        if count == 0:
            print("Atomicity verified: No relationships were created.")
        else:
            raise AssertionError(
                f"Rollback failed. Found {count} relationships."
            )

    finally:
        driver.close()


if __name__ == "__main__":
    main()