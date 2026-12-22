from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.ingestion.batch import create_nodes_batch


def main():
    driver = get_neo4j_driver()

    customers = [
        {
            "customer_id": "FG-CUST-003",
            "name": "Amit Verma",
            "risk_category": "LOW",
        },
        {
            "customer_id": "FG-CUST-004",
            "name": "Neha Gupta",
            "risk_category": "MEDIUM",
        },
        {
            "customer_id": "FG-CUST-005",
            "name": "Rohit Mehta",
            "risk_category": "HIGH",
        },
    ]

    try:
        processed = create_nodes_batch(
            driver=driver,
            entity_type="customer",
            records=customers,
            batch_size=500,
        )

        print(f"Successfully processed {processed} customers.")

    finally:
        driver.close()


if __name__ == "__main__":
    main()