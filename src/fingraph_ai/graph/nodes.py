
from typing import Any

from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


def create_node(
    driver: Driver,
    entity_type: str,
    properties: dict[str, Any],
) -> None:
    """
    Create or update a banking entity node.
    """

    config = ENTITY_CONFIG.get(entity_type.lower())

    if config is None:
        raise ValueError(f"Unsupported entity type: {entity_type}")

    label = config["label"]
    id_property = config["id_property"]

    node_id = properties.get(id_property)

    if not node_id:
        raise ValueError(f"Missing required property: {id_property}")

    query = f"""
    MERGE (n:{label} {{{id_property}: $node_id}})
    SET n += $properties
    """

    with driver.session() as session:
        session.run(
            query,
            node_id=node_id,
            properties=properties,
        )
