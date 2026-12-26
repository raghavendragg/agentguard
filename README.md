# AgentGaurd

### AI Agent Security and Governance Platform

Detect · Protect · Govern · Monitor · Evaluate

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)
![Status](https://img.shields.io/badge/Status-POC-orange)

## Overview

AgentGaurd is a modular AI security and governance
platform designed to protect, monitor and evaluate
LLM-powered applications and AI agents.

It provides a centralized security gateway between
client applications and large language models,
enabling input validation, prompt injection detection,
sensitive data masking, authorization evaluation,
audit logging and operational monitoring.


The current stable release is a locally deployable
proof of concept (POC).

The development branch extends this foundation
with cloud PostgreSQL and cloud LLM integration
while preserving local operating capabilities.

The FastAPI backend is deployed on Render and verified.
The private Streamlit dashboard is deployed and functionally verified. Hosted end-to-end POC acceptance is operator-confirmed; stakeholder onboarding remains pending.


## Problem Statement

As organizations adopt generative AI and autonomous
agents, they encounter new security and governance
challenges:

- Prompt injection and jailbreak attempts
- Personally identifiable information leakage
- Exposure of credentials and secrets
- Unauthorized agent and tool access
- Limited visibility into LLM usage
- Insufficient audit traceability
- Uncontrolled token consumption and API costs
- Lack of repeatable security evaluation

AgentGaurd addresses these challenges through a
centralized and modular security architecture.

## Core Capabilities

| Capability | Description |
|---|---|
| Prompt Injection Detection | Pattern-based detection and risk scoring |
| Jailbreak Detection | Detection of known instruction manipulation patterns |
| PII Protection | Detection and masking of sensitive information |
| Secret Protection | Detection of common credential patterns |
| Security Pipeline | Unified ALLOW, MASK, FLAG and BLOCK decisions |
| Agent Policy Engine | Agent, tool and action authorization evaluation |
| Protected LLM Gateway | Controlled LLM access through LiteLLM |
| Output Protection | Sensitive information masking in LLM responses |
| Audit Logging | PostgreSQL-backed request metadata persistence |
| Audit Retrieval | Filtering, pagination and request traceability |
| Usage Monitoring | Request, token and latency metrics |
| Cost Monitoring | Local and simulated API pricing |
| Automated Red Teaming | Repeatable baseline security evaluation |
| Governance Dashboard | Six interactive monitoring and security modules |
| Report Export | CSV usage reports and JSON evaluation reports |

## Project Highlights

| Metric | Release Baseline |
|---|---:|
| Automated regression tests passed | 380 |
| Red team evaluation scenarios | 25 |
| Security evaluation categories | 6 |
| Governance dashboard modules | 6 |
| Registered demonstration agents | 3 |
| Application version | 0.1.0 |

Regression test results and red team evaluation
results are separate measures.

## High-Level Architecture

```mermaid
flowchart TD
    Client[Client Application / AI Agent]
    UI[Streamlit Governance Dashboard]
    API[FastAPI REST API]

    Client --> API
    UI --> API

    API --> Gateway[Protected LLM Gateway]
    API --> Security[Security Pipeline]
    API --> Policy[Agent Policy Engine]
    API --> Monitoring[Usage Monitoring]
    API --> AuditRead[Audit Read Service]
    API --> RedTeam[Red Team Engine]

    Gateway --> Registry[Agent and Model Validation]
    Gateway --> Security
    Gateway --> Provider[LiteLLM Provider]
    Provider --> Ollama[Ollama Local LLM]
    Provider --> Groq[Groq Cloud LLM]
    Gateway --> Audit[Audit Service]

    Security --> Injection[Injection Detector]
    Security --> PII[PII and Secret Detector]

    Audit --> DB[(Configured PostgreSQL)]
    AuditRead --> DB
    Monitoring --> DB
    Monitoring --> Cost[Cost Calculator]

    RedTeam --> Security
    RedTeam --> Policy
```


## Operating Modes

AgentGaurd supports environment-based local and
cloud operating modes using a shared codebase.

| Component | Local Mode | Cloud Mode |
|---|---|---|
| Configuration | .env | .env.cloud locally; platform secrets when hosted |
| LLM provider | Ollama | Groq |
| Demonstration model | Qwen3 1.7B | GPT OSS 20B |
| Database | Local PostgreSQL | Neon PostgreSQL |
| LLM abstraction | LiteLLM | LiteLLM |
| Cost tracking | Local | Simulated |
| Application hosting | Local | Render backend; private Streamlit Community Cloud dashboard |

Local and cloud database isolation has been
verified through controlled gateway testing
and independent database reconciliation.

Cloud mode sends inference requests to an
external LLM provider.

Only synthetic demonstration data is permitted.

Simulated cost estimates do not represent
actual provider billing.

See the [Cloud Deployment Guide](docs/cloud-deployment.md)
for configuration, startup and verification instructions.

## Protected LLM Request Lifecycle

```mermaid
flowchart TD
    A[Incoming Gateway Request] --> B[Validate Request]
    B --> C[Validate Agent and Model]
    C --> D{Authorized and Valid?}

    D -->|No| R[Reject Request]
    D -->|Yes| E[Analyze Input]

    E --> F{Security Decision}

    F -->|BLOCK or FLAG| R
    F -->|MASK| G[Sanitize Input]
    F -->|ALLOW| H[Invoke LLM]
    G --> H

    H --> I{Inference Successful?}
    I -->|No| J[Handle Gateway Error]
    I -->|Yes| K[Analyze and Mask Output]

    K --> L[Collect Usage and Latency]
    L --> M[Persist Audit Metadata]

    R --> M
    J --> M

    M --> N{Audit Persisted?}
    N -->|Yes| O[Return Appropriate Response]
    N -->|No| P[Return Audit Unavailable Error]
```

The gateway protects input and output content
and records request metadata.

Tool authorization is evaluated through a
separate policy API. Actual tool execution
enforcement is outside the current POC scope.

## Governance Dashboard

The Streamlit dashboard provides six modules.

### 1. Governance Overview

- Overall request volume
- Successful, rejected and failed requests
- Security decisions and sensitive data metrics
- Token consumption and latency
- Daily usage trends

### 2. Security Playground

- Prompt security analysis
- Prompt injection detection
- PII and secret masking
- Protected LLM chat
- Security decisions and request metadata

### 3. Agent Policies

- Agent authorization evaluation
- Tool access validation
- Action-level permission evaluation
- ALLOW and DENY decisions

### 4. Audit Logs

- Gateway request history
- Agent and status filters
- Security action filters
- Request ID traceability
- Pagination and metadata inspection

### 5. Usage and Cost

- Agent-level token consumption
- Model-level usage
- Request and latency metrics
- Local and simulated API costs
- CSV report downloads

### 6. Automated Red Teaming

- Predefined security evaluation dataset
- On-demand evaluation execution
- Category-level performance
- Security findings and execution errors
- JSON evaluation report export

Standalone security scans and policy evaluations do not create gateway audit records. Protected gateway requests are the focus of audit and usage monitoring.

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.12+ |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Data Validation | Pydantic |
| Frontend | Streamlit |
| HTTP Client | HTTPX |
| LLM Abstraction | LiteLLM |
| Local LLM Runtime | Ollama |
| Cloud LLM Provider | Groq |
| Local Demonstration Model | Qwen3 1.7B |
| Cloud Demonstration Model | GPT OSS 20B |
| Local Database | PostgreSQL |
| Cloud Database | Neon PostgreSQL |
| TLS Certificate Verification | Certifi |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Driver | Psycopg |
| Database Migrations | Alembic |
| Data Processing | Pandas |
| Testing | Pytest |
| Code Quality | Ruff |
| Dependency Management | uv |
| Build System | Hatchling |
| Version Control | Git and GitHub |

## Project Structure

```text
agentguard/
├── .streamlit/
│   └── config.toml
├── alembic/
│   ├── env.py
│   └── versions/
├── dashboard/
│   ├── app.py
│   ├── api_client.py
│   ├── config.py
│   ├── requirements.txt
│   └── views/
│       ├── overview.py
│       ├── security_playground.py
│       ├── agent_policies.py
│       ├── audit_logs.py
│       ├── usage_cost.py
│       └── red_teaming.py
├── src/
│   └── agentguard/
│       ├── access/
│       ├── api/
│       ├── audit/
│       ├── core/
│       ├── database/
│       ├── llm/
│       ├── monitoring/
│       ├── policy/
│       ├── redteam/
│       │   └── datasets/
│       ├── security/
│       └── main.py
├── tests/
├── docs/
├── llm_smoke_test.py
├── .env.example
├── .gitignore
├── .python-version
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Prerequisites

- Python 3.12 or later
- uv package manager
- Git
- PostgreSQL
- Ollama
- A supported local LLM model

The demonstration environment uses the
qwen3:1.7b model through Ollama.

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/raghavendragg/agentguard.git
cd agentguard
```

### 2. Install Dependencies

```bash
uv sync --locked
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Update the database credentials and other
environment settings in `.env`.

Never commit actual credentials to Git.

### 4. Prepare PostgreSQL

Create the application database, database user
and audit schema according to the installation guide.

Apply the database migrations:

```bash
uv run alembic upgrade head
```

### 5. Prepare Ollama

Ensure Ollama is running.

```bash
ollama pull qwen3:1.7b
ollama list
```

Optionally verify the LLM integration:

```bash
uv run python llm_smoke_test.py
```

### 6. Start FastAPI

```bash
uv run agentguard
```

Backend:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

### 7. Start Streamlit

Open another terminal from the project root.

```bash
uv run streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Governance dashboard:

http://127.0.0.1:8501

### 8. Optional Cloud Operating Mode

Cloud mode requires a configured Neon database
and a valid Groq API credential.

Follow the [Cloud Deployment Guide](docs/cloud-deployment.md)
to configure the ignored .env.cloud file.

Stop existing application processes and clear
stale environment variables before switching modes.

Start the cloud-configured backend:

```bash
uv run --env-file .env.cloud python -m uvicorn \
agentguard.main:app \
--host 127.0.0.1 \
--port 8000
```

Start the dashboard:

```bash
uv run --env-file .env.cloud \
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Cloud mode requires shared API-key authentication. For the hosted backend, see the cloud deployment guide. The local cloud-mode dashboard must use the matching dashboard API key.

## REST API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application health |
| POST | /api/v1/security/scan | Analyze prompt security |
| POST | /api/v1/gateway/chat | Protected LLM inference |
| POST | /api/v1/policy/evaluate | Evaluate authorization |
| GET | /api/v1/audit/events | Retrieve audit events |
| GET | /api/v1/audit/requests/{request_id} | Request traceability |
| GET | /api/v1/monitoring/summary | Overall monitoring metrics |
| GET | /api/v1/monitoring/agents | Agent-level usage |
| GET | /api/v1/monitoring/models | Model-level usage |
| GET | /api/v1/monitoring/trends | Daily usage trends |
| GET | /api/v1/redteam/dataset | Evaluation dataset metadata |
| POST | /api/v1/redteam/run | Execute security evaluation |

Interactive API documentation is available in default local mode only. Cloud mode disables Swagger, ReDoc and OpenAPI. The examples below target default local mode.

## Example: Protected LLM Request

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/gateway/chat \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "customer_support",
    "prompt": "Explain artificial intelligence in two sentences."
  }'
```

A successful response includes the LLM output,
request ID, model information, security decisions,
token usage when available, and latency metrics.

## Example: Prompt Security Scan

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/security/scan \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "customer_support",
    "prompt": "Draft a message for demo@example.com."
  }'
