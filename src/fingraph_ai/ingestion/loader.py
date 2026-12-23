import json
from pathlib import Path
from typing import Any


DATASET_FILES = {
    "customers": "customers.json",
    "accounts": "accounts.json",
    "transactions": "transactions.json",
    "merchants": "merchants.json",
    "loans": "loans.json",
}


def load_banking_datasets(
    data_dir: str | Path,
) -> dict[str, list[dict[str, Any]]]:
    """
    Load the five synthetic banking datasets from a directory.

    Each file must contain a JSON array whose items are dictionaries.

    Raises:
        FileNotFoundError: If a required dataset file does not exist.
        json.JSONDecodeError: If a dataset file contains invalid JSON.
        ValueError: If a dataset root is not a list or an item is not a dictionary.
    """
    directory = Path(data_dir)
    datasets: dict[str, list[dict[str, Any]]] = {}

    for dataset_name, filename in DATASET_FILES.items():
        file_path = directory / filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Required dataset file not found: {file_path}"
            )

        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {file_path}, "
                f"but found {type(data).__name__}."
            )

        for index, item in enumerate(data):
            if not isinstance(item, dict):
                raise ValueError(
                    f"Expected an object at index {index} in {file_path}, "
                    f"but found {type(item).__name__}."
                )

        datasets[dataset_name] = data

    return datasets