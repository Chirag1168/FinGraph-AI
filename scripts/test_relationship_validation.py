from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.relationships import create_relationship


def main():
    driver = get_neo4j_driver()

    try:
        try:
            create_relationship(
                driver=driver,
                source_type="customer",
                source_id="FG-CUST-DOES-NOT-EXIST",
                relationship_type="OWNS",
                target_type="account",
                target_id="FG-ACC-001",
            )

        except ValueError as error:
            print(f"Validation works: {error}")

        else:
            raise AssertionError(
                "Expected missing-node validation to fail."
            )

    finally:
        driver.close()


if __name__ == "__main__":
    main()