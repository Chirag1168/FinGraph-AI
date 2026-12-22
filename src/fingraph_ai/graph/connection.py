
import os

from dotenv import load_dotenv
from neo4j import Driver, GraphDatabase


# Load environment variables from project root .env
load_dotenv()


def get_neo4j_driver() -> Driver:
    """Create and return a Neo4j database driver."""

    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")

    if not all([uri, username, password]):
        raise ValueError(
            "Neo4j configuration missing. Check your .env file."
        )

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password)
    )

    return driver


def verify_connection() -> bool:
    """Verify connectivity with Neo4j AuraDB."""

    driver = get_neo4j_driver()

    try:
        driver.verify_connectivity()
        print("Successfully connected to Neo4j AuraDB!")
        return True

    finally:
        driver.close()
