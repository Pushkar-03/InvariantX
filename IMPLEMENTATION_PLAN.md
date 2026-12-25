# InvariantX v1.0 — Implementation Plan

## 1. Purpose & Scope

InvariantX v1.0 is an Evidence-Driven Multi-Agent Application Security and Code Review Framework implemented as a local-first modular monolith. It combines deterministic Python AST static analysis with specialized LangGraph-orchestrated AI agents (running via local Ollama inference) to review Python source code against defensive coding practices and developer-supplied business requirements.

## 2. Architecture Overview

```
User Input (Paste / .py Upload / Example + Optional Business Rules)
    │
    ▼
FastAPI Backend (/api/v1/reviews)
    │
    ├──► Input Validation (size, extension, syntax, non-empty)
    │
    ├──► Python AST Parser (deterministic ast.NodeVisitor -> CodeContext)
    │
    └──► LangGraph Workflow Orchestrator
            ├──► Code Quality Agent (LLM -> structured quality findings)
            ├──► Business Rules Agent (LLM -> structured business rule findings)
            ├──► Consolidation Node (deterministic deduplication & grouping)
            └──► Recommendation Agent (LLM -> actionable remediation & test ideas)
                    │
                    ▼
            Structured Review Report (Pydantic)
                    │
                    ├──► SQLite Persistence (Reviews, Findings, AgentExecutions)
                    └──► React + TypeScript Dashboard (Monaco, Recharts, Polling)
```

### Key Architectural Principles
1. **Separation of Deterministic & AI Processing**: The Python AST parser runs deterministically without LLM involvement and produces a structured `CodeContext` schema.
2. **Untrusted Input Handling**: Submitted code is never executed (`eval`, `exec`, dynamic imports, or shell commands are strictly forbidden). Source code is not logged and is not stored permanently in full by default—only structured statistics and bounded line-range evidence snippets.
3. **Graceful Degradation**: If Ollama is unavailable or times out, AST analysis still completes, AI stages are marked `Skipped` or `Failed`, and the review is marked `partially_completed` without fabricating findings.
4. **Bounded Multi-Agent Workflow**: LangGraph uses explicit nodes and linear/fan-out-fan-in transitions with no unbounded loops.

## 3. Proposed Directory Structure

```
InvariantX/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── health.py
│   │   │       └── reviews.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── exceptions.py
│   │   │   └── logging.py
│   │   ├── parsers/
│   │   │   └── python_parser.py
│   │   ├── agents/
│   │   │   ├── base.py
│   │   │   ├── code_quality_agent.py
│   │   │   ├── business_rules_agent.py
│   │   │   └── recommendation_agent.py
│   │   ├── workflows/
│   │   │   ├── state.py
│   │   │   └── review_graph.py
│   │   ├── llm/
│   │   │   ├── provider.py
│   │   │   └── ollama_provider.py
│   │   ├── schemas/
│   │   │   ├── code_context.py
│   │   │   ├── finding.py
│   │   │   └── review.py
│   │   ├── services/
│   │   │   ├── validation_service.py
│   │   │   ├── example_service.py
│   │   │   ├── review_service.py
│   │   │   └── report_service.py
│   │   └── database/
│   │       ├── connection.py
│   │       ├── models.py
│   │       └── repository.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── vite.config.ts
├── examples/
│   ├── payment_service.py
│   ├── wallet_service.py
│   ├── interest_calculator.py
│   └── test_examples.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT.md
│   └── DECISIONS.md
├── IMPLEMENTATION_PLAN.md
├── TASKS.md
├── README.md
└── .gitignore
```

## 4. Dependency Configuration

- **Backend**: `fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `httpx`, `langgraph`, `pytest`, `python-multipart`
- **Frontend**: `react`, `react-dom`, `react-router-dom`, `lucide-react`, `recharts`, `@monaco-editor/react`, `axios`, `tailwindcss`, `typescript`, `vite`

## 5. Sprint Roadmap

- **Sprint 1 — Foundation**: Project structure, venv, FastAPI app, health endpoint, SQLite database, React + Tailwind + Router layout.
- **Sprint 2 — Code Intelligence**: Python AST parser (`ast.NodeVisitor`), `CodeContext` schemas, input validation, 3 financial examples + unit tests, editor connected to backend.
- **Sprint 3 — AI Integration**: `LLMProvider` interface, `OllamaProvider` with availability checks/timeouts/retries, structured agent schemas, Code Quality, Business Rules, and Recommendation agents.
- **Sprint 4 — Multi-Agent Workflow**: LangGraph `ReviewState`, orchestration graph, deterministic consolidation, failure handling, real-time stage progress tracking, SQLite persistence.
- **Sprint 5 — User Interface**: Dashboard, New Review workspace, Review Results (5 tabs + code highlighting), Agent Activity visualization, Review History (search/filter/delete), JSON report download.
- **Sprint 6 — Testing & Documentation**: Full Pytest suite, frontend production build, `ARCHITECTURE.md`, `DEVELOPMENT.md`, `DECISIONS.md`, `README.md` update.
