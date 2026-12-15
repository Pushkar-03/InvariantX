# InvariantX

### An Evidence-Driven Multi-Agent AI Framework for Automated Secure Code Review and Vulnerability Assessment

**Detect · Reason · Remediate · Verify**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-1C3C3C)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-Isolation-2496ED?logo=docker&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector_Database-DC244C)
![Status](https://img.shields.io/badge/Status-Under_Development-orange)

> **Development status:** Early development. The architecture, features, integrations and examples below are proposed, not claims of completed implementation or measured performance.

## Table of Contents

- [Overview](#1-overview)
- [Problem Statement](#2-problem-statement)
- [Objectives](#3-objectives)
- [Key Features](#4-key-features)
- [System Architecture](#5-system-architecture)
- [Multi-Agent Architecture](#6-multi-agent-architecture)
- [Agent Responsibilities](#7-agent-responsibilities)
- [End-to-End Workflow](#8-end-to-end-workflow)
- [Code Intelligence Engine](#9-code-intelligence-engine)
- [Financial Business Logic](#10-financial-business-logic)
- [Retrieval-Augmented Generation](#11-retrieval-augmented-generation)
- [Evidence-Based Verification](#12-evidence-based-verification)
- [Security Standards](#13-security-standards)
- [Technology Stack](#14-technology-stack)
- [API Architecture](#15-api-architecture)
- [GitHub Integration](#16-github-integration)
- [Repository Structure](#17-repository-structure)
- [Installation](#18-installation)
- [Research and Evaluation](#19-research-and-evaluation)
- [Roadmap](#20-roadmap)
- [Security Considerations](#21-security-considerations)
- [Limitations](#22-limitations)
- [Future Scope](#23-future-scope)
- [Contributing](#24-contributing)
- [References](#25-references)
- [License](#26-license)

## 1. Overview

InvariantX is an evidence-driven multi-agent artificial intelligence framework designed to automate source code review, software vulnerability assessment, business logic analysis, remediation generation and security verification. It combines Large Language Models (LLMs), Abstract Syntax Tree (AST) analysis, Static Application Security Testing (SAST), Retrieval-Augmented Generation (RAG) and controlled code execution to produce contextual and reproducible security assessments.

The initial application domain is financial technology, including banking systems, payment gateways, digital wallets, transaction processing services and financial APIs. Its modular architecture is intended to support additional domains and programming languages.

> InvariantX treats AI-generated security findings as hypotheses that require supporting evidence and verification before acceptance.

## 2. Problem Statement

Traditional static analysis tools identify predefined vulnerability patterns but may struggle with application-specific business logic. LLM-based reviewers offer semantic reasoning but may generate hallucinated vulnerabilities, inconsistent recommendations, false positives and unverified patches. Repository-level understanding, reproducibility and evidence quality are additional challenges.

In financial applications, defects can cause unauthorized transactions, duplicate payments, inaccurate balances, financial losses and sensitive data exposure. InvariantX aims to address these challenges by combining specialized agents with deterministic tools and independent verification.

## 3. Objectives

- Develop a modular, extensible multi-agent security architecture.
- Combine deterministic static analysis with contextual LLM reasoning.
- Detect conventional vulnerabilities and domain-specific business logic defects.
- Extract repository-level code structure and relevant context.
- Generate evidence-backed, standardized findings and contextual remediation patches.
- Verify findings and fixes using static analysis and controlled execution.
- Reduce unsupported findings and false positives.
- Integrate security assessment into developer workflows.
- Evaluate multi-agent approaches against conventional scanners and single-LLM baselines.

## 4. Key Features

| Feature | Description |
|---|---|
| Multi-agent orchestration | Stateful, conditional workflows with specialized agents. |
| Repository intelligence | Functions, classes, imports, dependencies and code relationships. |
| AST-based analysis | Deterministic structural evidence. |
| Static security analysis | Integration with conventional security scanners. |
| Contextual AI review | LLM-based investigation of application behavior. |
| Business logic assessment | Financial rules, transaction constraints and invariants. |
| Security RAG | Retrieval of relevant security documentation. |
| Classification and risk assessment | Applicable CWE, OWASP and severity mappings. |
| Automated remediation | Contextual, reviewable patches. |
| Independent verification | Reproducible checks for findings and fixes. |
| Isolated execution | Restricted environments for authorized tests. |
| Human-in-the-loop | Developer approval before accepting patches. |
| GitHub integration | Pull request reviews and CI/CD quality gates. |
| AI evaluation | Detection, remediation, latency and reliability metrics. |

All features are planned until their implementation milestones are completed.

## 5. System Architecture

```mermaid
flowchart TD
    U[Developer / GitHub Repository]
    subgraph Interface[Presentation and Integration]
        UI[Web Dashboard]
        GH[GitHub Pull Request]
        CLI[Command Line Interface]
    end
    subgraph Backend[Backend and Processing]
        API[FastAPI Backend]
        JOB[Review Job Manager]
        ING[Repository Ingestion]
    end
    subgraph Intelligence[Code Intelligence]
        AST[AST / Tree-sitter]
        DEP[Dependency Analysis]
        CTX[Code Context Builder]
    end
    subgraph Agents[Multi-Agent Intelligence]
        ORC[LangGraph Orchestrator]
        SEC[Security Analysis Agent]
        BUS[Business Logic Agent]
        RISK[Risk Assessment Agent]
        REM[Remediation Agent]
        VER[Verification Agent]
    end
    subgraph Tools[Tools and Knowledge]
        SAST[Semgrep / Bandit]
        RAG[Security Knowledge RAG]
        LLM[Local Coding LLM]
        VDB[(Qdrant)]
    end
    subgraph Execution[Verification Layer]
        SAN[Restricted Docker Sandbox]
        TEST[Security and Regression Tests]
        RES[Verification Evidence]
    end
    DB[(PostgreSQL)]
    REP[Evidence-Based Security Report]
    HITL[Developer Approval]
    U --> UI & GH & CLI
    UI & GH & CLI --> API
    API --> JOB --> ING
    ING --> AST & DEP
    AST & DEP --> CTX --> ORC
    ORC --> SEC & BUS
    SEC & BUS --> RISK --> VER
    VER -->|Confirmed findings| REM --> VER
    SEC <--> SAST
    SEC <--> RAG
    BUS <--> RAG
    RAG <--> VDB
    SEC <--> LLM
    BUS <--> LLM
    REM <--> LLM
    VER --> SAN --> TEST --> RES --> VER
    VER --> REP --> DB
    REP --> HITL
```

| Layer | Responsibility |
|---|---|
| Presentation | Developer interfaces, dashboard and GitHub integration. |
| Backend | API validation, review jobs and workflow initiation. |
| Code intelligence | Structured repository-aware context. |
| Agent intelligence | Specialized reasoning and coordination. |
| Tools and knowledge | Scanners, inference and security retrieval. |
| Verification | Independent evaluation of findings and patches. |
| Persistence | Review metadata, evidence and execution history. |

The architecture separates AI reasoning from deterministic evidence collection and verification.

## 6. Multi-Agent Architecture

LangGraph is the proposed orchestration framework for shared state, parallel execution, conditional routing, bounded retries and human approval.

```mermaid
flowchart TD
    START([Start Review]) --> CODE[Code Intelligence]
    CODE --> ROUTE[Orchestrator Agent]
    ROUTE --> SEC[Security Analysis Agent]
    ROUTE --> BUS[Business Logic Agent]
    SEC & BUS --> MERGE[Normalize and Consolidate Findings]
    MERGE --> RISK[Risk Assessment Agent] --> VERIFY[Finding Verification]
    VERIFY --> CHECK{Evidence sufficient?}
    CHECK -->|Yes| FIX[Remediation Agent]
    CHECK -->|No| REVIEW{Investigation budget available?}
    REVIEW -->|Yes| INVEST[Targeted Re-investigation] --> VERIFY
    REVIEW -->|No| UNCONF[Mark as Unconfirmed] --> REPORT[Generate Security Report]
    FIX --> TEST[Patch Verification] --> PASS{Security and regression checks pass?}
    PASS -->|Yes| REPORT
    PASS -->|No| RETRY{Retry budget available?}
    RETRY -->|Yes| FIX
    RETRY -->|No| MANUAL[Manual Review Required] --> REPORT
    REPORT --> HUMAN[Developer Approval] --> END([End Review])
```

| Design pattern | Application |
|---|---|
| Orchestration | Task dependencies and review lifecycle. |
| Tool calling | Parsers, scanners, retrieval and tests. |
| Parallelization | Independent security and business logic analysis. |
| Conditional routing | Evidence-driven workflow decisions. |
| Reflection | Reassessment when new evidence arrives. |
| Evaluator-optimizer | Verification feedback informs remediation. |
| Shared state | Structured findings and investigation context. |
| Guardrails | Tool permissions, validated outputs and iteration limits. |
| Human-in-the-loop | Developer review and approval. |

## 7. Agent Responsibilities

### Orchestrator Agent

Initializes review state, plans analysis, assigns tasks, coordinates parallel and sequential execution, handles failures and timeouts, enforces resource budgets and consolidates results. Uses explicit graph transitions rather than unrestricted autonomy.

### Code Intelligence Agent

Discovers files, identifies languages, parses ASTs, extracts classes, functions, imports, dependencies, calls and source locations, and selects relevant context. Control-flow and data-flow extraction are later extensions. Initially implemented as a deterministic tool.

### Security Analysis Agent

Invokes static scanners, investigates injection, authorization, authentication, sensitive data exposure and configuration weaknesses, correlates evidence with repository context and produces candidate findings. Tools: Semgrep, Bandit, Gitleaks, pip-audit, LLM and RAG.

### Business Logic Agent

Interprets documented requirements, investigates payment idempotency, transaction integrity, ownership constraints, monetary calculations and state transitions. Missing requirements are treated as uncertainty, not proof of a vulnerability.

### Risk Assessment Agent

Normalizes and deduplicates findings, assigns applicable CWE and OWASP classifications, evaluates technical and business impact, records uncertainty and prioritizes remediation. CVSS is applied only where sufficient characteristics are available.

### Remediation Agent

Generates minimal contextual patches and unified diffs, preserves documented behavior, explains changes and incorporates verification feedback. Patches are advisory by default.

### Verification Agent

Validates source evidence and assumptions, reruns deterministic tools, selects or generates tests, executes authorized checks in isolation, compares pre-patch and post-patch behavior and reports confirmed, rejected or inconclusive findings. Verification of the finding and verification of the patch are tracked separately.

## 8. End-to-End Workflow

```mermaid
sequenceDiagram
    actor D as Developer
    participant API as FastAPI
    participant C as Code Intelligence
    participant O as Orchestrator
    participant S as Security Agent
    participant B as Business Logic Agent
    participant R as Risk Agent
    participant V as Verification Agent
    participant M as Remediation Agent
    D->>API: Submit source code or repository
    API->>C: Extract repository context
    C-->>O: Structured code representation
    par Security assessment
        O->>S: Analyze security weaknesses
        S-->>O: Candidate findings
    and Business logic assessment
        O->>B: Analyze application invariants
        B-->>O: Candidate findings
    end
    O->>R: Consolidate and classify
    R-->>O: Prioritized findings
    O->>V: Verify candidate findings
    V-->>O: Verification status and evidence
    O->>M: Generate patches for confirmed findings
    M-->>V: Proposed patches
    loop Bounded remediation iterations
        V->>V: Security and regression checks
        V-->>M: Feedback if checks fail
        M-->>V: Revised patch if permitted
    end
    V-->>O: Final verification results
    O-->>API: Evidence-based report
    API-->>D: Findings, patches and evidence
    D->>API: Approve or reject remediation
```

## 9. Code Intelligence Engine

```mermaid
flowchart LR
    A[Source Repository] --> B[File Discovery] --> C[Language Detection]
    C --> D[AST / Tree-sitter] --> E[Structural Extraction]
    E --> F[Dependency Mapping] --> G[Context Selection]
    G --> H[Structured Code Context] --> I[Security Agents]
```

Extracted information includes functions, classes, inheritance, parameters, imports, calls, conditions, assignments, source locations and relevant surrounding code. Control-flow and data-flow analysis will be added where supported.

### Illustrative input

```python
def process_payment(wallet, amount):
    if wallet.balance >= amount:
        wallet.balance -= amount
        return True

    return False
```

### Illustrative structured output

```json
{
  "language": "python",
  "file": "payment_service.py",
  "functions": [{
    "name": "process_payment",
    "parameters": ["wallet", "amount"],
    "start_line": 1,
    "end_line": 6,
    "conditions": ["wallet.balance >= amount"],
    "state_mutations": ["wallet.balance -= amount"],
    "return_values": [true, false]
  }]
}
```

Structural output is evidence for investigation, not a vulnerability verdict.

## 10. Financial Business Logic

An invariant is a property that must remain valid across relevant application states or operations. The system investigates violations against trusted requirements, context and executable tests.

| Invariant | Potential violation | Impact |
|---|---|---|
| Payment idempotency | Duplicate execution | Multiple debits |
| Account ownership | Unauthorized access | Unauthorized operations |
| Balance constraints | Invalid negative balance | Financial inconsistency |
| Atomicity | Partial transaction | Inconsistent records |
| Monetary precision | Incorrect rounding | Reconciliation errors |
| Transaction limits | Missing validation | Unauthorized amounts |
| State transitions | Invalid payment status | Incorrect processing |
| Ledger consistency | Unbalanced entries | Accounting discrepancies |
| Replay protection | Repeated requests | Duplicate operations |
| Confidentiality | Sensitive data exposure | Privacy and security risks |

### Example: Duplicate payment detection

Where the documented requirement specifies at most one successful debit per transaction identifier, the Business Logic Agent investigates relevant code and persistence mechanisms. The Verification Agent attempts to reproduce the suspected violation using an authorized isolated test. A finding is confirmed only when evidence supports it.

## 11. Retrieval-Augmented Generation

```mermaid
flowchart TD
    subgraph Indexing
        DOC[Security Documentation] --> PARSE[Document Parsing]
        PARSE --> CHUNK[Semantic Chunking] --> EMB[Embedding Model] --> DB[(Qdrant)]
    end
    subgraph Retrieval
        Q[Agent Security Query] --> QE[Query Embedding] --> SEARCH[Similarity Search]
        SEARCH --> RANK[Re-ranking and Filtering] --> CTX[Retrieved Evidence]
        CTX --> LLM[Language Model] --> OUT[Grounded Assessment]
    end
    DB --> SEARCH
```

Planned sources include CWE, OWASP Top 10, OWASP API Security, ASVS, OWASP Cheat Sheets, FIRST CVSS, CERT Secure Coding, applicable PCI DSS requirements, relevant MITRE ATT&CK techniques and application-specific business rules. Retrieved passages will retain source and version metadata where available and are treated as untrusted reference data, not executable instructions.

## 12. Evidence-Based Verification

| State | Meaning |
|---|---|
| Candidate | Potential weakness identified. |
| Under investigation | More context or evidence required. |
| Confirmed | Evidence supports the defect. |
| Rejected | Evidence contradicts the finding. |
| Inconclusive | Evidence is insufficient. |
| Remediation proposed | Patch generated. |
| Remediation verified | Configured checks passed. |
| Manual review required | Automated checks insufficient or unsuccessful. |

```mermaid
flowchart TD
    A[Candidate Vulnerability] --> B[Validate Source Evidence]
    B --> C[Check Security and Business Requirements] --> D{Finding supported?}
    D -->|No| E[Rejected or Inconclusive] --> Q[Final Security Report]
    D -->|Yes| F[Confirmed Finding] --> G[Generate Patch]
    G --> H[Isolated Workspace] --> I[Re-run Static Analysis]
    I --> J[Security Tests] --> K[Regression Tests] --> L{Checks passed?}
    L -->|Yes| M[Verified Remediation] --> Q
    L -->|No| N{Retry budget available?}
    N -->|Yes| O[Provide Failure Evidence] --> G
    N -->|No| P[Manual Review Required] --> Q
```

Execution and iteration budgets bound verification. Passing tests supplies evidence for evaluated conditions, not a universal security guarantee.

## 13. Security Standards

| Framework | Purpose |
|---|---|
| CWE | Software weakness classification. |
| OWASP Top 10 | Major web application risks. |
| OWASP API Security Top 10 | API-specific risks. |
| OWASP ASVS | Verification requirements. |
| CVSS | Technical severity assessment. |
| CERT Secure Coding | Language-specific guidance. |
| PCI DSS | Relevant payment security requirements. |
| MITRE ATT&CK | Applicable adversarial behavior mapping. |
| Domain invariants | Application-specific business rules. |

Mappings are applied only where appropriate. This is not a compliance certification system.

## 14. Technology Stack

| Layer | Proposed technologies |
|---|---|
| Core | Python 3.11+, Pydantic |
| Agents | LangGraph |
| Inference | Ollama; Qwen / DeepSeek Coder candidates |
| Code intelligence | Python AST, Tree-sitter |
| Static analysis | Semgrep, Bandit |
| Dependency and secret scanning | pip-audit, Gitleaks |
| RAG | Sentence Transformers, Qdrant |
| Backend | FastAPI |
| Persistence | PostgreSQL, SQLAlchemy; optional Redis |
| Testing | Pytest |
| Isolation | Docker with additional hardening |
| Frontend | React, TypeScript, Tailwind CSS, Recharts |
| CI/CD | Git, GitHub Actions |

Dependencies and model choices will be refined through implementation and benchmarking.

## 15. API Architecture

Proposed REST endpoints (not yet guaranteed to exist):

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/reviews` | Create review job |
| GET | `/api/v1/reviews/{review_id}` | Review status |
| GET | `/api/v1/reviews/{review_id}/findings` | Findings |
| GET | `/api/v1/reviews/{review_id}/report` | Report |
| GET | `/api/v1/findings/{finding_id}` | Finding evidence |
| POST | `/api/v1/findings/{finding_id}/verify` | Request verification |
| POST | `/api/v1/findings/{finding_id}/remediate` | Request patch |
| GET | `/api/v1/patches/{patch_id}` | Retrieve patch |
| POST | `/api/v1/patches/{patch_id}/approve` | Approve patch |
| POST | `/api/v1/webhooks/github` | Authorized GitHub events |

### Illustrative finding

```json
{
  "finding_id": "INV-2026-0001",
  "category": "Business Logic Vulnerability",
  "title": "Duplicate Payment Processing",
  "severity": "High",
  "status": "confirmed",
  "location": {"file": "services/payment_service.py", "start_line": 42, "end_line": 57},
  "business_invariant": "A transaction identifier must not produce multiple successful debits.",
  "description": "Repeated execution resulted in multiple wallet debits.",
  "evidence": {
    "source_code_available": true,
    "business_requirement_available": true,
    "reproduction_test": "test_duplicate_transaction",
    "reproduction_result": "invariant_violation_observed"
  },
  "business_impact": "Potential duplicate customer debit",
  "remediation": {"strategy": "Enforce atomic transaction idempotency", "patch_status": "proposed"},
  "verification": {"finding_verified": true, "patch_verified": false}
}
```

This is a proposed output schema, not an actual experimental result.

## 16. GitHub Integration

```mermaid
flowchart LR
    A[Developer Commit] --> B[GitHub Pull Request] --> C[GitHub Actions]
    C --> D[InvariantX Review] --> E[Security Assessment] --> F{Blocking verified finding?}
    F -->|Yes| G[Request Changes] --> H[Developer Remediation] --> B
    F -->|No| I[Report Results] --> J[Human Review and Merge]
```

Planned features: changed-file and repository-context review, inline comments, evidence-backed reports, configurable quality gates, SARIF export, review history and automated lint and test checks.

## 17. Repository Structure

```text
InvariantX/
├── backend/
│   ├── agents/          # Orchestrator and specialized agents
│   ├── core/            # Configuration, state, exceptions, logging
│   ├── parsers/         # Parser interface, AST, Tree-sitter
│   ├── scanners/        # Security scanner adapters
│   ├── llm/             # Model providers and prompts
│   ├── rag/             # Indexing, embeddings and retrieval
│   ├── verification/    # Sandbox, test runner, patch validation
│   ├── workflows/       # Review and remediation graphs
│   ├── schemas/         # Structured data contracts
│   ├── database/        # Persistence
│   ├── services/        # Application services
│   └── api/             # REST endpoints
├── frontend/
├── benchmarks/
│   ├── conventional_security/
│   ├── financial_logic/
│   └── ground_truth/
├── evaluation/
│   ├── baselines/
│   ├── experiments/
│   ├── metrics/
│   └── results/
├── knowledge_base/
│   ├── security_standards/
│   ├── secure_coding/
│   └── business_invariants/
├── integrations/github/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   └── regression/
├── examples/
├── experiments/
├── docs/
│   ├── architecture/
│   ├── development/
│   ├── research/
│   └── images/
├── docker/
├── scripts/
├── .github/workflows/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── README.md
```

Target structure; files will be created incrementally.

## 18. Installation

Prerequisites: Python 3.11+, Git and a development environment. Docker and Ollama are intended for later milestones.

```bash
git clone https://github.com/YOUR_USERNAME/InvariantX.git
cd InvariantX
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Initial development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install pydantic pytest ruff
```

Once the dependency file and tests exist:

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -v
ruff check .
ruff format --check .
```

Replace `YOUR_USERNAME` with the repository owner. Full application startup instructions will be added once components are operational.

## 19. Research and Evaluation

**Proposed research title:** An Evidence-Driven Multi-Agent AI Framework for Automated Secure Code Review and Vulnerability Assessment in Fintech Applications.

### Research questions

1. Does multi-agent specialization improve detection versus a single LLM?
2. Does independent verification reduce false positives?
3. Does security RAG improve classification and explanation quality?
4. Do domain-specific agents improve financial logic detection?
5. Does iterative remediation improve patch correctness without regressions?
6. What are the latency and computational trade-offs?

### Experimental configurations

| Configuration | Description |
|---|---|
| Baseline A | Conventional static analysis |
| Baseline B | Single-LLM code review |
| Experiment C | Multi-agent review without verification |
| Experiment D | Multi-agent review with verification |
| Experiment E | Complete framework with RAG and iterative remediation |

Use consistent benchmark splits, documented model settings and comparable resource budgets where possible.

### Evaluation metrics

| Metric | Purpose |
|---|---|
| Precision | Proportion of reported findings that are genuine |
| Recall | Proportion of known vulnerabilities detected |
| F1-score | Harmonic mean of precision and recall |
| False-positive rate | Proportion of negative cases incorrectly flagged |
| CWE accuracy | Correct applicable weakness mappings |
| Business logic detection rate | Detection of domain-specific defects |
| Remediation success rate | Patches resolving target defects |
| Regression pass rate | Preservation of expected behavior |
| Unsupported finding rate | Findings without sufficient evidence |
| Latency | Review execution time |
| Token consumption | Model usage per review |
| Agent iterations | Investigation and correction cycles |
| Resource utilization | CPU, GPU and memory usage |

### Benchmark sources

NIST SARD, Juliet Test Suite, OWASP Benchmark, authorized vulnerable applications, custom Python security cases and a custom financial logic benchmark. Cases will be selected according to supported language and available ground truth.

### InvariantX-Bench

Each proposed benchmark case contains source code, vulnerable or secure labels, documented requirements, business invariants, expected classification, ground-truth locations, reference remediation where available, reproduction tests and regression tests. Domains include payments, wallets, accounts, reconciliation, authentication and loan processing.

**Results:** No experimental performance results are available yet.

## 20. Roadmap

| Milestone | Deliverables | Status |
|---|---|---|
| v0.1.0 | Repository setup and code intelligence | In progress |
| v0.2.0 | Static analysis and structured findings | Planned |
| v0.3.0 | Local LLM and single-agent baseline | Planned |
| v0.4.0 | Security RAG and business logic assessment | Planned |
| v0.5.0 | Multi-agent orchestration | Planned |
| v0.6.0 | Remediation and independent verification | Planned |
| v0.7.0 | API and restricted execution infrastructure | Planned |
| v0.8.0 | GitHub integration and dashboard | Planned |
| v0.9.0 | Benchmarks and comparative experiments | Planned |
| v1.0.0 | Research and portfolio release | Planned |

- [x] Project conceptualization and initial scope
- [x] Proposed architecture and provisional technology stack
- [ ] Repository initialization
- [ ] Python AST parsing and repository ingestion
- [ ] Dependency and context extraction
- [ ] Static security scanning and finding schemas
- [ ] Local LLM and RAG integration
- [ ] Financial logic agent and orchestration
- [ ] Remediation, finding verification and regression testing
- [ ] Restricted execution environment
- [ ] FastAPI, GitHub integration and dashboard
- [ ] Benchmark development and comparative evaluation
- [ ] Research paper and stable release

## 21. Security Considerations

- Restricted execution, network disabled by default, non-root workloads.
- CPU, memory, storage and execution-time limits.
- Read-only source mounts and isolated temporary patch workspaces.
- Explicit tool authorization, structured output validation and bounded retries.
- Secret redaction, prompt injection defenses and audit trails.
- Human approval before remediation is applied.
- Docker isolation alone is not sufficient for arbitrary hostile workloads; further hardening is required before production deployment.

Use only on software you are authorized to assess.

## 22. Limitations

LLMs may make unsupported assumptions; static analysis cannot identify every runtime vulnerability; business logic analysis requires reliable specifications; tests have incomplete coverage; local models face context and resource limits; multi-agent workflows add latency. Initial language support is limited to Python. Formal security guarantees and compliance certification are outside scope.

## 23. Future Scope

Java and TypeScript support, interprocedural control-flow and data-flow analysis, code property graphs, incremental PR analysis, stateful invariant verification, property-based testing, symbolic execution, distributed workers, adaptive model routing, enterprise integrations and additional domain-specific agents.

## 24. Contributing

Use modular engineering practices, tests and clear documentation. Proposed branch conventions: `main`, `develop`, `feature/*`, `fix/*`, `experiment/*`, `docs/*`.

```text
feat: implement AST-based function extraction
fix: handle invalid source code syntax
test: add business invariant test cases
docs: document multi-agent workflow
refactor: improve shared agent state
ci: configure automated security checks
```

Submit changes through pull requests before merging into stable branches.

## 25. References

- [LangGraph](https://github.com/langchain-ai/langgraph)
- [Python AST](https://docs.python.org/3/library/ast.html)
- [Tree-sitter](https://tree-sitter.github.io/tree-sitter/)
- [Semgrep](https://semgrep.dev/)
- [Bandit](https://bandit.readthedocs.io/)
- [MITRE CWE](https://cwe.mitre.org/)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP API Security](https://owasp.org/www-project-api-security/)
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [FIRST CVSS](https://www.first.org/cvss/)
- [NIST SARD](https://samate.nist.gov/SARD/)
- [Qdrant](https://qdrant.tech/)
- [Ollama](https://ollama.com/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Docker](https://docs.docker.com/)

## 26. License

MIT is the proposed license. See the LICENSE file once the repository owner has selected and added it.

---

**Disclaimer:** InvariantX is a research-oriented engineering project for authorized defensive security assessment. AI-generated findings, severity assessments and patches require independent review before production use.

**InvariantX — Building trustworthy AI-driven software security through evidence, specialized reasoning and independent verification.**
