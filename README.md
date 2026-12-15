# InvariantX

### Evidence-Driven Multi-Agent AI for Secure Code Review

**Detect · Reason · Remediate · Verify**

![Status](https://img.shields.io/badge/Status-In_Development-orange)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Domain](https://img.shields.io/badge/Domain-Application_Security-blue)
![AI](https://img.shields.io/badge/AI-Multi--Agent-purple)

## Overview

InvariantX is an AI-powered application security framework that uses specialized agents to review source code, identify vulnerabilities, investigate business logic flaws, recommend fixes, and verify those fixes through automated testing.

The project combines conventional static analysis with LLM-based reasoning and independent verification. Its initial focus is financial applications, including payment services, digital wallets, banking systems, and transaction-processing APIs.

> The goal is not simply to generate security recommendations, but to support them with reproducible evidence.

## Why InvariantX?

Traditional security scanners are effective at identifying known vulnerability patterns, but they can struggle with application-specific business rules. LLM-based reviewers can provide additional context, but their findings and suggested fixes are not always reliable.

InvariantX aims to bridge this gap by combining deterministic security tools, specialized AI agents, and executable verification in a single review workflow.

## Key Features

- **Intelligent code review:** Extract source code structure and relevant context using Abstract Syntax Trees (ASTs).
- **Multi-agent analysis:** Coordinate specialized agents for security, business logic, risk assessment, remediation, and verification.
- **Financial business logic assessment:** Investigate duplicate payments, authorization failures, transaction integrity issues, and monetary calculation errors.
- **Security knowledge retrieval:** Use Retrieval-Augmented Generation (RAG) to reference relevant security standards and secure coding guidance.
- **Automated remediation:** Generate contextual, reviewable code patches.
- **Evidence-based verification:** Validate findings and proposed fixes using static analysis and security and regression tests.
- **Developer integration:** Support GitHub pull requests and CI/CD security checks.

## High-Level Architecture

```mermaid
flowchart TD
    A[Source Code / GitHub Repository] --> B[Code Intelligence Engine]
    B --> C[Multi-Agent Orchestrator]
    C --> D[Security Analysis Agent]
    C --> E[Business Logic Agent]
    K[Security Tools and Knowledge Base] -.-> D
    K -.-> E
    D --> F[Risk Assessment and Finding Verification]
    E --> F
    F -->|Confirmed findings| G[Remediation Agent]
    F -->|Unconfirmed findings| J[Evidence-Based Report]
    G --> H[Patch Verification Agent]
    H --> I{Checks passed?}
    I -->|Yes| J
    I -->|No: bounded retry| G
    I -->|Retry limit reached| J
    J --> L[Developer Review]
```

The system first extracts relevant source code context. Security and business logic agents then investigate potential issues in parallel. Findings are classified and verified before patches are proposed. Proposed fixes undergo security and regression checks, and the final report includes supporting evidence, unresolved findings, and remediation status for developer review.

## Example Use Case

Consider a payment service that receives the same transaction request twice. If its business requirements specify that each transaction ID may result in only one successful debit, processing both requests would violate that rule.

InvariantX aims to identify the missing idempotency protection, reproduce the issue using an isolated test, recommend a fix, and check whether the patch prevents duplicate debits without breaking legitimate payments.

This illustrates how the framework goes beyond generic code review to investigate application-specific behavior.

## Proposed Technology Stack

| Layer | Technologies |
| --- | --- |
| Core development | Python, Pydantic |
| Multi-agent orchestration | LangGraph |
| LLM inference | Ollama, code-oriented open-source LLMs |
| Code intelligence | Python AST, Tree-sitter |
| Security analysis | Semgrep, Bandit |
| Knowledge retrieval | RAG, Sentence Transformers, Qdrant |
| Backend and persistence | FastAPI, PostgreSQL |
| Verification | Pytest, restricted Docker environments |
| Frontend | React, TypeScript |
| Developer integration | GitHub Actions |

## Development Roadmap

- [x] Project conceptualization and scope definition
- [x] Proposed system architecture
- [ ] Code intelligence and static security analysis
- [ ] LLM integration and single-agent baseline
- [ ] Security knowledge retrieval and business logic analysis
- [ ] Multi-agent orchestration
- [ ] Automated remediation and independent verification
- [ ] Backend, dashboard, and GitHub integration
- [ ] Benchmarking, evaluation, and research documentation

## Research and Evaluation

The project will compare traditional static analysis, single-LLM review, and multi-agent review with and without independent verification.

Planned evaluation metrics include precision, recall, F1-score, false-positive rate, remediation success rate, regression test pass rate, and execution latency. Financial business logic test cases will complement conventional security benchmarks.

## Documentation

Detailed architecture, agent design, API specifications, development decisions, and experimental methodology will be maintained in the `docs/` directory as the project evolves.

## Project Status

InvariantX is in early development. The features, architecture, and technology stack described above are proposed and will be refined during implementation. No benchmark results are claimed yet.

## Responsible Usage

InvariantX is intended for authorized, defensive software security assessment. AI-generated findings and patches require independent review before production use. Passing automated tests does not guarantee complete software security.

---

**InvariantX** — Building reliable AI-driven software security through specialized reasoning and independent verification.
