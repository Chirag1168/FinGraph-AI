
from typing import Any


DATASET_ID_FIELDS = {
    "customers": "customer_id",
    "accounts": "account_id",
    "transactions": "transaction_id",
    "merchants": "merchant_id",
    "loans": "loan_id",
}

REQUIRED_FIELDS = {
    "customers": {
        "customer_id", "name", "date_of_birth",
        "risk_category", "created_at",
    },
    "accounts": {
        "account_id", "account_type", "currency",
        "status", "balance", "customer_id",
    },
    "transactions": {
        "transaction_id", "amount", "currency",
        "timestamp", "transaction_type", "status",
        "account_id", "merchant_id",
    },
    "merchants": {
        "merchant_id", "name", "category", "location",
    },
    "loans": {
        "loan_id", "loan_type", "principal_amount",
        "currency", "interest_rate", "status", "customer_id",
    },
}


def validate_banking_datasets(
    datasets: dict[str, list[dict[str, Any]]],
) -> None:
    """
    Validate banking datasets before graph ingestion.

    Checks required fields, unique IDs, basic data types,
    and foreign-key references across datasets.

    Raises:
        ValueError: If any validation rule fails.
    """

    # 1. Check required datasets
    missing_datasets = set(REQUIRED_FIELDS) - set(datasets)

    if missing_datasets:
        raise ValueError(
            f"Missing datasets: {sorted(missing_datasets)}"
        )

    # 2. Validate required fields and unique IDs
    dataset_ids: dict[str, set[str]] = {}

    for dataset_name, id_field in DATASET_ID_FIELDS.items():
        records = datasets[dataset_name]
        seen_ids = set()

        for index, record in enumerate(records):
            missing_fields = REQUIRED_FIELDS[dataset_name] - set(record)

            if missing_fields:
                raise ValueError(
                    f"{dataset_name} record {index} is missing fields: "
                    f"{sorted(missing_fields)}"
                )

            record_id = record.get(id_field)

            if not isinstance(record_id, str) or not record_id.strip():
                raise ValueError(
                    f"Invalid {id_field} in {dataset_name} record {index}."
                )

            if record_id in seen_ids:
                raise ValueError(
                    f"Duplicate {id_field}: {record_id}"
                )

            seen_ids.add(record_id)

        dataset_ids[dataset_name] = seen_ids

    # 3. Validate account -> customer references
    for index, account in enumerate(datasets["accounts"]):
        if account["customer_id"] not in dataset_ids["customers"]:
            raise ValueError(
                f"Account record {index} references unknown customer: "
                f"{account['customer_id']}"
            )

    # 4. Validate transaction -> account and merchant references
    for index, transaction in enumerate(datasets["transactions"]):
        if transaction["account_id"] not in dataset_ids["accounts"]:
            raise ValueError(
                f"Transaction record {index} references unknown account: "
                f"{transaction['account_id']}"
            )

        if transaction["merchant_id"] not in dataset_ids["merchants"]:
            raise ValueError(
                f"Transaction record {index} references unknown merchant: "
                f"{transaction['merchant_id']}"
            )

    # 5. Validate loan -> customer references
    for index, loan in enumerate(datasets["loans"]):
        if loan["customer_id"] not in dataset_ids["customers"]:
            raise ValueError(
                f"Loan record {index} references unknown customer: "
                f"{loan['customer_id']}"
            )
