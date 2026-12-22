
from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.graph.schema import create_constraints


def main():
    driver = get_neo4j_driver()

    try:
        create_constraints(driver)
    finally:
        driver.close()


if __name__ == "__main__":
    main()
