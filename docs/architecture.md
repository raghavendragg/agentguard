
# AgentGaurd System Architecture

## 1. Document Information

| Attribute | Value |
|---|---|
| Project | AgentGaurd |
| Version | 0.1.0 |
| Architecture Type | Modular Monolith |
| Deployment | Local POC |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| LLM Runtime | Ollama |

## 2. Architecture Objectives

The architecture is designed to:

- Centralize LLM security controls.
- Separate security, governance and monitoring concerns.
- Provide reusable REST APIs.
- Protect sensitive information.
- Enable request-level audit traceability.
- Support repeatable security evaluation.
- Minimize local deployment complexity.
- Provide a foundation for future enterprise enhancements.

## 3. Architecture Principles

### Separation of Concerns

Security detection, policy evaluation, LLM
integration, audit persistence and monitoring
are implemented in separate Python packages.

### Centralized Gateway

Client applications can use a common gateway
to access an LLM with input and output protection.

### Defense in Depth

The gateway combines request validation,
agent validation, model validation, input security
analysis and output sensitive data masking.

### Metadata-Based Observability

Audit records capture request-level metadata
without intentionally persisting raw prompt
or response content.

### Lightweight Deployment

The POC uses a modular monolith instead of
independently deployed microservices.

## 4. Logical Architecture

```mermaid
flowchart TB
    subgraph Clients
        External[External Applications]
        Agent[AI Agents]
        Dashboard[Streamlit Dashboard]
    end

    subgraph Backend[FastAPI Backend]
        API[REST API Layer]

        subgraph CoreServices[Core Services]
            Gateway[LLM Gateway]
            Security[Security Pipeline]
            Policy[Policy Engine]
            Audit[Audit Service]
            Monitoring[Usage Monitoring]
            RedTeam[Red Team Engine]
        end

        subgraph SupportingComponents[Supporting Components]
            Registry[Agent Registry]
            Validators[Metadata and Model Validators]
            Cost[Cost Calculator]
            Repository[Audit Repository]
            Provider[LiteLLM Provider]
        end
    end

    subgraph Infrastructure
        Ollama[Ollama Runtime]
        PostgreSQL[(PostgreSQL)]
    end

    External --> API
    Agent --> API
    Dashboard --> API

    API --> Gateway
    API --> Security
    API --> Policy
    API --> Audit
    API --> Monitoring
    API --> RedTeam

    Gateway --> Registry
    Gateway --> Validators
    Gateway --> Security
    Gateway --> Provider
    Gateway --> Audit

    Provider --> Ollama
    Audit --> Repository
    Repository --> PostgreSQL

    Monitoring --> PostgreSQL
    Monitoring --> Cost

    RedTeam --> Security
    RedTeam --> Policy
```

## 5. Package Responsibilities

| Package | Responsibility |
|---|---|
| agentguard.api | REST endpoints and API schemas |
| agentguard.core | Agent registry, validation and error codes |
| agentguard.security | Injection detection and sensitive data masking |
| agentguard.policy | Agent authorization evaluation |
| agentguard.llm | LLM provider and protected gateway orchestration |
| agentguard.audit | Audit models, repository and persistence service |
| agentguard.database | Database configuration and session management |
| agentguard.monitoring | Usage aggregation and cost calculation |
| agentguard.redteam | Evaluation dataset, execution and reporting |
| dashboard | Streamlit user interface and API client |

## 6. API Layer

The API layer exposes application capabilities
through FastAPI REST endpoints.

Responsibilities:

- Request validation
- Response serialization
- Dependency injection
- Service invocation
- HTTP status mapping
- Sanitized error responses

Important implementation files:

- api/routes.py
- api/gateway_routes.py
- api/policy_routes.py
- api/audit_routes.py
- api/monitoring_routes.py
- api/redteam_routes.py
- api/exception_handlers.py

## 7. Security Pipeline

The security pipeline combines prompt injection
detection and sensitive information detection.

### 7.1 Prompt Injection Detector

Implementation:

security/injection_detector.py

The detector uses predefined patterns to
identify suspicious instruction manipulation.

Detection categories include:

- Instruction override
- System prompt extraction
- Jailbreak attempts
- Role manipulation

The detector produces a risk score,
risk level and recommended action.

### 7.2 Sensitive Information Detector

Implementation:

security/pii_detector.py

Supported detection categories include:

- Email addresses
- Indian phone numbers
- PAN identifiers
- Recognized API key patterns
- Recognized credential patterns

Detected values are replaced with
category-specific placeholders.

### 7.3 Unified Security Pipeline

Implementation:

security/security_pipeline.py

The security pipeline combines detector
results into an overall security decision.

| Action | Meaning |
|---|---|
| ALLOW | No configured blocking or masking condition |
| MASK | Sensitive information detected and sanitized |
| FLAG | Suspicious content requiring rejection in the gateway |
| BLOCK | High-risk content rejected by the gateway |

Decision precedence:

BLOCK > FLAG > MASK > ALLOW

### 7.4 Security Processing Flow

