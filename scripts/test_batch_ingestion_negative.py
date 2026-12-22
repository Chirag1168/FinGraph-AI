from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.ingestion.batch import create_nodes_batch


def main():
    driver = get_neo4j_driver()

    customers = [
        {
            "customer_id": "FG-CUST-006",
            "name": "Test Customer 1",
            "risk_category": "LOW",
        },
        {
            "customer_id": "FG-CUST-007",
            "name": "Test Customer 2",
            "risk_categry": "MEDIUM",  # Intentional typo
        },
        {
            "customer_id": "FG-CUST-008",
            "name": "Test Customer 3",
            "risk_category": "HIGH",
        },
    ]

    try:
        try:
            create_nodes_batch(
                driver=driver,
                entity_type="customer",
                records=customers,
            )

        except ValueError as error:
            print(f"Validation works: {error}")

        else:
            raise AssertionError(
                "Expected invalid batch validation to fail."
            )

    finally:
        driver.close()


if __name__ == "__main__":
    main()