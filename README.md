# InvariantX v1.0

### Evidence-Driven Multi-Agent Application Security & Code Review Framework

**Detect · Reason · Remediate · Verify**

![Version](https://img.shields.io/badge/Version-1.0.0-6366F1)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-React_TypeScript-38BDF8)
![AI](https://img.shields.io/badge/Orchestration-LangGraph_+_Ollama-22C55E)

## Introduction

**InvariantX** is a local-first, AI-powered code review application that combines deterministic **Python Abstract Syntax Tree (AST)** analysis with specialized **LangGraph** AI agents and developer-documented business rules. It assesses Python source code quality, identifies departures from defensive coding and financial business invariants, and generates evidence-backed, advisory improvement recommendations.

## Problem Statement

Traditional static analyzers excel at syntactic pattern matching but cannot reason about application-specific business rules (such as payment idempotency, atomic wallet transfers, or currency rounding invariants). Conversely, generic LLM prompts often hallucinate line numbers or lack structural grounding. InvariantX bridges this gap by extracting deterministic AST context first and routing it to specialized agents with strict Pydantic output schemas.

## Key Features

- **Code Input & Validation**: Paste Python code in a Monaco editor, upload `.py` files, or load built-in financial examples (`payment_service.py`, `wallet_service.py`, `interest_calculator.py`).
- **Deterministic AST Code Intelligence**: Extracts classes, functions, methods, parameters, type annotations, imports, loops, conditionals, calls, assignments, and exception handlers without executing submitted code.
- **Multi-Agent Orchestration**: Coordinates three specialized agents (**Code Quality Agent**, **Business Rules Agent**, **Recommendation Agent**) through a bounded LangGraph workflow.
- **Local LLM Inference**: Uses Ollama (`qwen2.5-coder:7b` by default) with graceful degradation to AST-only partial mode when Ollama is unavailable.
- **Structured Reports & History**: Persists reviews, findings, and agent execution telemetry in SQLite and supports downloadable JSON reports.

## High-Level Architecture

```mermaid
flowchart TD
    A[User Input: Code + Business Rules] --> B[FastAPI Backend & Validation]
    B --> C[Python AST Parser]
    C --> D[Structured CodeContext]
    D --> E[LangGraph Orchestrator]
    E --> F[Code Quality Agent]
    F --> G[Business Rules Agent]
    G --> H[Deterministic Consolidation]
    H --> I[Recommendation Agent]
    I --> J[SQLite Persistence & JSON Report]
    J --> K[React + TypeScript Dashboard]
```

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, Monaco Editor, Recharts, Lucide React, React Router, Axios |
| **Backend** | Python 3.11+, FastAPI, Pydantic, Uvicorn, Python `ast`, SQLAlchemy, SQLite, Pytest |
| **AI & Orchestration** | LangGraph, Ollama (`qwen2.5-coder:7b`), Structured JSON + Pydantic validation |

## Installation

### 1. Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 3. Local LLM (Optional for AST-Only Mode)
```bash
ollama pull qwen2.5-coder:7b
```

## Usage & Example Review Workflow

1. Open `http://localhost:5173` and click **Start New Review**.
2. Click **Load Example...** and select **Payment Service (`payment_service.py`)**—this populates both the Python source code and its documented financial business rules.
3. Click **Start Review** and observe real-time stage execution across AST parsing, Code Quality Agent, Business Rules Agent, Consolidation, and Recommendation Agent.
4. Open the **Review Results** page to inspect **Overview**, **Code Intelligence**, **Findings** (with highlighted source lines), **Recommendations** (labelled unverified/advisory), and **Agent Activity**, or click **Download JSON Report**.

## Current Limitations (v1.0)

- Supports single-file Python source code analysis only.
- Static analysis only; proposed fixes are advisory and not executed in a sandbox.
- Background review tasks run in-process and do not resume across server restarts.
- Requires a running local Ollama instance for AI reasoning stages (falls back to AST-only partial mode otherwise).

## Future Roadmap

- Sandboxed test execution for independent verification of proposed fixes.
- Multi-file / repository-level context and GitHub PR integration.
- Security knowledge retrieval (RAG) and additional language support.

## Documentation

- [Architecture Guide](docs/ARCHITECTURE.md)
- [Development Guide](docs/DEVELOPMENT.md)
- [Engineering Decisions](docs/DECISIONS.md)
