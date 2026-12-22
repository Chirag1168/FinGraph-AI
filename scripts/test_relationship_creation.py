
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.nodes import create_node
from fingraph_ai.graph.relationships import create_relationship


def main():
    driver = get_neo4j_driver()

    account = {
        "account_id": "FG-ACC-001",
        "account_type": "SAVINGS",
        "currency": "INR",
        "status": "ACTIVE",
    }

    try:
        # Step 1: Create Account node
        create_node(
            driver=driver,
            entity_type="account",
            properties=account,
        )

        # Step 2: Connect Customer to Account
        create_relationship(
            driver=driver,
            source_type="customer",
            source_id="FG-CUST-001",
            relationship_type="OWNS",
            target_type="account",
            target_id="FG-ACC-001",
        )

        print("Customer-Account relationship created successfully!")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
