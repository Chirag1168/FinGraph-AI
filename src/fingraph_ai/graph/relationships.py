
from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


def create_relationship(
    driver: Driver,
    source_type: str,
    source_id: str,
    relationship_type: str,
    target_type: str,
    target_id: str,
) -> None:
    """
    Create a relationship between two existing graph nodes.
    """

    source_config = ENTITY_CONFIG.get(source_type.lower())
    target_config = ENTITY_CONFIG.get(target_type.lower())

    if source_config is None:
        raise ValueError(f"Unsupported source entity: {source_type}")

    if target_config is None:
        raise ValueError(f"Unsupported target entity: {target_type}")

    allowed_relationships = {
        "OWNS",
        "SENT_FROM",
        "RECEIVED_IN",
        "PAID_TO",
        "HAS_LOAN",
    }

    if relationship_type not in allowed_relationships:
        raise ValueError(
            f"Unsupported relationship type: {relationship_type}"
        )

    source_label = source_config["label"]
    source_id_property = source_config["id_property"]

    target_label = target_config["label"]
    target_id_property = target_config["id_property"]

    query = f"""
    MATCH (source:{source_label} {{{source_id_property}: $source_id}})
    MATCH (target:{target_label} {{{target_id_property}: $target_id}})
    MERGE (source)-[r:{relationship_type}]->(target)
    """

    with driver.session() as session:
        result = session.run(
            query,
            source_id=source_id,
            target_id=target_id,
        )

        result.consume()
