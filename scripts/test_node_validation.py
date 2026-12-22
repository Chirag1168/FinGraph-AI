from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node


def main():
    driver = get_neo4j_driver()

    customer = {
        "customer_id": "FG-CUST-TEST",
        "name": "Test Customer",
        "risk_categry": "LOW",  # Intentional typo
    }

    try:
        try:
            create_node(
                driver=driver,
                entity_type="customer",
                properties=customer,
            )

        except ValueError as error:
            print(f"Validation works: {error}")

        else:
            raise AssertionError(
                "Expected invalid property validation to fail."
            )

    finally:
        driver.close()


if __name__ == "__main__":
    main()