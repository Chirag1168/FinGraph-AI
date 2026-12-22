
from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


ALLOWED_RELATIONSHIPS = {
    ("customer", "OWNS", "account"),
    ("account", "SENT_FROM", "transaction"),
    ("transaction", "RECEIVED_IN", "account"),
    ("transaction", "PAID_TO", "merchant"),
    ("customer", "HAS_LOAN", "loan"),
}


def create_relationship(
    driver: Driver,
    source_type: str,
    source_id: str,
    relationship_type: str,
    target_type: str,
    target_id: str,
) -> None:
    """
    Create a relationship between two existing banking entities.
    """

    source_type = source_type.lower()
    target_type = target_type.lower()

    source_config = ENTITY_CONFIG.get(source_type)
    target_config = ENTITY_CONFIG.get(target_type)

    if source_config is None:
        raise ValueError(f"Unsupported source entity: {source_type}")

    if target_config is None:
        raise ValueError(f"Unsupported target entity: {target_type}")

    relationship_key = (
        source_type,
        relationship_type,
        target_type,
    )

    if relationship_key not in ALLOWED_RELATIONSHIPS:
        raise ValueError(
            f"Invalid relationship: {relationship_key}"
        )

    if not source_id or not target_id:
        raise ValueError("Source ID and Target ID are required.")

    source_label = source_config["label"]
    source_id_property = source_config["id_property"]

    target_label = target_config["label"]
    target_id_property = target_config["id_property"]

    query = f"""
    MATCH (source:{source_label} {{{source_id_property}: $source_id}})
    MATCH (target:{target_label} {{{target_id_property}: $target_id}})
    MERGE (source)-[r:{relationship_type}]->(target)
    RETURN count(r) AS relationship_count
    """

    with driver.session() as session:
        result = session.run(
            query,
            source_id=source_id,
            target_id=target_id,
        )

        record = result.single()

        if record is None or record["relationship_count"] == 0:
            raise ValueError(
                "Relationship creation failed. "
                "Source or target node may not exist."
            )