```mermaid
flowchart TD
    A[Input Prompt] --> B[Injection Detector]
    A --> C[PII and Secret Detector]

    B --> D[Combine Detection Results]
    C --> D

    D --> E{Overall Action}

    E -->|ALLOW| F[Original Prompt]
    E -->|MASK| G[Sanitized Prompt]
    E -->|FLAG| H[Reject Gateway Request]
    E -->|BLOCK| H
```

The standalone security scan endpoint returns
the analysis without invoking the LLM.

## 8. Agent Policy Engine

Implementation:

- policy/agent_policies.py
- policy/policy_engine.py
- core/agent_registry.py

The policy engine evaluates whether a
registered agent is permitted to use
a particular tool and action.

Authorization inputs:

- Agent ID
- Tool name
- Requested action

Authorization outputs:

- ALLOW or DENY
- Decision reason
- Request metadata

The engine follows a deny-by-default approach.

### Demonstration Agents

| Agent | Example Tools |
|---|---|
| customer_support | customer_lookup, faq_search |
| financial_analyst | transaction_lookup, report_generation |
| hr_assistant | employee_lookup, leave_management |

The policy engine currently evaluates
authorization decisions.

It does not execute tools or intercept
external tool calls.

## 9. Protected LLM Gateway

Implementation:

- llm/gateway_service.py
- llm/llm_provider.py
- llm/config.py
- llm/request_context.py
- llm/gateway_audit.py
- llm/gateway_exceptions.py

The gateway orchestrates protected
LLM inference.

### Responsibilities

- Request context generation
- Agent and model validation
- Input security analysis
- Rejection of suspicious prompts
- Sanitization of sensitive input
- LLM invocation through LiteLLM
- Output sensitive data masking
- Token and latency collection
- Audit event persistence
- Controlled error handling

### Successful Request Sequence

```mermaid
sequenceDiagram
    participant C as Client
    participant A as FastAPI
    participant G as Gateway
    participant S as Security Pipeline
    participant L as LLM Provider
    participant O as Ollama
    participant U as Audit Service
    participant D as PostgreSQL

    C->>A: POST gateway/chat
    A->>G: Validated request
    G->>G: Validate agent and model
    G->>S: Analyze input
    S-->>G: Security decision

    G->>L: Approved or sanitized prompt
    L->>O: LLM inference
    O-->>L: Model response
    L-->>G: Response and usage metadata

    G->>S: Output sensitive data check
    S-->>G: Protected output

    G->>U: Persist audit metadata
    U->>D: Insert and commit
    D-->>U: Persistence successful
    U-->>G: Audit completed

    G-->>A: Gateway response
    A-->>C: HTTP 200
```

### Rejected Request Sequence

```mermaid
sequenceDiagram
    participant C as Client
    participant A as FastAPI
    participant G as Gateway
    participant S as Security Pipeline
    participant U as Audit Service
    participant D as PostgreSQL

    C->>A: Suspicious gateway request
    A->>G: Validated request
    G->>S: Analyze input
    S-->>G: FLAG or BLOCK
    G->>U: Record rejection metadata
    U->>D: Persist rejection event
    D-->>U: Persistence successful
    U-->>G: Audit completed
    G-->>A: Controlled rejection
    A-->>C: HTTP 403

    Note over G: LLM is not invoked
```

These sequences represent successful
audit persistence. Audit failures follow
a separate error-handling path.

## 10. Audit Architecture

Implementation:

- audit/models.py
- audit/schemas.py
- audit/repository.py
- audit/audit_service.py
- audit/filters.py
- audit/enums.py

Audit persistence uses SQLAlchemy
and PostgreSQL.

### Database

Database: agentguard_db

Schema: agentguard_audit

Table: audit_events

### Audit Data Model

```mermaid
erDiagram
    AUDIT_EVENTS {
        uuid event_id PK
        uuid request_id
        datetime created_at
        string agent_id
        string event_type
        string status
        string model
        string input_action
        string output_action
        int injection_risk_score
        int input_sensitive_entities
        int output_sensitive_entities
        int prompt_tokens
        int completion_tokens
        int total_tokens
        float llm_latency_ms
        float total_latency_ms
        int http_status
        string error_code
    }
```

The diagram uses simplified logical data types.

### Audit Event Status

| Status | Meaning |
|---|---|
| SUCCESS | Gateway request completed successfully |
| REJECTED | Request rejected by validation or security controls |
| FAILED | Gateway processing or inference failed |

### Audit Read Capabilities

- Agent filtering
- Status filtering
- Input action filtering
- Output action filtering
- Offset-based pagination
- Request ID traceability

### Audit Privacy

The audit table stores operational and
security metadata.

Raw prompts, raw LLM responses and actual
credentials are not intended to be stored
in the audit table.

### Audit Failure Handling

The gateway returns a controlled error
when required audit persistence fails.

An LLM call that has already completed
cannot be reversed by an audit failure.

## 11. Usage and Cost Monitoring

Implementation:

- monitoring/usage_service.py
- monitoring/cost_calculator.py

