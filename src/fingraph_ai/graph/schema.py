
from neo4j import Driver


CONSTRAINTS = [
    """
    CREATE CONSTRAINT customer_id_unique IF NOT EXISTS
    FOR (c:Customer)
    REQUIRE c.customer_id IS UNIQUE
    """,
    """
    CREATE CONSTRAINT account_id_unique IF NOT EXISTS
    FOR (a:Account)
    REQUIRE a.account_id IS UNIQUE
    """,
    """
    CREATE CONSTRAINT transaction_id_unique IF NOT EXISTS
    FOR (t:Transaction)
    REQUIRE t.transaction_id IS UNIQUE
    """,
    """
    CREATE CONSTRAINT merchant_id_unique IF NOT EXISTS
    FOR (m:Merchant)
    REQUIRE m.merchant_id IS UNIQUE
    """,
    """
    CREATE CONSTRAINT loan_id_unique IF NOT EXISTS
    FOR (l:Loan)
    REQUIRE l.loan_id IS UNIQUE
    """,
]


def create_constraints(driver: Driver) -> None:
    """Create uniqueness constraints for banking graph entities."""

    with driver.session() as session:
        for constraint in CONSTRAINTS:
            session.run(constraint)

    print("Graph constraints created successfully.")
