from typing import Any

from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


def create_node(
    driver: Driver,
    entity_type: str,
    properties: dict[str, Any],
) -> None:
    """
    Create or update a banking entity node with property validation.
    """

    entity_type = entity_type.lower()
    config = ENTITY_CONFIG.get(entity_type)

    if config is None:
        raise ValueError(f"Unsupported entity type: {entity_type}")

    label = config["label"]
    id_property = config["id_property"]
    allowed_properties = config["allowed_properties"]

    # Validate required ID
    node_id = properties.get(id_property)

    if not node_id:
        raise ValueError(f"Missing required property: {id_property}")

    # Validate property names
    invalid_properties = set(properties.keys()) - allowed_properties

    if invalid_properties:
        raise ValueError(
            f"Invalid properties for {entity_type}: "
            f"{sorted(invalid_properties)}"
        )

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