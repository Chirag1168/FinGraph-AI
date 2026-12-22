
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node


def main():
    driver = get_neo4j_driver()

    customer = {
        "customer_id": "FG-CUST-001",
        "name": "Rahul Sharma",
        "risk_category": "LOW",
    }

    try:
        create_node(
            driver=driver,
            label="Customer",
            properties=customer,
            id_property="customer_id",
        )
        print("Customer node created successfully!")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
