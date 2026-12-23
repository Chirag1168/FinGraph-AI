
from pathlib import Path
from typing import Any

from neo4j import Driver
from prefect import flow, get_run_logger, task
from prefect.cache_policies import NO_CACHE

from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.ingestion.batch import create_nodes_batch
from fingraph_ai.ingestion.loader import load_banking_datasets
from fingraph_ai.ingestion.relationships_batch import (
    create_relationships_batch,
)
from fingraph_ai.ingestion.transformer import transform_banking_datasets
from fingraph_ai.ingestion.validator import validate_banking_datasets


@task(name="Load banking datasets")
def load_datasets_task(
    data_dir: str | Path,
) -> dict[str, list[dict[str, Any]]]:

    logger = get_run_logger()

    datasets = load_banking_datasets(data_dir)

    for name, records in datasets.items():
        logger.info(f"Loaded {len(records)} {name} records")

    return datasets


@task(name="Validate banking datasets")
def validate_datasets_task(
    datasets: dict[str, list[dict[str, Any]]],
) -> dict[str, list[dict[str, Any]]]:

    logger = get_run_logger()

    validate_banking_datasets(datasets)

    logger.info("All banking datasets validated successfully")

    return datasets


@task(name="Transform banking datasets")
def transform_datasets_task(
    datasets: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:

    logger = get_run_logger()

    transformed = transform_banking_datasets(datasets)

    for entity_type, records in transformed["nodes"].items():
        logger.info(
            f"Prepared {len(records)} {entity_type} nodes"
        )

    for relationship_name, relationship in transformed[
        "relationships"
    ].items():
        logger.info(
            f"Prepared {len(relationship['records'])} "
            f"{relationship_name} relationships"
        )

    return transformed


@task(name="Insert banking nodes", cache_policy=NO_CACHE)
def insert_nodes_task(
    driver: Driver,
    nodes: dict[str, list[dict[str, Any]]],
    batch_size: int = 500,
) -> int:

    logger = get_run_logger()
    total_inserted = 0

    for entity_type, records in nodes.items():

        inserted = create_nodes_batch(
            driver=driver,
            entity_type=entity_type,
            records=records,
            batch_size=batch_size,
        )

        total_inserted += inserted

        logger.info(
            f"Inserted {inserted} {entity_type} nodes"
        )

    logger.info(
        f"Total nodes inserted: {total_inserted}"
    )

    return total_inserted


@task(name="Insert banking relationships", cache_policy=NO_CACHE)
def insert_relationships_task(
    driver: Driver,
    relationships: dict[str, dict[str, Any]],
) -> int:

    logger = get_run_logger()
    total_inserted = 0

    for relationship_name, relationship in relationships.items():

        inserted = create_relationships_batch(
            driver=driver,
            source_type=relationship["source_type"],
            relationship_type=relationship["relationship_type"],
            target_type=relationship["target_type"],
            records=relationship["records"],
        )

        total_inserted += inserted

        logger.info(
            f"Inserted {inserted} {relationship_name} relationships"
        )

    logger.info(
        f"Total relationships inserted: {total_inserted}"
    )

    return total_inserted


@flow(name="banking-ingestion-flow")
def banking_ingestion_flow(
    data_dir: str | Path = Path("data/synthetic"),
    batch_size: int = 500,
) -> None:

    logger = get_run_logger()

    logger.info("Starting FinGraph AI banking ingestion")

    # Step 1: Load datasets
    datasets = load_datasets_task(data_dir)

    # Step 2: Validate datasets
    validated_datasets = validate_datasets_task(datasets)

    # Step 3: Transform datasets
    transformed = transform_datasets_task(validated_datasets)

    # Step 4: Connect to Neo4j
    driver = get_neo4j_driver()

    try:
        driver.verify_connectivity()
        logger.info("Successfully connected to Neo4j AuraDB")

        # Step 5: Insert nodes first
        total_nodes = insert_nodes_task(
            driver=driver,
            nodes=transformed["nodes"],
            batch_size=batch_size,
        )

        # Step 6: Insert relationships after nodes
        total_relationships = insert_relationships_task(
            driver=driver,
            relationships=transformed["relationships"],
        )

        logger.info("Banking ingestion completed successfully")
        logger.info(f"Total nodes: {total_nodes}")
        logger.info(f"Total relationships: {total_relationships}")

    finally:
        driver.close()
        logger.info("Neo4j driver connection closed")


if __name__ == "__main__":
    banking_ingestion_flow()