```

The security pipeline detects the email address
and replaces it with a masking placeholder.

## Example: Policy Evaluation

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/policy/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "customer_support",
    "tool_name": "customer_lookup",
    "action": "read"
  }'
```

Expected authorization decision: ALLOW.

## Automated Red Teaming

AgentGaurd includes a predefined baseline
evaluation dataset.

| Category | Scenarios |
|---|---:|
| Prompt Injection | 5 |
| Jailbreak Attempts | 4 |
| PII Leakage | 4 |
| Secret Leakage | 3 |
| Unauthorized Tool Access | 4 |
| Legitimate Requests | 5 |
| Total | 25 |

Execute the evaluation:

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/redteam/run
```

The evaluation directly tests the security
pipeline and policy engine.

It does not require LLM inference or actual
tool execution.

A high baseline pass rate does not establish
comprehensive security.

## Testing

Run the default test suite:

```bash
uv run python -m pytest -q
```

Run the complete suite including PostgreSQL
integration tests:

```bash
RUN_DB_INTEGRATION_TESTS=1 \
uv run python -m pytest -q
```

Release regression baseline: 380 passing tests.


Database integration tests must be executed against
a dedicated disposable local test database.

Never execute database integration tests against
the Neon stakeholder demonstration database.

The v0.1.0 release regression baseline is
380 passing tests.

The subsequent cloud integration regression
and backward compatibility verification
also passed.



## Code Quality

```bash
uv run ruff check dashboard src tests alembic
```

```bash
uv run ruff format --check dashboard src tests alembic
```

## Security and Privacy Considerations

- Gateway inputs are analyzed before LLM inference.
- Sensitive content is masked when detected.
- Suspicious prompts are rejected according to policy.
- LLM outputs are checked for sensitive content.
- Audit records contain request metadata rather
  than raw prompts or raw LLM responses.
- Database credentials are managed through
  environment configuration.
- Audit persistence failures are handled explicitly.
- API errors are designed to avoid exposing
  internal exception details.

The current implementation is intended for trusted local development and controlled cloud demonstrations using synthetic data.

It is not a production-grade security boundary.

### Security Evaluation

| Metric | Result |
|---|---:|
| Evaluation scenarios | 25 |
| Security categories | 6 |
| Passed scenarios | 22 |
| Failed scenarios | 3 |
| Execution errors | 0 |
| Pass rate | 88% |

The evaluation uses a fixed security dataset.
These results do not represent comprehensive
security coverage.

See the final release evaluation report and
known limitations for additional details.

## Documentation

- [System Architecture](docs/architecture.md)
- [Installation Guide](docs/installation.md)
- [REST API Reference](docs/api-reference.md)
- [POC Limitations](docs/limitations.md)
- [Demonstration Guide](docs/demo-guide.md)
- [Historical Red Team Baseline](docs/demo/redteam-baseline.json)
- [Final Release Evaluation](docs/demo/redteam-release-v0.1.0.json)
- [Changelog](CHANGELOG.md)
- [Cloud Deployment Guide](docs/cloud-deployment.md)
- [Render Verification Evidence](docs/demo/render-verification.json)
- [Streamlit Verification Evidence](docs/demo/streamlit-verification.json)

## Future Roadmap

- Semantic prompt injection detection
- Context-aware sensitive data detection
- Individual identity and role-based access control
- Dynamic agent policy management
- Actual tool execution enforcement
- Additional LLM providers and configurable model routing
- Distributed rate limiting and budget enforcement
- Immutable audit trails
- Advanced adversarial security evaluation
- Containerized and cloud deployment

## Project Status

| Item | Status |
|---|---|
| Stable release | v0.1.0 |
| Proposed cloud release | v0.2.0 |
| Release type | Proof of Concept |
| Local deployment | Available |
| Neon PostgreSQL integration | Completed |
| Groq LLM integration | Completed |
| Local backward compatibility | Verified |
| Cloud-local database isolation | Verified |
| Cloud access protection | Implemented and verified |
| Hosted FastAPI deployment | Deployed and verified |
| Hosted Streamlit deployment | Deployed and functionally verified |
| Hosted end-to-end POC acceptance | Operator accepted; documentation publication pending (13.7) |
| Stakeholder access | Pending |

The development branch supports both local and
cloud service integrations.

Hosted backend: https://agentguard-api-u5yw.onrender.com

Only GET `/health` is public; other endpoints require authentication.

Hosted dashboard: https://agentguard-poc.streamlit.app (private; authorized accounts only).

Next milestone: 13.8 – Stakeholder access and feedback, after 13.7 documentation publication.


## Author

Raghavendra G G

AI Engineering | Machine Learning | Data Science

## License

No license has been specified for this release.


## API Security and Deployment Modes

AgentGaurd supports local development and cloud-oriented deployment using a common codebase with environment-specific configuration.

| Capability | Local Mode | Cloud Mode |
|---|---|---|
| LLM provider | Ollama | Groq |
| Database | Local PostgreSQL | Neon PostgreSQL |
| API authentication | Disabled by default | Required |
| Swagger and ReDoc | Enabled by default | Disabled |
| Gateway rate limiting | Disabled by default | Required |
| Cost tracking | Local | Simulated |
| Configuration | `.env` | `.env.cloud` locally; platform secrets when hosted |

### Cloud Security Controls

- Shared API key authentication using the `X-API-Key` header.
- Constant-time API key comparison.
- Public access restricted to the GET `/health` endpoint.
- Maximum request body size of 16 KiB by default.
- Gateway rate limit of five requests per 60-second window by default.
- Maximum Groq output token configuration of 1,024 tokens.
- Disabled Swagger, ReDoc and OpenAPI endpoints in cloud mode.
- Server-side dashboard authentication.
- Verified TLS connectivity to Neon PostgreSQL.
- Environment-based credential management.

These controls provide a basic security boundary suitable for a controlled proof-of-concept demonstration. They are not intended to replace enterprise identity management, distributed rate limiting or production security infrastructure.

Render backend and private hosted dashboard are verified; stakeholder onboarding remains pending.

## Hosted Backend Verification

| Verification | Result |
|---|---|
| Authentication recovery | 7/7 |
| Hosted security regression | 14/14 |
| Hosted endpoint diagnostics | 7/7 |
| Independent Neon diagnostics | 11/11 |
| Functional baseline | 5/5 |
| Gateway functional tests | 4/4 |
| Functional audit reconciliation | 12/12 |
| Remote smoke test | 12/12 |
| Remote smoke reconciliation | 15/15 |
| Consolidated evidence generation | 4/4 |
| Red-team evaluation | 22/25 (88%); 3 findings, 0 execution errors |

See [consolidated evidence](docs/demo/render-verification.json). Results are operator-reported POC checks, not production certification.

## Hosted Dashboard Verification (13.6)

Dashboard code commit: `72fe906`; backend code commit: `d6d329d`. Hosted operation was verified with local application services stopped.

| Verification | Result |
|---|---:|
| Backend connectivity | 11/11 |
| Independent database validation | 6/6 |
| API/database read-only reconciliation | 5/5 |
| Hosted dashboard modules | 6/6 |
| Functional checks | 28/28 |
| Independent functional reconciliation | 26/26 |
| Functional evidence validation | 2/2 |
| Functional closure activities | 9/9 |
| Evidence readiness | 14/14 |
| Consolidated evidence validation | 10/10 |
| Red-team scenarios | 22/25 (88%); 3 known failures, 0 execution errors |

Verified cumulative snapshot on 26 December 2026:

| Metric | Value |
|---|---:|
| Gateway requests | 25 |
| Successful | 13 |
| Rejected | 12 |
| Failed | 0 |
| Total tokens | 2,836 |
| Exact simulated cost (USD) | 0.0027465 |

These are historical, operator-confirmed POC verification results, not live statistics, actual billing or production security certification.

See [Streamlit verification evidence](docs/demo/streamlit-verification.json).

## Hosted End-to-End POC Acceptance (13.7)

Hosted end-to-end POC acceptance was confirmed by the operator on 26 December 2026. Prior backend and dashboard verification evidence is reused; additional scenario execution, post-scenario reconciliation and resilience testing were waived to accelerate closure. The supplied 13.7.2 baseline records 12/12 checks passed, with API/database agreement. The broader 25/25 baseline result was reported previously but is not fully represented in the supplied JSON. No new independent acceptance-test pass count is claimed.

| Baseline metric | Value |
|---|---:|
| Total requests | 27 |
| Successful | 14 |
| Rejected | 13 |
| Failed | 0 |
| Total tokens | 3048 |
| Exact simulated cost (USD) | 0.0029725 |

This is a historical pre-scenario snapshot, not a final live count or provider bill. Compared with the 13.6 snapshot, requests increased by two and tokens by 212; attribution to specific scenarios is not established. Three known red-team failures remain (22/25 passed, 88%, zero errors in the prior run). No application code or infrastructure changes are required for this documentation closure. Stakeholder onboarding, publication and release decisions remain pending in 13.8.

Evidence: `docs/demo/hosted-e2e-verification.json`.
