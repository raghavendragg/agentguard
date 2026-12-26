# Changelog

All notable changes to AgentGaurd are documented
in this file.

This project follows Semantic Versioning.

## [Unreleased]

### Added

- Neon PostgreSQL cloud database integration.
- Secure PostgreSQL connectivity with TLS verification.
- Environment-based database configuration.
- Groq LLM integration through LiteLLM.
- GPT OSS 20B demonstration model support.
- Provider-specific LLM configuration validation.
- Neon and Groq connectivity verification scripts.
- Model-aware simulated cost calculation.
- Regression tests for cloud configuration,
  model validation and cost calculation.

### Changed

- Extended the existing LLM provider to support
  both Ollama and Groq.
- Extended trusted model identifier validation.
- Enhanced usage monitoring and cost aggregation.
- Updated dashboard usage and cost presentation.
- Improved sanitized audit persistence diagnostics.
- Extended smoke tests for local and cloud modes.
- Applied Python formatting and type modernization.
- Updated deployment and limitations documentation.

### Verification

- Cloud functional tests: 6/6 passed.
- Cloud audit verification: 5/5 passed.
- Cloud usage and cost verification: 7/7 passed.
- Cloud smoke tests: 12/12 passed.
- Cloud dashboard modules: 6/6 verified.
- Cloud restart persistence: 6/6 passed.
- Local regression suite: passed.
- Local smoke tests: 12/12 passed.
- Local reconciliation: 4/4 passed.
- Local dashboard modules: 6/6 verified.
- Local dashboard reconciliation: 3/3 passed.
- Cloud-local database isolation: 3/3 passed.
- Independent Neon SQL verification: passed.

### Known Limitations

- Simulated pricing does not represent actual billing.
- Cloud inference requires external service availability.
- Intermittent database connectivity failures have
  been observed during development.
- Only synthetic demonstration data is permitted.
- Pattern-based security detection remains limited.
- Private hosted dashboard is verified; stakeholder onboarding remains pending.

### Deployment Status

Local and cloud service integrations have been
validated with locally hosted FastAPI and Streamlit.

Render FastAPI deployment and basic API access protection are verified. Private hosted Streamlit is deployed and verified; stakeholder onboarding remains pending.

The application version remains v0.1.0.
The proposed cloud release is v0.2.0.

---

### Added

- Environment-aware API security configuration for local and cloud deployment.
- Shared API key authentication middleware.
- Request body size validation for declared and streamed request bodies.
- In-memory sliding-window gateway rate limiter.
- Groq output token ceiling validation.
- Server-side dashboard API authentication.
- Authenticated cloud smoke-test execution.
- Automated tests for authentication, rate limiting, request protection, dashboard integration and endpoint restrictions.

### Changed

- Introduced an application factory for environment-specific FastAPI configuration.
- Disabled Swagger, ReDoc and OpenAPI endpoints in cloud mode.
- Preserved unauthenticated local development workflows.
- Improved dashboard handling of authentication, request size and rate-limit errors.
- Updated environment configuration examples.

### Security

- Restricted unauthenticated cloud access to the public health endpoint.
- Implemented constant-time API key comparison.
- Prevented automatic redirects in authenticated dashboard API requests.
- Verified Neon client-side TLS and certificate validation.
- Verified credential exclusion from tracked and non-ignored project files.

### Verification

- Combined targeted regression suite: 102 tests passed.
- Live cloud endpoint restrictions: 41/41 checks passed.
- Cloud security verification: 40/40 checks passed.
- Authenticated cloud smoke test: 12/12 scenarios passed.
- Local backward compatibility smoke test: 12/12 scenarios passed.
- Local dashboard verification: 6/6 modules passed.
- Cloud restoration verification: 11/11 checks passed.
- Independent Neon isolation verification: 5/5 checks passed.
- DNS connectivity recovery: 5/5 checks passed.

Local and cloud environment compatibility was verified without changing the cloud monitoring baseline during backward compatibility testing.

### Hosted Backend Deployment (13.5)

- Deployed FastAPI to Render using native Python, locked uv dependencies and a single Uvicorn worker.
- Configured HTTPS, public health checks and secret environment variables.
- Verified hosted authentication, request limits, disabled documentation, Neon audit persistence and Groq inference.
- Preserved local operation; no application version bump or new database migration for this deployment.
- Added consolidated Render verification evidence and deployment documentation.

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

Remote smoke duration: 4.67 seconds. Three red-team findings remain. Simulated pricing is not actual billing. At the 13.5 closure, hosted Streamlit deployment was next; the proposed v0.2.0 release is not yet published.

---

### Hosted Dashboard Deployment (13.6)

- Deployed the private Streamlit Community Cloud dashboard from `feature/cloud-deployment`, code commit `72fe906`, using Python 3.12 and pinned dashboard dependencies.
- Added cloud-aware health timeout and environment label; preserved local operation with explicit loopback binding.
- Configured server-side shared API key and HTTPS backend access; verified missing-key fail-closed behavior and restricted anonymous access.
- Verified all six modules, hosted independence, audit persistence and exact simulated cost reconciliation.
- Recovered missing current-run gateway evidence through controlled protected requests; no application code fix or redeployment was required for recovery. Original cause remains unconfirmed.
- Added [sanitized Streamlit verification evidence](docs/demo/streamlit-verification.json).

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

Documentation and Git closure precede milestone 13.7. Stakeholder onboarding and the proposed v0.2.0 release remain pending.

---

### Hosted End-to-End POC Acceptance (13.7)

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

## [0.1.0] - Initial POC Release

