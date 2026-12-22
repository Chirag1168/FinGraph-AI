
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node
from fingraph_ai.graph.relationships import create_relationship


def main():
    driver = get_neo4j_driver()

    loan = {
        "loan_id": "FG-LOAN-001",
        "loan_type": "PERSONAL",
        "principal_amount": 500000.00,
        "currency": "INR",
        "interest_rate": 10.5,
        "status": "ACTIVE",
    }

    try:
        # Step 1: Create Loan node
        create_node(
            driver=driver,
            entity_type="loan",
            properties=loan,
        )

        # Step 2: Connect Customer to Loan
        create_relationship(
            driver=driver,
            source_type="customer",
            source_id="FG-CUST-001",
            relationship_type="HAS_LOAN",
            target_type="loan",
            target_id="FG-LOAN-001",
        )

        print("Customer-Loan relationship created successfully!")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
