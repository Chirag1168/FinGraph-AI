from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG
from fingraph_ai.graph.relationships import ALLOWED_RELATIONSHIPS


def create_relationships_batch(
    driver: Driver,
    source_type: str,
    relationship_type: str,
    target_type: str,
    records: list[dict[str, str]],
) -> int:
    """
    Create multiple relationships atomically.
    """

    # Normalize names so callers can use different casing.
    source_type = source_type.lower()
    target_type = target_type.lower()
    relationship_type = relationship_type.upper()

    # Resolve the Neo4j labels and ID properties from the entity configuration.
    source_config = ENTITY_CONFIG.get(source_type)
    target_config = ENTITY_CONFIG.get(target_type)

    if source_config is None:
        raise ValueError(f"Unsupported source entity: {source_type}")

    if target_config is None:
        raise ValueError(f"Unsupported target entity: {target_type}")

    # Validate the complete source/relationship/target combination.
    relationship_key = (
        source_type,
        relationship_type,
        target_type,
    )

    if relationship_key not in ALLOWED_RELATIONSHIPS:
        raise ValueError(f"Invalid relationship: {relationship_key}")

    # An empty input does not require a database operation.
    if not records:
        return 0

    # Validate every record before opening a transaction so invalid input
    # cannot cause a partial database update.
    for index, record in enumerate(records):

        if set(record.keys()) != {"source_id", "target_id"}:
            raise ValueError(
                f"Invalid fields in relationship record {index}."
            )

        if not record.get("source_id"):
            raise ValueError(
                f"Record {index} is missing source_id."
            )

        if not record.get("target_id"):
            raise ValueError(
                f"Record {index} is missing target_id."
            )

    source_label = source_config["label"]
    source_id_property = source_config["id_property"]

    target_label = target_config["label"]
    target_id_property = target_config["id_property"]

    # UNWIND turns the input list into rows. MATCH finds both existing nodes,
    # and MERGE creates the relationship only when it does not already exist.
    query = f"""
    UNWIND $records AS record

    MATCH (source:{source_label} {{{source_id_property}: record.source_id}})
    MATCH (target:{target_label} {{{target_id_property}: record.target_id}})

    MERGE (source)-[r:{relationship_type}]->(target)

    RETURN count(r) AS relationships_processed
    """

    # This transaction callback is retried by execute_write when Neo4j reports
    # a transient transaction failure.
    def create_relationships_transaction(tx):
        result = tx.run(query, records=records)
        result_record = result.single()

        processed = result_record["relationships_processed"]

        # MATCH skips rows whose source or target node does not exist.
        # A lower count means at least one relationship could not be created.
        if processed != len(records):
            raise ValueError(
                "Some relationships could not be created. "
                "One or more source or target nodes may not exist."
            )

        return processed

    # execute_write keeps the entire operation in one atomic transaction.
    with driver.session() as session:
        return session.execute_write(
            create_relationships_transaction
        )