AgentGaurd v0.1.0 introduces a locally deployable
AI Agent Security and Governance platform.

### Added

#### Application Foundation

- Modular Python application architecture.
- FastAPI REST API framework.
- Pydantic request and response validation.
- uv-based dependency management.
- Application health endpoint.
- Interactive OpenAPI documentation.

#### Prompt Security

- Pattern-based prompt injection detection.
- Jailbreak attempt detection.
- Instruction override detection.
- System prompt extraction detection.
- Role manipulation detection.
- Risk scoring and security classification.
- ALLOW, MASK, FLAG and BLOCK decisions.

#### Sensitive Data Protection

- Email address detection and masking.
- Indian phone number detection and masking.
- PAN detection and masking.
- Supported API credential detection.
- Sensitive data placeholder substitution.
- Combined input security pipeline.
- Sensitive output masking.

#### Agent Governance

- Static agent registry.
- Agent-specific tool permissions.
- Agent-specific action permissions.
- Authorization evaluation API.
- ALLOW and DENY policy decisions.

Predefined demonstration agents:

- customer_support
- financial_analyst
- hr_assistant

#### Protected LLM Gateway

- Centralized LLM request processing.
- LiteLLM provider integration.
- Local Ollama integration.
- Qwen3 1.7B model support.
- Input and output security analysis.
- Suspicious request rejection.
- Token usage tracking.
- Request latency tracking.
- Unique request correlation identifiers.
- Structured gateway error handling.

#### Audit and Persistence

- PostgreSQL-backed audit storage.
- SQLAlchemy database integration.
- Alembic schema migrations.
- Request-level audit metadata.
- SUCCESS, REJECTED and FAILED statuses.
- Audit event filtering and pagination.
- Request ID-based audit retrieval.

#### Usage and Cost Monitoring

- Gateway request statistics.
- Security decision statistics.
- Token consumption metrics.
- Agent-level usage reporting.
- Model-level usage reporting.
- Daily usage trends.
- Average latency metrics.
- Local and simulated API cost calculation.
- CSV usage report exports.

#### Automated Red Teaming

- Repeatable security evaluation framework.
- Dataset containing 25 predefined scenarios.
- Six security evaluation categories.
- Security pipeline evaluation.
- Agent policy evaluation.
- Scenario-level evaluation results.
- Category-level performance metrics.
- Security findings and execution error reporting.
- JSON evaluation report export.

#### Governance Dashboard

Six integrated Streamlit dashboard modules:

1. Overview
2. Security Playground
3. Agent Policies
4. Audit Logs
5. Usage & Cost
6. Red Teaming

#### Testing and Quality

- Unit and API regression tests.
- PostgreSQL integration tests.
- Security pipeline tests.
- Agent policy tests.
- LLM provider and gateway tests.
- Audit and monitoring tests.
- Red team evaluation tests.
- Ruff linting and formatting.
- End-to-end demonstration smoke tests.

#### Documentation

- Project README.
- System architecture documentation.
- Installation and configuration guide.
- REST API reference.
- POC limitations documentation.
- End-to-end demonstration guide.
- Historical red team baseline report.
- Final release red team evaluation report.
- Environment configuration template.

### Release Verification

| Metric | Result |
|---|---:|
| Regression tests passed | 380 |
| Demonstration smoke tests passed | 12/12 |
| REST API endpoints | 13 |
| Dashboard modules | 6 |
| Configured agents | 3 |
| Red team scenarios | 25 |
| Red team categories | 6 |

### Security Evaluation Results

| Metric | Previous Baseline | Final Verification |
|---|---:|---:|
| Total scenarios | 25 | 25 |
| Passed | 24 | 22 |
| Failed | 1 | 3 |
| Execution errors | 0 | 0 |
| Pass rate | 96% | 88% |

The final evaluation recorded three security
findings and zero execution errors.

The security evaluation pass rate decreased
by eight percentage points compared with the
previously observed baseline.

These results represent performance against
a fixed evaluation dataset, not comprehensive
security coverage.

See:

- [Historical baseline](docs/demo/redteam-baseline.json)
- [Final release report](docs/demo/redteam-release-v0.1.0.json)
- [Known limitations](docs/limitations.md)

### Known Limitations

- Pattern-based prompt injection detection.
- Pattern-based sensitive data detection.
- Possible false positives and false negatives.
- Static agent authorization policies.
- No trusted agent authentication.
- No external tool execution enforcement.
- Single-turn LLM interactions.
- No immutable audit storage.
- Local or simulated cost calculation.
- Fixed security evaluation dataset.
- No production-scale security validation.

### Release Scope

AgentGaurd v0.1.0 is a locally deployable
functional proof of concept.

It is not intended to serve as a standalone
production-grade security boundary.

### Planned Next Milestone

Cloud deployment and stakeholder testing:

- Streamlit Community Cloud deployment.
- Cloud-hosted FastAPI backend.
- Cloud PostgreSQL integration.
- Cloud LLM provider integration.
- Basic API access protection.
- Cloud secret management.
- End-to-end cloud verification.
- Restricted stakeholder access.

Cloud deployment is not included in v0.1.0.

### Future Enhancements

- Semantic security detection.
- Trusted agent identity.
- Dynamic policy management.
- Actual tool execution enforcement.
- Advanced red team evaluation.
- Rate limiting and token budgets.
- Immutable audit trails.
- Distributed observability.
- Enterprise deployment capabilities.

---

[0.1.0]: https://github.com/raghavendragg/agentguard/releases/tag/v0.1.0
