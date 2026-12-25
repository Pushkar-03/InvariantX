# InvariantX v1.0 — Engineering Decisions

## 1. Why Python AST?
Python's built-in `ast` module provides deterministic, zero-dependency, static structural extraction without ever executing untrusted user code (`eval`, `exec`, or dynamic imports). Grounding LLM prompts in exact AST facts (line numbers, parameters, exception handlers) reduces hallucinated line references.

## 2. Why LangGraph?
LangGraph models the review pipeline as an explicit, typed state machine (`StateGraph`). Each stage has deterministic transitions and bounded execution—eliminating autonomous infinite loops while making stage progress observable to the UI.

## 3. Why Multiple Specialized Agents?
Splitting responsibilities across a **Code Quality Agent**, **Business Rules Agent**, and **Recommendation Agent** keeps system prompts focused, prevents prompt bloat, and separates observation from advisory remediation.

## 4. Why Sequential Agent Execution in v1.0?
Target local hardware (e.g., 8 GB VRAM GPUs running `qwen2.5-coder:7b` via Ollama) performs best when inference requests are serialized. Sequential edges in LangGraph avoid VRAM contention and timeouts.

## 5. Why SQLite & Modular Monolith?
For a local, single-user v1.0 MVP, SQLite with SQLAlchemy requires zero external services (no Docker, Redis, or Postgres daemon) while still supporting relational foreign keys (`reviews` -> `findings`, `agent_executions`) and clean repository boundaries for future migration.

## 6. Why Local LLM Inference?
Local inference via Ollama keeps sensitive source code and business requirements on the developer's machine and avoids paid API keys.

## 7. Why Structured Pydantic Outputs?
Every LLM response is parsed as JSON and validated against strict Pydantic schemas (`AgentFindingsResponse`, `RecommendationAgentResponse`). Invalid outputs trigger bounded retries and explicit failure states rather than silent corruption.

## 8. Version 1.0 Limitations
- Supports Python source code only (single file per review).
- Static analysis only; proposed recommendations are marked **Unverified** and are not executed in a sandbox.
- In-process `asyncio` background tasks do not survive server restarts.
- No RAG, vector database, multi-tenancy, or GitHub PR webhook integration in v1.0.