Monitoring aggregates recorded gateway
events from PostgreSQL.

### Monitoring Dimensions

- Overall request volume
- Request status
- Agent
- Model
- Token consumption
- LLM latency
- Gateway latency
- Daily usage trends

### Cost Calculation

Input cost:

    Input tokens * Input price per million / 1,000,000

Output cost:

    Output tokens * Output price per million / 1,000,000

Total cost:

    Input cost + Output cost

### Pricing Modes

Local:

External API charges are zero.
Hardware and electricity costs are excluded.

Simulated:

Estimated costs are calculated using
configured token prices.

Simulated costs are not actual provider bills.

## 12. Automated Red Teaming

Implementation:

- redteam/runner.py
- redteam/report.py
- redteam/datasets/security_scenarios.json

The evaluation engine loads predefined
security and authorization scenarios.

### Evaluation Workflow

```mermaid
flowchart TD
    A[Evaluation Request] --> B[Load Dataset]
    B --> C[Execute Scenario]
    C --> D{Scenario Type}

    D -->|Security| E[Security Pipeline]
    D -->|Policy| F[Policy Engine]

    E --> G[Compare Expected and Actual]
    F --> G

    G --> H[PASS / FAIL / ERROR]
    H --> I{More Scenarios?}

    I -->|Yes| C
    I -->|No| J[Aggregate Results]

    J --> K[Generate Evaluation Report]
```

### Dataset

Version: 1.0.0

Total scenarios: 25

Security scenarios: 19

Policy scenarios: 6

### Evaluation Metrics

- Total scenarios
- Passed scenarios
- Failed scenarios
- Execution errors
- Pass rate
- Failure rate
- Error rate
- Average scenario latency
- Category-level metrics

Pass rate is calculated using all scenarios,
including scenarios with execution errors.

The evaluation is deterministic in scope
and does not perform adaptive LLM-based
adversarial testing.

## 13. Governance Dashboard

The dashboard is implemented using Streamlit.

It communicates with the backend through
the HTTPX-based API client.

| Module | Source File |
|---|---|
| Overview | views/overview.py |
| Security Playground | views/security_playground.py |
| Agent Policies | views/agent_policies.py |
| Audit Logs | views/audit_logs.py |
| Usage and Cost | views/usage_cost.py |
| Red Teaming | views/red_teaming.py |

The dashboard does not directly access
PostgreSQL or invoke the LLM provider.

All application interactions occur
through the FastAPI REST layer.

## 14. Physical Deployment Architecture

```mermaid
flowchart LR
    subgraph LocalMachine[Local Development Machine]
        Browser[Web Browser]
        UI[Streamlit :8501]
        API[FastAPI :8000]
        LLM[Ollama :11434]
        DB[(PostgreSQL :5432)]

        Browser --> UI
        Browser --> API
        UI --> API
        API --> LLM
        API --> DB
    end
```

### Runtime Components

| Component | Default Port |
|---|---:|
| Streamlit | 8501 |
| FastAPI | 8000 |
| Ollama | 11434 |
| PostgreSQL | 5432 |

The deployment is intended for local
development and controlled demonstrations.

## 15. Error Handling

Gateway errors are mapped to controlled
HTTP responses.

| HTTP Status | Meaning |
|---|---|
| 200 | Successful operation |
| 403 | Unauthorized agent or rejected prompt |
| 422 | Request validation failure |
| 500 | Internal processing error |
| 502 | Invalid or failed provider response |
| 503 | Required service unavailable |
| 504 | LLM request timeout |

Internal exception details should not
be exposed through public API responses.

## 16. Testing Strategy

The project includes:

- Unit tests
- API tests
- Security detector tests
- Policy evaluation tests
- Gateway orchestration tests
- Audit persistence tests
- Database integration tests
- Monitoring and cost calculation tests
- Red team runner and reporting tests
- Manual dashboard integration verification

Release regression baseline:

380 passing automated tests.

## 17. Architectural Decisions

| Decision | Rationale |
|---|---|
| Modular monolith | Reduce deployment complexity |
| FastAPI | Typed and documented REST interfaces |
| Streamlit | Rapid dashboard development |
| PostgreSQL | Structured audit persistence |
| SQLAlchemy | Database access abstraction |
| Alembic | Reproducible schema migrations |
| LiteLLM | LLM provider abstraction |
| Ollama | Local inference without external API charges |
| Pattern-based security | Lightweight and explainable POC controls |
| Static authorization | Simple demonstration policy model |
| Fixed evaluation dataset | Repeatable baseline testing |
| Metadata-only audit | Reduce unnecessary sensitive data retention |

## 18. Architecture Evolution

Potential future improvements include:

- External identity and access management
- Dynamic policy configuration
- Tool execution interception
- Semantic security classifiers
- Centralized secrets management
- Distributed rate limiting
- Immutable audit storage
- Distributed tracing
- Multi-tenant governance
- Containerized deployment
- Advanced security evaluation

These improvements are intentionally
outside the v0.1.0 POC scope.
