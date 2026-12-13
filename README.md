# AgentGaurd

AI Agent Security & Governance Platform

## Overview

AgentGaurd is a Python-based AI security and governance platform designed to protect Large Language Model (LLM) applications and autonomous AI agents against security threats, unauthorized actions and sensitive data leakage.

The platform acts as a security gateway between AI applications and LLM providers.

## Key Features

- Rule-based prompt injection detection
- Jailbreak attempt detection
- Personally Identifiable Information (PII) detection and masking
- Secret and credential detection
- Unified input security pipeline
- Agent tool and action policy evaluation
- LLM gateway using LiteLLM
- Local LLM inference using Ollama
- Output security validation
- Token usage tracking
- Request latency monitoring
- Automated unit and API testing

## Architecture

```mermaid
flowchart TD
    A[AI Agent / Client] --> B[AgentGaurd FastAPI Gateway]
    B --> C[Agent Registration Validation]
    C --> D[Input Security Pipeline]
    D --> E{Security Decision}
    E -->|BLOCK or FLAG| F[Reject Request]
    E -->|ALLOW or MASK| G[LLM Provider]
    G --> H[LiteLLM]
    H --> I[Ollama - Qwen3]
    I --> J[Output Security Pipeline]
    J --> K[Security-Processed Response]
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Package Management | uv |
| API Framework | FastAPI |
| Data Validation | Pydantic |
| LLM Abstraction | LiteLLM |
| Local Inference | Ollama |
| Local LLM | Qwen3 1.7B |
| Testing | Pytest |
| Code Quality | Ruff |
| Version Control | Git and GitHub |

## Getting Started

### Prerequisites

- Python 3.12 or above
- uv
- Git
- Ollama

### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/agentguard.git
cd agentguard
```

Install project dependencies:

```bash
uv sync --locked
```

Configure environment variables:

```bash
cp .env.example .env
```

Start Ollama in a separate terminal if it is not already running:

```bash
ollama serve
```

Download the local model:

```bash
ollama pull qwen3:1.7b
```

Start the application:

```bash
uv run agentguard
```

Access Swagger UI:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application health check |
| POST | /api/v1/security/scan | Input security analysis |
| POST | /api/v1/policy/evaluate | Agent policy evaluation |
| POST | /api/v1/gateway/chat | Security-processed LLM interaction |

## Example Gateway Request

```json
{
  "agent_id": "customer_support",
  "prompt": "Explain artificial intelligence in two sentences."
}
```

## Testing

Execute the automated test suite:

```bash
uv run python -m pytest -v
```

Execute code quality checks:

```bash
uv run ruff check src tests
uv run ruff format --check src tests
```

## Development Roadmap

- [x] Milestone 1 – FastAPI Foundation
- [x] Milestone 2 – Prompt Injection Detection
- [x] Milestone 3 – Security REST API
- [x] Milestone 4 – PII and Secret Detection
- [x] Milestone 5 – Unified Security Pipeline
- [x] Milestone 6 – Agent Policy Engine
- [ ] Milestone 7 – LLM Gateway (implemented; final automated testing pending)
- [ ] Milestone 8 – PostgreSQL Audit Logging
- [ ] Milestone 9 – Cost and Usage Monitoring
- [ ] Milestone 10 – Automated Red-Teaming
- [ ] Milestone 11 – Security Dashboard
- [ ] Milestone 12 – Docker and Deployment

## Current Status

The project is under active development as a proof of concept.

- 42 automated tests previously passed.
- Seven manual gateway scenarios successfully validated.
- Additional automated gateway security tests are pending verification.

## Security Notice

AgentGaurd is currently a development-stage proof of concept. Its rule-based security detectors are not comprehensive production-grade security controls.

Agent authentication, trusted tool execution enforcement, persistent audit logging, advanced threat detection and production deployment hardening are planned enhancements.

Do not use real customer information, production credentials or confidential organizational data for development and testing.

## Author

Raghavendra G Goudar

## Project Vision

Build a modular, extensible AI security and governance platform that supports secure, observable and policy-controlled interactions between AI agents and large language models.