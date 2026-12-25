# InvariantX v1.0 — System Architecture

## 1. System Overview

InvariantX v1.0 is structured as a **modular monolith**: a FastAPI backend coupled with a React + TypeScript frontend, SQLite persistence, deterministic Python AST parsing, and a bounded LangGraph multi-agent workflow backed by local Ollama inference.

## 2. Core Components

| Layer | Module | Responsibility |
| --- | --- | --- |
| API Layer | `backend/app/api/routes/` | REST endpoints for health, LLM status, reviews, dashboard, examples, and JSON report download. |
| Validation | `backend/app/services/validation_service.py` | Enforces `.py` extension, non-empty input, byte/char limits, and static `ast.parse` syntax checks. |
| Code Intelligence | `backend/app/parsers/python_parser.py` | Deterministic `ast.NodeVisitor` extracting imports, classes, functions, parameters, type annotations, loops, conditionals, calls, assignments, and exception blocks into `CodeContext`. |
| LLM Provider | `backend/app/llm/ollama_provider.py` | Local Ollama REST client (`/api/tags`, `/api/chat`) with `format="json"`, timeouts, bounded retries, and Pydantic validation. |
| Agents | `backend/app/agents/` | Three specialized agents: `CodeQualityAgent`, `BusinessRulesAgent`, and `RecommendationAgent`. |
| Orchestrator | `backend/app/workflows/review_graph.py` | LangGraph `StateGraph` coordinating deterministic parsing, sequential agent execution, finding consolidation, and failure handling. |
| Persistence | `backend/app/database/` | SQLAlchemy ORM models (`reviews`, `findings`, `agent_executions`) and `ReviewRepository`. |
| Frontend | `frontend/src/` | React + Tailwind dark engineering UI with Monaco Editor, Recharts, and HTTP polling. |

## 3. LangGraph Workflow & Shared State

The workflow uses `ReviewWorkflowState` (`backend/app/workflows/state.py`), where `CodeQualityAgent` writes exclusively to `quality_findings` and `BusinessRulesAgent` writes exclusively to `business_rule_findings`.

```mermaid
flowchart LR
    A[parse_and_extract] --> B[code_quality]
    B --> C[business_rules]
    C --> D[consolidate]
    D --> E[recommend]
    E --> F[finalize]
```

- **Bounded Sequential Execution**: Agents execute sequentially rather than in parallel to avoid saturating local 8 GB VRAM GPUs when running `qwen2.5-coder:7b` via Ollama.
- **Deterministic Consolidation**: `_consolidate()` deduplicates findings by `(normalized_title, start_line, category)` and sorts by priority before assigning canonical `FND-###` IDs.
- **Graceful Degradation**: If Ollama is unreachable or the configured model is missing, `parse_and_extract` still completes AST extraction; AI nodes transition to `Skipped`, and the review finishes with status `partially_completed`.

## 4. Database Relationships

SQLite (`invariantx.db`) stores three tables with `ON DELETE CASCADE` foreign keys:
- `reviews` (1) ──< (N) `findings`
- `reviews` (1) ──< (N) `agent_executions`

**Privacy & Storage Policy**: Complete submitted source code is **not** stored permanently in SQLite. Only structured AST metadata, bounded line-numbered excerpts, findings, evidence snippets, and execution telemetry are persisted.

## 5. Background Task Durability

Version 1.0 executes reviews using in-process `asyncio.create_task` background tasks and an in-memory `_PROGRESS_STORE` for live HTTP polling. If the Uvicorn server restarts mid-review, in-flight tasks do not resume automatically; persisted completed/partial reviews remain available in SQLite.
