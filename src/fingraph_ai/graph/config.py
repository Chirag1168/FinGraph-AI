ENTITY_CONFIG = {
    "customer": {
        "label": "Customer",
        "id_property": "customer_id",
        "allowed_properties": {
            "customer_id",
            "name",
            "date_of_birth",
            "risk_category",
            "created_at",
        },
    },
    "account": {
        "label": "Account",
        "id_property": "account_id",
        "allowed_properties": {
            "account_id",
            "account_type",
            "currency",
            "status",
            "balance",
        },
    },
    "transaction": {
        "label": "Transaction",
        "id_property": "transaction_id",
        "allowed_properties": {
            "transaction_id",
            "amount",
            "currency",
            "timestamp",
            "transaction_type",
            "status",
        },
    },
    "merchant": {
        "label": "Merchant",
        "id_property": "merchant_id",
        "allowed_properties": {
            "merchant_id",
            "name",
            "category",
            "location",
        },
    },
    "loan": {
        "label": "Loan",
        "id_property": "loan_id",
        "allowed_properties": {
            "loan_id",
            "loan_type",
            "principal_amount",
            "currency",
            "interest_rate",
            "status",
        },
    },
}