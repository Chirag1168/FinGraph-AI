
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from fingraph_ai.graph.connection import get_neo4j_driver
from fingraph_ai.retrieval import (
    get_node_by_id,
    get_customer_profile,
    get_account_transactions,
)
from fingraph_ai.orchestration.chat import process_question
app = FastAPI(
    title="FinGraph AI",
    description="Banking Graph Intelligence API",
    version="0.1.0",
)

class ChatRequest(BaseModel):
    question: str

class NodeRequest(BaseModel):
    entity_type: str
    node_id: str


class CustomerRequest(BaseModel):
    customer_id: str


class AccountRequest(BaseModel):
    account_id: str


@app.get("/")
def home():
    return {
        "message": "Welcome to FinGraph AI",
        "status": "running",
    }


@app.get("/health")
def health():
    driver = get_neo4j_driver()
    try:
        driver.verify_connectivity()
        return {"status": "healthy", "database": "connected"}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        ) from exc
    finally:
        driver.close()


@app.post("/graph/node")
def retrieve_node(request: NodeRequest):
    driver = get_neo4j_driver()
    try:
        result = get_node_by_id(
            driver,
            request.entity_type,
            request.node_id,
        )
        if result is None:
            raise HTTPException(status_code=404, detail="Node not found")
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        driver.close()


@app.post("/graph/customer")
def retrieve_customer(request: CustomerRequest):
    driver = get_neo4j_driver()
    try:
        result = get_customer_profile(driver, request.customer_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Customer not found")
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        driver.close()


@app.post("/graph/account/transactions")
def retrieve_transactions(request: AccountRequest):
    driver = get_neo4j_driver()
    try:
        result = get_account_transactions(driver, request.account_id)
        return {"account_id": request.account_id, "transactions": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        driver.close()


@app.post("/chat")
def chat(request: ChatRequest):
    driver = get_neo4j_driver()

    try:
        result = process_question(
            driver,
            request.question,
        )
        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    finally:
        driver.close()

