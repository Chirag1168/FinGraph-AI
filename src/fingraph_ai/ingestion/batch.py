from typing import Any

from neo4j import Driver

from fingraph_ai.graph.config import ENTITY_CONFIG


def create_nodes_batch(
    driver: Driver,
    entity_type: str,
    records: list[dict[str, Any]],
    batch_size: int = 500,
) -> int:
    """
    Create or update multiple banking entity nodes in batches.
    """

    # Normalize the entity name so callers can use uppercase or lowercase values.
    entity_type = entity_type.lower()

    # Resolve the Neo4j label, unique ID property, and allowed fields from config.
    config = ENTITY_CONFIG.get(entity_type)

    if config is None:
        raise ValueError(f"Unsupported entity type: {entity_type}")

    # An empty input does not require a database operation.
    if not records:
        return 0

    # A non-positive batch size would cause an invalid range or an infinite loop.
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero.")

    label = config["label"]
    id_property = config["id_property"]
    allowed_properties = config["allowed_properties"]

    # Validate every record before writing anything so a bad record cannot
    # leave a partially updated database.
    for index, record in enumerate(records):
        node_id = record.get(id_property)

        if not node_id:
            raise ValueError(
                f"Record at index {index} is missing {id_property}."
            )

        invalid_properties = set(record.keys()) - allowed_properties

        if invalid_properties:
            raise ValueError(
                f"Invalid properties in record {index}: "
                f"{sorted(invalid_properties)}"
            )

    # UNWIND converts the list passed as $records into individual rows.
    # MERGE finds an existing node by its ID or creates it, then SET updates
    # all properties from the current record.
    query = f"""
    UNWIND $records AS record
    MERGE (n:{label} {{{id_property}: record.{id_property}}})
    SET n += record
    """

    total_processed = 0

    # One session is reused for all batches to avoid opening a new connection
    # for every write.
    with driver.session() as session:
        # Slice the records into chunks so large imports are processed in
        # manageable groups.
        for start in range(0, len(records), batch_size):
            batch = records[start:start + batch_size]

            # consume() waits for the query to finish before the next batch.
            session.run(query, records=batch).consume()

            # Count only the records whose batch write has completed.
            total_processed += len(batch)

    return total_processed