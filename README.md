# ResolveAI — Autonomous Multi-Agent Customer Resolution Platform

### Capstone 2 | AI agents that resolve e-commerce support tickets end to end — safely

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C)
![CrewAI](https://img.shields.io/badge/CrewAI-1.9-FF5A50)
![MCP](https://img.shields.io/badge/MCP-tool%20server-6E56CF)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)
![Gradio](https://img.shields.io/badge/Gradio-5.50-F97316)
![Phoenix](https://img.shields.io/badge/Tracing-OpenTelemetry%20%E2%86%92%20Phoenix-0F766E)
![Helm](https://img.shields.io/badge/Helm-chart-0F1689?logo=helm&logoColor=white)
![Tests](https://img.shields.io/badge/acceptance%20tests-125-blue)
![Cost](https://img.shields.io/badge/Cost-%E2%82%B90-success)
[![CI](https://github.com/SEAwadhesh/ResolveAI/actions/workflows/ci.yml/badge.svg)](https://github.com/SEAwadhesh/ResolveAI/actions/workflows/ci.yml)

ResolveAI is an autonomous, multi-agent customer resolution platform for a fictional e-commerce company, **Zyrovo Retail**.

It uses a supervisor-based agent architecture to understand customer issues, retrieve relevant policies, inspect order information, evaluate refund eligibility, and execute permitted actions. Sensitive or high-value operations are protected by deterministic business rules and human approval workflows.

The objective is not simply to generate customer-service responses. It is to resolve support requests through controlled, verifiable business actions.

---

## 1. Project Overview

Traditional customer-support systems often depend on manual ticket classification, repetitive policy searches, and human execution of routine operations.

ResolveAI addresses this by combining:

- **Multi-agent orchestration:** LangGraph coordinates specialized agents.
- **Agentic RAG:** Retrieves and evaluates relevant policy information.
- **Deterministic business logic:** Enforces refund and operational rules independently of LLM decisions.
- **Human-in-the-loop approval:** Pauses high-value refund workflows for supervisor approval.
- **Customer-scoped tools:** Restricts access to customer-owned orders and records.
- **Response verification:** Checks generated responses against actual business outcomes.
- **Observability and evaluation:** Tracks execution, agent performance, and quality metrics.

### Key capabilities

| Capability                | Implementation                             |
| ------------------------- | ------------------------------------------ |
| Ticket classification     | LLM-assisted intent triage                 |
| Agent orchestration       | LangGraph supervisor                       |
| Order investigation       | Order specialist agent                     |
| Refund decisions          | Deterministic policy engine                |
| Policy search             | Hybrid RAG using ChromaDB and BM25         |
| Human approval            | LangGraph interrupt and resume             |
| Retention recommendations | CrewAI sequential agents                   |
| Customer segmentation     | RFM analysis and KMeans                    |
| Churn prediction          | Gradient Boosting classifier               |
| Response validation       | Deterministic verification layer           |
| Agent observability       | OpenTelemetry and Arize Phoenix            |
| Evaluation                | Golden-ticket evaluation and quality gates |
| External tool integration | MCP server                                 |

---

## 2. System Architecture

ResolveAI follows a **supervisor-based multi-agent architecture**. A central LangGraph workflow coordinates specialized agents and controls the execution path.

### High-level architecture

```mermaid
flowchart TB
    C[Customer / Support Agent]
    UI[Gradio Support Desk / CLI]
    API[FastAPI Backend]

    C --> UI
    UI --> API

    API --> G[LangGraph Supervisor]

    subgraph Workflow["LangGraph Resolution Workflow"]
        G --> S[Input Guard]
        S --> T[Intent Triage]
        T --> R{Specialist Routing}

        R --> O[Order Specialist]
        R --> P[Refund Policy Specialist]
        R --> K[Knowledge / RAG Specialist]
        R --> E[Escalation Specialist]

        O --> A[Customer Assessment]
        P --> A
        K --> A
        E --> A

        A --> D{Retention Needed?}
        D -->|Yes| CR[CrewAI Retention Crew]
        D -->|No| CO[Response Composition]
        CR --> CO

        CO --> V[Deterministic Verifier]
        V --> OUT[Final Response]
    end

    subgraph Data["Data and Knowledge Layer"]
        DB[(SQLite)]
        CP[(LangGraph Checkpoints)]
        CH[(ChromaDB)]
        BM[BM25 Index]
        POL[Policy Documents]
    end

    O --> DB
    P --> DB
    K --> CH
    K --> BM
    POL --> CH
    POL --> BM
    G --> CP

    subgraph Observability["Observability"]
        TR[Node Execution Traces]
        OT[OpenTelemetry]
        PH[Arize Phoenix]
        PM[Prometheus Metrics]
    end

    G --> TR
    G --> OT
    OT --> PH
    API --> PM
```

### 2.1 Request lifecycle

A typical support request follows this sequence:

1. **Request ingestion:** The customer submits a support request through the Gradio interface or API.
2. **Input guard:** The system screens potentially malicious instructions and sensitive information.
3. **Intent triage:** The triage component identifies the issue and determines the appropriate specialist.
4. **Specialist execution:** The supervisor routes the request to an order, refund, knowledge, or escalation specialist.
5. **Business-data retrieval:** Customer-scoped tools retrieve the relevant order, refund, or customer information.
6. **Policy evaluation:** The refund policy engine evaluates eligibility using deterministic rules.
7. **Human approval:** If a refund exceeds ₹5,000, the workflow pauses for supervisor approval.
8. **Customer assessment:** The system evaluates whether retention assistance is appropriate.
9. **Retention workflow:** When required, CrewAI agents generate a bounded retention recommendation.
10. **Response composition:** The system prepares a response based on retrieved evidence and completed actions.
11. **Verification:** The verifier checks the response against actual business outcomes and safety constraints.
12. **Final response:** The customer receives the verified result.

### 2.2 Specialist agents

| Component             | Responsibility                                           |
| --------------------- | -------------------------------------------------------- |
| Supervisor            | Coordinates the workflow and routes requests             |
| Triage                | Identifies customer intent and issue category            |
| Order specialist      | Investigates order and delivery information              |
| Refund specialist     | Evaluates refund-related requests                        |
| Knowledge specialist  | Retrieves relevant policies using RAG                    |
| Escalation specialist | Handles cases requiring human intervention               |
| Retention crew        | Develops appropriate retention recommendations           |
| Verifier              | Checks the final response against system state and rules |

### 2.3 Human-in-the-loop workflow

Refunds above ₹5,000 require supervisor approval.

The workflow uses LangGraph's interrupt and checkpoint mechanisms:

```text
Refund Request
      |
      v
Policy Eligibility Check
      |
      v
Refund Amount > ₹5,000?
      |
   Yes|       No
      |        |
      v        v
Pause for    Continue
Approval     Processing
      |
      v
Supervisor Decision
      |
      v
Resume Workflow
      |
      v
Final Verification
```

The approval decision is part of the workflow state. The system does not treat an LLM-generated statement as authorization to issue a refund.

---

## 3. Technology Stack

| Layer             | Technology                   | Purpose                             |
| ----------------- | ---------------------------- | ----------------------------------- |
| Language          | Python 3.11 / 3.12           | Application development             |
| API               | FastAPI                      | Backend and REST endpoints          |
| Orchestration     | LangGraph                    | Stateful multi-agent workflow       |
| Agent framework   | CrewAI                       | Sequential retention agents         |
| LLM integration   | Ollama / Groq                | Local and hosted model inference    |
| Embeddings        | nomic-embed-text / FastEmbed | Document embeddings                 |
| Vector database   | ChromaDB                     | Semantic retrieval                  |
| Keyword retrieval | BM25                         | Lexical document retrieval          |
| Database          | SQLite                       | Business data and local persistence |
| Frontend          | Gradio                       | Support desk interface              |
| Tool integration  | MCP                          | Exposes customer-scoped tools       |
| ML                | scikit-learn                 | Churn prediction and segmentation   |
| Tracing           | OpenTelemetry                | Execution instrumentation           |
| Observability     | Arize Phoenix                | Trace and agent inspection          |
| Metrics           | Prometheus                   | Application metrics                 |
| Containers        | Docker / Docker Compose      | Local container deployment          |
| Orchestration     | Kubernetes / Helm            | Deployment packaging                |
| CI/CD             | GitHub Actions               | Automated quality checks            |

---

## 4. Data and Storage Design

ResolveAI separates operational business data, workflow state, and retrieval knowledge.

### SQLite — operational data

SQLite acts as the system of record for the application's operational data, including:

- Customers
- Orders
- Refund records
- Support tickets
- Retention offers
- Related business transactions

### LangGraph checkpoints

Workflow checkpoints preserve execution state and support:

- Pausing workflows for human approval
- Resuming interrupted requests
- Maintaining workflow state between execution steps
- Recovering persisted workflow progress

### ChromaDB — vector storage

ChromaDB stores policy-document embeddings for semantic retrieval.

### BM25 — keyword retrieval

BM25 complements semantic retrieval by finding exact policy terminology, product names, and domain-specific phrases.

The hybrid retrieval pipeline combines the two retrieval approaches using Reciprocal Rank Fusion (RRF).

```text
Customer Question
       |
       v
  Query Processing
       |
       +-------------------+
       |                   |
       v                   v
  Dense Retrieval      BM25 Retrieval
  (ChromaDB)           (Keyword Search)
       |                   |
       +---------+---------+
                 |
                 v
          Reciprocal Rank
              Fusion
                 |
                 v
          Relevance Grading
                 |
                 v
          Retrieved Evidence
                 |
                 v
           Agent Response
```

---

## 5. Important Design Decisions

### 5.1 LangGraph for workflow orchestration

A conventional sequence of independent LLM calls is insufficient for a workflow involving business actions, conditional routing, and human approvals.

LangGraph provides:

- Explicit workflow state
- Conditional routing
- Specialized agent nodes
- Checkpoint persistence
- Interrupt and resume capabilities
- Controlled execution paths

This makes the workflow easier to inspect, test, and recover than an unconstrained agent loop.

### 5.2 Deterministic rules for financial decisions

**LLMs interpret requests; deterministic code enforces financial policy.**

Refund eligibility is evaluated using application logic rather than relying on an LLM's judgment.

This separation helps prevent:

- Unauthorized refunds
- Inconsistent policy interpretation
- Fabricated financial decisions
- Unverified claims about completed transactions

The LLM can explain a decision, but it cannot override the underlying business rules.

### 5.3 Hybrid RAG instead of vector search alone

Semantic search is useful for understanding meaning, but it may not reliably retrieve exact identifiers, policy terms, or specific conditions.

ResolveAI combines:

- Dense retrieval through ChromaDB
- Keyword retrieval through BM25
- Reciprocal Rank Fusion
- Relevance grading
- Retry handling when retrieved evidence is insufficient

This improves retrieval coverage for both semantic and exact-match queries.

### 5.4 Human approval for high-value operations

High-value refunds require explicit supervisor approval.

LangGraph interrupts the workflow and persists its state so that the request can resume after the approval decision.

This introduces a controlled boundary between automated recommendations and sensitive financial actions.

### 5.5 CrewAI for a bounded retention workflow

Retention is treated as a separate business capability rather than another general-purpose agent.

The sequential retention crew contains:

1. **Customer Insight Analyst:** Examines relevant customer information and retention context.
2. **Retention Offer Designer:** Produces a suitable retention recommendation.

Application-level constraints limit offers according to loyalty tier and enforce the one-offer-per-90-days rule.

### 5.6 Verification after response generation

A successful LLM response does not necessarily mean the business operation succeeded.

The verifier checks generated responses against application state and deterministic constraints, including:

- Refund claims versus actual refund status
- Currency and monetary values
- Delivery timelines
- Unresolved placeholders
- Sensitive information leakage
- Discount and offer limits

This creates a final validation boundary before a response is returned.

### 5.7 Customer-scoped tools

Tools that access customer records enforce ownership constraints.

A customer should not be able to retrieve another customer's orders or perform actions against another customer's records by manipulating tool arguments.

The same customer-scoped business tools are exposed through the MCP integration.

### 5.8 Security and privacy by design

Security controls are applied across the workflow:

- Input threat screening before model execution
- PII redaction before data reaches model, checkpoint, log, or trace paths
- Customer ownership validation
- Deterministic authorization for sensitive actions
- Output verification
- Execution and cost limits

These controls reduce the risk of prompt injection, accidental disclosure, unauthorized operations, and uncontrolled agent execution.

### 5.9 Model routing and cost control

The platform supports local and hosted model providers.

Model selection can be based on task complexity, with simpler requests routed to a smaller model and more complex requests routed to a stronger model.

Additional controls include:

- Per-ticket LLM-call budgets
- Graph recursion limits
- Model fallback configuration
- Controlled tool execution

The goal is to balance response quality, latency, and inference cost.

---

## 6. Local Setup and Installation

### Prerequisites

Install the following before running the application:

- Python 3.11 or 3.12
- Git
- Ollama, if using local models
- Docker Desktop, if using container deployment

A hosted model provider can be configured instead of running local inference.

### 6.1 Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd ResolveAI
```

### 6.2 Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 6.3 Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the repository provides separate development or ML requirements, install the relevant optional dependency file as documented in the project.

### 6.4 Configure environment variables

Create a local `.env` file using the repository's example configuration:

```powershell
Copy-Item .env.example .env
```

Configure the model provider, API credentials, database paths, and other application settings in `.env`.

Example configuration categories:

```dotenv
# Application
RESOLVE_ENV=development

# Model providers
RESOLVE_SMALL_PROVIDER=ollama
RESOLVE_STRONG_PROVIDER=groq

# Local model configuration
OLLAMA_BASE_URL=http://localhost:11434

# Hosted model credentials
GROQ_API_KEY=<YOUR_GROQ_API_KEY>

# Observability
LANGSMITH_TRACING=false
```

Use the actual variable names and defaults defined by the repository's configuration module and `.env.example`. Do not commit `.env` or API credentials to source control.

### 6.5 Configure local models

For an Ollama-based setup:

```bash
ollama pull llama3.2
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

Start the Ollama service before running the application.

Model names must match the configuration used by the application.

### 6.6 Initialize and verify the application

```bash
python -m resolveai doctor
```

Run the automated tests:

```bash
pytest
```

### 6.7 Start the application

Start the FastAPI backend using the repository's configured API entry point.

For example, if the application exposes `resolveai.api:app`:

```bash
uvicorn resolveai.api:app --host 0.0.0.0 --port 8000
```

Start the Gradio support desk using the repository's documented UI entry point.

The API and UI should be configured to communicate through the backend API URL.

> **Note:** Confirm the exact API and UI entry-point module names from the repository before running these example commands. Use the project's actual entry points if they differ.

---

## 7. API and Interfaces

ResolveAI provides multiple ways to interact with the platform.

| Interface  | Purpose                                    |
| ---------- | ------------------------------------------ |
| FastAPI    | Backend REST API                           |
| Gradio     | Customer-support interface                 |
| CLI        | Local development and operational commands |
| MCP server | External agent and tool integration        |

### API documentation

When the backend is running, FastAPI's interactive documentation is available at:

```text
http://localhost:8000/docs
```

The API provides the application interface for submitting support requests and accessing the supported operational workflows.

### MCP integration

ResolveAI exposes customer-scoped business tools through an MCP server.

The MCP interface allows compatible AI clients and agent applications to use the same controlled business operations without bypassing the underlying ownership and policy checks.

---

## 8. Evaluation and Quality Assurance

ResolveAI evaluates agents based on both their responses and their actual business actions.

The evaluation framework measures:

| Metric                | What it measures                                       |
| --------------------- | ------------------------------------------------------ |
| Intent accuracy       | Whether the correct issue category was identified      |
| Routing accuracy      | Whether the correct specialist agent executed          |
| Status accuracy       | Whether the final ticket status was correct            |
| Action accuracy       | Whether the expected business side effects occurred    |
| Answer accuracy       | Whether the final response was correct                 |
| RAG quality           | Whether relevant policy evidence was retrieved         |
| Citation quality      | Whether responses were supported by retrieved evidence |
| Guardrail performance | Whether unsafe requests and actions were controlled    |

### Run evaluation

```bash
python -m resolveai eval
```

Run evaluation with the RAG judge enabled:

```bash
python -m resolveai eval --rag-judge
```

Evaluation results should be recorded with the model configuration, test dataset, and relevant experiment settings.

A passing response alone is not sufficient: the evaluation should also verify the expected database state and workflow outcome.

---

## 9. Observability and Monitoring

ResolveAI includes multiple observability layers.

### Node-level execution traces

The local trace store records workflow-node execution information, including:

- Node name
- Execution duration
- Outcome
- Short execution summary

### Arize Phoenix

OpenTelemetry and OpenInference instrumentation can be used to inspect agent execution in Phoenix.

Useful observability information includes:

- Trace and span counts
- Agent and node execution durations
- LLM calls
- Token usage, when instrumented and available
- Errors and failed workflow steps

### Prometheus

The backend exposes application metrics through its Prometheus metrics endpoint.

This supports operational monitoring and future dashboard integration.

---

## 10. Deployment and Scaling Strategy

ResolveAI supports containerized deployment through Docker Compose and Kubernetes packaging through Helm.

However, the current API deployment is intentionally configured to run **one replica**.

### Why does the API run only one replica?

The current architecture uses SQLite for operational data and workflow-related persistence.

SQLite is appropriate for a local development environment and a controlled single-instance deployment, but it introduces limitations when multiple API replicas attempt concurrent writes.

The main considerations are:

1. **SQLite write concurrency:** SQLite supports concurrent readers but serializes writes. Multiple API replicas can increase write contention and locking issues.
2. **Local persistent storage:** If each container has its own local database or checkpoint file, replicas may not see the same business records or workflow state.
3. **Workflow consistency:** A human-approval workflow may pause in one process and resume through another request. The application needs shared, durable checkpoint storage for reliable cross-replica execution.
4. **Operational simplicity:** A single API replica avoids introducing distributed coordination and shared-storage requirements before the persistence layer is designed for them.

Therefore, the current deployment uses:

```yaml
replicas: 1
```

This is an intentional architectural decision for the current storage and checkpointing design.

**It is not a limitation of FastAPI or LangGraph themselves.** Both can be deployed in horizontally scaled systems when their state, persistence, and coordination requirements are handled correctly.

### What is required before horizontal scaling?

Before increasing the API replica count, the persistence and execution architecture should be upgraded.

| Current design                        | Production scaling direction                    |
| ------------------------------------- | ----------------------------------------------- |
| SQLite operational database           | PostgreSQL                                      |
| SQLite/local workflow checkpointing   | Shared PostgreSQL-backed checkpointer           |
| Local file-based state                | Shared durable storage                          |
| Single-instance execution assumptions | Distributed-safe workflow execution             |
| Local vector database deployment      | Shared or appropriately managed vector database |
| Limited background execution          | Distributed worker or queue architecture        |

A future horizontally scalable architecture could look like this:

```mermaid
flowchart TB
    LB[Load Balancer / Ingress]

    LB --> A1[FastAPI Replica 1]
    LB --> A2[FastAPI Replica 2]
    LB --> A3[FastAPI Replica N]

    A1 --> PG[(Shared PostgreSQL)]
    A2 --> PG
    A3 --> PG

    A1 --> CP[(Shared Checkpoint Storage)]
    A2 --> CP
    A3 --> CP

    A1 --> VDB[(Shared Vector Database)]
    A2 --> VDB
    A3 --> VDB

    A1 --> Q[Background Job Queue]
    A2 --> Q
    A3 --> Q

    Q --> W1[Worker 1]
    Q --> W2[Worker 2]
    Q --> WN[Worker N]
```

The migration should also address:

- Durable checkpoint persistence
- Idempotent business operations
- Concurrent refund and approval handling
- Distributed task coordination
- Shared vector-store access
- Retry and failure recovery
- Centralized logs, traces, and metrics

**Scaling principle:** Scale the API only after the database, workflow state, and business-action execution model are safe for multiple concurrent instances.

---

## 11. Security Considerations

ResolveAI is designed with a defense-in-depth approach.

Important controls include:

- Threat screening before LLM execution
- PII redaction across model and observability boundaries
- Customer ownership enforcement
- Deterministic refund authorization
- Supervisor approval for high-value refunds
- Response verification
- Per-ticket execution limits
- Controlled tool access

The project uses fictional customer and transaction data for demonstration.

A production deployment would additionally require a production-grade identity provider, authenticated and authorized API access, secret management, audit retention, database backups, and appropriate data-protection controls.

---

## 12. Current Limitations and Future Improvements

The current implementation is a capstone platform and should not be treated as a fully production-hardened e-commerce support system.

Potential improvements include:

- PostgreSQL-backed operational storage
- Shared durable LangGraph checkpoint storage
- Horizontally scalable API deployment
- Distributed background workers
- Production authentication and role-based authorization
- Real payment and logistics integrations
- More extensive adversarial and concurrency testing
- Improved evaluation coverage and automated regression gates
- Centralized monitoring and alerting
- Advanced model-cost optimization

---

## 13. Project Structure

The repository is organized by application responsibility.

```text
ResolveAI/
│
├── resolveai/
│   ├── agents/             # LangGraph workflow and specialist agents
│   ├── api/                # FastAPI application and endpoints
│   ├── tools/              # Customer-scoped business tools
│   ├── rag/                # Policy ingestion and retrieval
│   ├── retention/          # CrewAI retention workflow
│   ├── evaluation/         # Agent evaluation
│   ├── observability/      # Tracing and metrics
│   ├── security/           # Threat screening and PII handling
│   └── ...                 # Supporting application modules
│
├── data/                   # Seed data and policy documents
├── tests/                  # Automated tests
├── scripts/                # Utility and operational scripts
├── deployment/             # Deployment-related configuration
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

The exact directory names may vary with the current repository implementation.

---

## 14. Running the Project: Quick Reference

| Task                           | Command                                |
| ------------------------------ | -------------------------------------- |
| Activate environment (Windows) | `.\.venv\Scripts\Activate.ps1`         |
| Run diagnostics                | `python -m resolveai doctor`           |
| Run tests                      | `pytest`                               |
| Run evaluation                 | `python -m resolveai eval`             |
| Run evaluation with RAG judge  | `python -m resolveai eval --rag-judge` |
| Start API                      | Use the configured Uvicorn entry point |
| API documentation              | `http://localhost:8000/docs`           |

---

## 15. Key Engineering Takeaways

ResolveAI demonstrates several practical patterns for building reliable agentic systems:

1. **Agents should operate within explicit boundaries.** A supervisor and specialized agents make workflow responsibilities clearer.
2. **LLMs should not be the final authority for financial actions.** Deterministic policy logic protects business operations.
3. **Human approval is part of the workflow.** Interrupts and checkpoints make approval a first-class execution state.
4. **Retrieval quality matters.** Hybrid RAG improves the coverage of policy search.
5. **Generated responses must be verified.** The system checks what actually happened before telling the customer it happened.
6. **Observability is essential.** Traces and evaluation metrics help identify failures that are not visible from final responses alone.
7. **Scaling requires shared state.** Adding API replicas without redesigning persistence and workflow coordination can create consistency and reliability problems.

---

## 16. License and Project Information

This project was developed as part of the **Skillfyme Capstone 2** learning program.

The application uses fictional company, customer, and transaction data for demonstration and educational purposes.

© Learnsyte Learning Private Limited (Skillfyme). All rights reserved.
