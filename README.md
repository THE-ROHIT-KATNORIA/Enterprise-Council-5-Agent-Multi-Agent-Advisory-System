# 🏛️ Enterprise Council: 5-Agent Multi-Agent Advisory System
### *Bridging Enterprise Knowledge (LlamaIndex PGVector RAG) with Live Web Intelligence (CrewAI)*

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CrewAI](https://img.shields.io/badge/CrewAI-1.15.21-orange.svg)](https://crewai.com)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-Core%200.14-purple.svg)](https://www.llamaindex.ai/)
[![Database](https://img.shields.io/badge/Vector%20Store-PostgreSQL%20%2B%20pgvector-blue.svg)](https://github.com/pgvector/pgvector)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)]()

---

## 📌 Executive Summary

Modern enterprise decisions—such as adopting new AI developer tools, onboarding third-party cloud vendors, or updating corporate remote-work policies—often fail due to a critical disconnect:
* **External Market Intelligence** moves at lightspeed (new models, vendor claims, pricing shifts).
* **Internal Corporate Governance** is strictly bound to confidential internal documents (IT Security protocols, HR Leave rules, Employee Handbooks).

The **Enterprise Council** is an industry-grade multi-agent research and advisory system. It integrates a **LlamaIndex Hybrid PGVector RAG Engine** with **CrewAI multi-agent orchestration** to evaluate high-stakes business questions against real-world market intelligence while strictly enforcing internal corporate policies with zero hallucinations.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Inputs["1. Business Objective / Topic"]
        TOPIC["e.g. 'Adopting AI Code Assistants (GitHub Copilot, Cursor) in Engineering'"]
    end

    subgraph Council["2. The 5-Agent Enterprise Council (CrewAI)"]
        direction TB
        A1["📚 Agent 1: Internal Policy Specialist\n(LlamaIndex PGVector RAG)"]
        A2["🌐 Agent 2: Global Market Scout\n(Live Web Intelligence)"]
        A3["🛡️ Agent 3: Security & Compliance Auditor\n(Cross-Verification Engine)"]
        A4["💼 Agent 4: Operational & HR Analyst\n(Workforce Feasibility)"]
        A5["📋 Agent 5: Executive Decision Strategist\n(Board-Ready Synthesis)"]

        A1 -->|Internal Rules & Citations| A3
        A2 -->|External Vendor Specs| A3
        A3 -->|Compliance Audit Matrix| A4
        A4 -->|Operational Feasibility| A5
    end

    subgraph DataStores["3. Ground-Truth Data & Tools Layer"]
        RAG_TOOL["🛠️ enterprise_rag_search\n(tools/llamaindex_rag.py)"]
        WEB_TOOL["🔍 web_search\n(tools/web_search.py)"]
        PG["🐘 PostgreSQL (katnoria_RAG)\nPGVector Dense + BM25 Sparse + BGE Reranker"]
        WEB["🌐 DuckDuckGo / Serper / Tavily"]

        RAG_TOOL --> PG
        WEB_TOOL --> WEB
    end

    subgraph Deliverables["4. Board-Ready Deliverables"]
        DOC["📄 output/executive_decision_report.md\n- Verdict (APPROVED / CONDITIONAL / REJECTED)\n- Internal Document Citations\n- Risk Mitigation Matrix\n- 30-60-90 Day Execution Roadmap"]
    end

    TOPIC --> A1
    TOPIC --> A2
    A1 -.-> RAG_TOOL
    A2 -.-> WEB_TOOL
    A5 --> DOC
```

---

## 👥 The 5 Specialized Council Agents

Each agent in the council is designed with distinct behavioral guidelines, focused responsibilities, and dedicated tools:

| # | Agent | Role | Tools Assigned | Primary Responsibility |
|:---:|:---|:---|:---|:---|
| **1** | **Internal Policy Specialist** | Senior Enterprise Policy & Internal Intelligence Specialist | `enterprise_rag_search`, `FileReadTool` | Searches internal documents (`IT_Security_Policy.pdf`, `HR_Leave_Policy.pdf`, `Employee_Policy.pdf`) via hybrid RAG to extract ground-truth constraints and citations. |
| **2** | **Global Market Scout** | Global Technology & Market Intelligence Scout | `web_search` | Scours the live web for vendor capabilities, SOC2/ISO security attestations, pricing models, and industry deployment challenges. |
| **3** | **Security & Compliance Auditor** | Corporate Governance & Risk Assessment Auditor | `FileReadTool` | Cross-verifies external findings against internal policies to detect data leakage vectors, policy conflicts, and legal liabilities. |
| **4** | **Operational & HR Analyst** | Operational Efficiency & Human Capital Analyst | `FileReadTool` | Evaluates workforce change management, employee adoption friction, training overhead, and leave/workplace policy harmony. |
| **5** | **Executive Strategist** | Chief Strategy & Executive Communications Officer | `FileReadTool` | Synthesizes all findings into a definitive, C-suite executive decision dossier with clear verdicts, risk matrices, and roadmaps. |

---

## 🛠️ Specialized Tool Integrations

### 1. `enterprise_rag_search` ([tools/llamaindex_rag.py](file:///e:/Crewai/research_assistant/tools/llamaindex_rag.py))
Directly connects CrewAI agents to the existing **LlamaIndex PGVector hybrid RAG pipeline**:
* **Hybrid Retrieval**: Combines dense vector similarity via PostgreSQL `pgvector` with sparse BM25 keyword matching.
* **Neural Reranking**: Uses local `bge-reranker-base` for precision ranking of retrieved chunks.
* **Department Filtering**: Supports dynamic filtering by department (`IT`, `HR`, `Finance`, or `ALL`).
* **Source Attribution**: Automatically appends document file names, page numbers, and scope tags to every internal claim.
* **Fault Tolerance**: Gracefully handles database connection pauses without crashing agent execution.

### 2. `web_search` ([tools/web_search.py](file:///e:/Crewai/research_assistant/tools/web_search.py))
A zero-friction public search tool supporting:
* **DuckDuckGo**: High-speed live web search requiring zero API credentials.
* **Serper / Google API**: Automatic fallback if `SERPER_API_KEY` is present.
* **Tavily AI**: Automatic fallback if `TAVILY_API_KEY` is present.

---

## 📁 Repository Structure

```text
research_assistant/
├── agents/                                # Declarative Agent Definitions
│   ├── internal_policy_analyst.jsonc      # Internal Policy & RAG Specialist
│   ├── market_scout.jsonc                 # External Market Intelligence Scout
│   ├── compliance_auditor.jsonc           # Security & Governance Risk Auditor
│   ├── operational_analyst.jsonc          # Operational & Human Capital Analyst
│   └── executive_strategist.jsonc         # Chief Strategy & Executive Officer
├── models/
│   └── schemas.py                         # Pydantic v2 typed data contracts
├── tools/                                 # Custom Production Tools
│   ├── llamaindex_rag.py                  # LlamaIndex PGVector Hybrid RAG Tool
│   └── web_search.py                      # Multi-Provider Web Search Tool
├── knowledge/
│   └── research_guidelines.txt            # Fact-checking and reporting standards
├── output/
│   └── executive_decision_report.md       # Final generated executive dossier
├── .env                                   # Active environment credentials
├── .env.example                           # Template environment configuration
├── crew.jsonc                             # Declarative sequential task workflow
├── main.py                                # Enterprise CLI runner
├── pyproject.toml                         # Project dependencies and packaging
└── README.md                              # Project documentation
```

---

## ⚡ Quick Start & Installation

### 1. Prerequisites
* **Python**: `3.10` to `3.13`
* **PostgreSQL**: Running with the `pgvector` extension installed
* **LLM Provider**: Local Ollama (e.g. `llama3.2`), or cloud APIs (OpenAI, Gemini, Groq)

### 2. Setup Virtual Environment & Dependencies

```powershell
# Navigate to the project directory
cd e:\Crewai\research_assistant

# Create virtual environment and install dependencies using uv (recommended):
uv venv
.\.venv\Scripts\activate
uv pip install -e .
```

### 3. Environment Variables Configuration

Copy `.env.example` to `.env` and fill in your values:

```powershell
cp .env.example .env
```

| Variable | Description | Default / Example |
|:---|:---|:---|
| `MODEL` | LLM model identifier | `ollama/llama3.2` or `openai/gpt-4o-mini` |
| `API_BASE` | Local model endpoint URL | `http://localhost:11434` |
| `POSTGRES_HOST` | PostgreSQL server hostname | `localhost` |
| `POSTGRES_PORT` | PostgreSQL port | `5432` |
| `POSTGRES_DB` | LlamaIndex vector database | `katnoria_RAG` |
| `POSTGRES_USER` | Database username | `postgres` |
| `POSTGRES_PASSWORD` | Database password | `katnoria` |
| `LLAMAINDEX_PROJECT_DIR`| Path to existing LlamaIndex codebase | `E:\LlamaIndex` |
| `SERPER_API_KEY` | *(Optional)* Google Serper Search Key | `your_serper_key` |
| `TAVILY_API_KEY` | *(Optional)* Tavily AI Search Key | `your_tavily_key` |

---

## 🚀 Running the Council

### In PowerShell:

```powershell
# Navigate to the project directory:
cd e:\Crewai\research_assistant

# Standard run:
.\.venv\Scripts\python.exe main.py

# Custom topic:
.\.venv\Scripts\python.exe main.py --topic "Adopting Cloud SaaS for Employee Expense Management"

# Constrain RAG search to IT department:
.\.venv\Scripts\python.exe main.py --topic "Zero Trust Remote Access Guidelines" --department IT
```

### Additional Useful Options:

```powershell
# Constrain RAG search to HR department:
.\.venv\Scripts\python.exe main.py --topic "Remote Work & Travel Reimbursement" --department HR

# Specify a custom report destination:
.\.venv\Scripts\python.exe main.py --topic "Cloud Cost Optimization" --output "output/cloud_cost_audit.md"

# Or run via native CrewAI CLI (with UTF-8 support):
$env:PYTHONIOENCODING="utf-8"
crewai run
```

---

## 🌐 Running as a FastAPI REST Microservice

You can launch the Enterprise Council as a standalone REST API service for web applications, dashboards, or background workers:

```powershell
# Start the FastAPI server on port 8000:
.\.venv\Scripts\python.exe server.py
```
* **Swagger UI Documentation**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc Specification**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### REST API Endpoints Overview

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/health` | System health, active LLM model, and PostgreSQL status. |
| `GET` | `/api/v1/departments` | Supported department filters (`IT`, `HR`, `Finance`, `ALL`). |
| `POST` | `/api/v1/council/run` | Kick off a deliberation (async background task or sync). |
| `GET` | `/api/v1/council/tasks` | List all past and current deliberation tasks. |
| `GET` | `/api/v1/council/status/{task_id}` | Poll task execution progress and live preview. |
| `GET` | `/api/v1/council/report/{task_id}` | Download the final executive markdown or JSON report. |

### API Usage Example (cURL / PowerShell)

```powershell
# 1. Start an asynchronous council deliberation:
curl -X POST "http://127.0.0.1:8000/api/v1/council/run" `
     -H "Content-Type: application/json" `
     -d '{"topic": "Adopting AI Code Assistants in Engineering", "department": "IT", "async_mode": true}'

# Response:
# {"task_id": "a1b2c3d4", "status": "PENDING", "created_at": "..."}

# 2. Poll task status:
curl "http://127.0.0.1:8000/api/v1/council/status/a1b2c3d4"

# 3. Retrieve final executive markdown report:
curl "http://127.0.0.1:8000/api/v1/council/report/a1b2c3d4?raw_markdown=true"
```

---

## 📑 Generated Executive Report Structure

Every council execution generates a publication-ready markdown dossier saved to `output/executive_decision_report.md`:

```markdown
# Executive Decision Report: {topic}

## 1. Executive Verdict & Core Rationale
- Verdict: APPROVED | CONDITIONAL APPROVAL | REJECTED
- High-level business justification

## 2. Ground-Truth Internal Policy Context
- Exact citations from IT Security, HR Leave, and Employee Handbooks
- Document names, page references, and policy clause excerpts

## 3. External Market Landscape & Technical Evaluation
- Market adoption rates, vendor certifications (SOC2, ISO, GDPR)
- External benchmark URLs and industry controversy checks

## 4. Compliance, Security & Legal Risk Matrix
- Structured table: Category | Risk Description | Severity | Conflicting Policy | Mitigation Control

## 5. Operational Feasibility & Human Capital Impact
- Workforce readiness and training hour requirements
- Remote work & employee handbook harmonizations

## 6. Required Policy Amendments & Governance Guardrails
- Exact policy changes required before organizational rollout

## 7. Strategic 30-60-90 Day Phased Execution Roadmap
- Day 30: Pilot testing and initial security audit
- Day 60: Policy updates, employee training, and vendor terms sign-off
- Day 90: Full-scale rollout and compliance monitoring
```

---

## 🛡️ Enterprise Engineering Best Practices

* **Zero Hallucination Guarantee**: Claims concerning corporate rules must be backed by internal document citations.
* **Separation of Concerns**: Internal knowledge retrieval, external intelligence, and security audits are strictly isolated into distinct agents to prevent prompt degradation.
* **Type-Safe Data Contracts**: High-level handoffs are validated via Pydantic v2 schemas in [models/schemas.py](file:///e:/Crewai/research_assistant/models/schemas.py).
* **Cross-Platform UTF-8 Reliability**: Terminal runners automatically enforce UTF-8 streams to avoid Windows character encoding crashes.

---

## 📜 License
This project is open-source under the [MIT License](file:///e:/Crewai/research_assistant/LICENSE).
