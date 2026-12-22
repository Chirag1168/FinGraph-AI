
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node


def main():
    driver = get_neo4j_driver()

    customer = {
        "customer_id": "FG-CUST-002",
        "name": "Priya Sharma",
        "risk_category": "MEDIUM",
    }

    try:
        create_node(
            driver=driver,
            entity_type="customer",
            properties=customer,
        )

        print("Customer node created successfully!")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
