
from typing import Any

from neo4j import Driver


def create_node(
    driver: Driver,
    label: str,
    properties: dict[str, Any],
    id_property: str,
) -> None:
    """
    Create or update a graph node using MERGE.
    """

    if not properties.get(id_property):
        raise ValueError(f"Missing required property: {id_property}")

    query = f"""
    MERGE (n:{label} {{{id_property}: $node_id}})
    SET n += $properties
    """

    with driver.session() as session:
        session.run(
            query,
            node_id=properties[id_property],
            properties=properties,
        )
