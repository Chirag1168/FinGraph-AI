# FinGraph AI

**A graph-grounded banking intelligence platform that turns connected financial data into explainable, API-accessible answers.**

FinGraph AI combines a Neo4j knowledge graph with a controlled LLM workflow. Instead of sending an entire database to a model, the application selects one approved banking retrieval tool, queries Neo4j, and generates an answer strictly from the retrieved records.

> Project status: active MVP. The repository currently supports synthetic banking data ingestion and graph-backed question answering through a FastAPI service.

## What This Project Solves

Traditional banking data is often stored in separate tables or files, which makes relationships difficult to explore:

- Which customer owns an account?
- How did money move through an account?
- Which merchant received a transaction?
- Which loans belong to a customer?
- How can an LLM answer a banking question without inventing data?

FinGraph AI models these entities and relationships as a knowledge graph, then uses the graph as the source of truth for retrieval and answer generation.

## How It Works

```mermaid
flowchart LR
    A[Synthetic JSON datasets] --> B[Prefect ingestion flow]
    B --> C[Load and validate]
    C --> D[Transform into nodes and relationships]
    D --> E[(Neo4j knowledge graph)]

    F[Client / Swagger UI] --> G[FastAPI]
    G --> H[Chat orchestration]
    H --> I[Groq tool selection]
    I --> J[Approved Neo4j retrieval]
    E --> J
    J --> K[Groq answer generation]
    K --> G
```

### Ingestion flow

1. Load customer, account, transaction, merchant, and loan JSON files.
2. Validate required fields, unique IDs, and cross-dataset references.
3. Transform foreign keys into graph relationships.
4. Create nodes first, then create relationships in Neo4j.

### Question-answering flow

1. A user asks a question through `/chat`.
2. Groq selects one of three approved retrieval tools.
3. The application validates the requested ID and executes a parameterized Cypher query.
4. Neo4j returns graph-grounded banking data.
5. Groq creates a natural-language answer using only that retrieved context.

## Architecture

| Layer | Responsibility |
| --- | --- |
| `data/synthetic/` | Example banking datasets used for local development |
| `ingestion/` | Dataset loading, validation, transformation, and batch writes |
| `orchestration/` | Prefect ingestion flow and controlled chat workflow |
| `graph/` | Neo4j connection, entity configuration, schema constraints, and graph writes |
| `retrieval/` | Parameterized Cypher queries for nodes, customer profiles, and transactions |
| `generation/` | Groq API integration for tool selection and answer generation |
| `api/` | FastAPI endpoints and request/response models |
| `scripts/` | Graph setup and connection/ingestion test utilities |
| `docs/` | Graph schema documentation |

The graph uses the following core model:

```mermaid
erDiagram
    CUSTOMER ||--o{ ACCOUNT : OWNS
    CUSTOMER ||--o{ LOAN : HAS_LOAN
    ACCOUNT ||--o{ TRANSACTION : SENT_FROM
    TRANSACTION ||--o| ACCOUNT : RECEIVED_IN
    TRANSACTION ||--o| MERCHANT : PAID_TO
```

For entity properties and relationship details, see [Graph Schema](docs/graph-schema.md).

## What You Can Learn From This Repository

- How to model banking entities and financial flows as a Neo4j knowledge graph
- How to validate and transform relational-style JSON into graph nodes and edges
- How to write parameterized Cypher queries safely
- How to build a repeatable, observable ingestion flow with Prefect
- How to constrain an LLM to approved tools and validated IDs
- How to ground generated answers in Neo4j query results
- How to expose graph retrieval and chat behavior through FastAPI
- How to separate ingestion, graph, retrieval, generation, orchestration, and API concerns

## Technology Used

- **Python 3.12**
- **Neo4j** for the knowledge graph and Cypher queries
- **Prefect** for ingestion orchestration and task logging
- **FastAPI** and **Pydantic** for the REST API
- **Groq API** for tool selection and natural-language answer generation
- **python-dotenv** for environment configuration
- **requests** for Groq HTTP calls
- **pytest**, **Ruff**, and **mypy** for development quality checks

The current MVP does not require a separate vector database or LangChain/LangGraph. Retrieval is graph-based and grounded in Neo4j.

## Quick Start

### 1. Prerequisites

- Python 3.12
- A Neo4j database (local or AuraDB)
- A Groq API key for `/chat`

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install the project and runtime packages

```powershell
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install fastapi uvicorn neo4j python-dotenv requests prefect
```

For development tools:

```powershell
python -m pip install pytest ruff mypy
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```dotenv
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password

GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=openai/gpt-oss-20b
```

`GROQ_MODEL` is optional; the value above is the current default.

### 5. Create graph constraints

```powershell
python scripts/setup_graph_schema.py
```

### 6. Ingest the synthetic datasets

```powershell
python -m fingraph_ai.orchestration.banking_ingestion
```

This loads `data/synthetic/`, validates it, transforms it, and writes nodes and relationships to Neo4j.

### 7. Run the API

```powershell
uvicorn fingraph_ai.api.main:app --reload
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

Example chat request:

```powershell
curl -X POST "http://127.0.0.1:8000/chat" `
  -H "Content-Type: application/json" `
  -d '{\"question\":\"What accounts belong to FG-CUST-101?\"}'
```

The question must contain a supported customer or account ID, such as `FG-CUST-101` or `FG-ACC-101`.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Basic service status |
| `GET` | `/health` | Verify the Neo4j connection |
| `POST` | `/graph/node` | Retrieve a node by entity type and ID |
| `POST` | `/graph/customer` | Retrieve a customer, accounts, and loans |
| `POST` | `/graph/account/transactions` | Retrieve account transaction history |
| `POST` | `/chat` | Ask a graph-grounded banking question |

## Development Checks

```powershell
pytest
ruff check .
mypy src
```

The repository also includes focused scripts under `scripts/` for Neo4j connectivity, schema setup, node and relationship creation, validation, and ingestion behavior.

## Repository Structure

```text
FinGraph-AI/
├── data/synthetic/          # Example banking datasets
├── docs/                    # Graph schema documentation
├── scripts/                 # Setup and test utilities
├── src/fingraph_ai/
│   ├── api/                 # FastAPI application
│   ├── generation/          # Groq integration
│   ├── graph/               # Neo4j connection and graph model
│   ├── ingestion/           # Load, validate, transform, and batch writes
│   ├── orchestration/       # Prefect ingestion and chat workflow
│   └── retrieval/           # Cypher-backed retrieval queries
├── tests/                   # Automated tests
└── pyproject.toml           # Project metadata and tool configuration
```

## Current Limitations

- The MVP supports one approved retrieval tool per question.
- The chat workflow requires a customer or account ID in the user's question.
- The included datasets are synthetic and intended for learning and demonstration.
- The project currently uses Groq's chat-completions API; no vector search is implemented.

## License

MIT
