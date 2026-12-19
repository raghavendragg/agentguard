
# Changelog

All notable changes to AgentGaurd will be documented
in this file.

This project follows Semantic Versioning.

## [0.1.0] - Initial POC Release

The initial release of AgentGaurd introduces a
locally deployable AI Agent Security and Governance
platform.

### Added

#### Application Foundation

- Python-based modular application architecture.
- FastAPI REST API framework.
- Pydantic request and response validation.
- uv-based dependency and environment management.
- Application health endpoint.
- Interactive OpenAPI documentation.

#### Prompt Security

- Pattern-based prompt injection detection.
- Jailbreak attempt detection.
- Instruction override detection.
- System prompt extraction detection.
- Role manipulation detection.
- Risk scoring and security classification.
- ALLOW, MASK, FLAG and BLOCK security decisions.

#### Sensitive Data Protection

- Email address detection and masking.
- Indian phone number detection and masking.
- PAN detection and masking.
- Supported API credential detection.
- Sensitive data placeholder substitution.
- Combined prompt security analysis pipeline.

#### Agent Governance

- Static agent registry.
- Agent-specific tool permissions.
- Agent-specific action permissions.
- Authorization evaluation API.
- ALLOW and DENY policy decisions.
- Three predefined demonstration agents:
  - customer_support
  - financial_analyst
  - hr_assistant

#### Protected LLM Gateway

- Centralized LLM request handling.
- LiteLLM provider integration.
- Local Ollama integration.
- Qwen3 1.7B model support.
- Input security validation.
- Suspicious request rejection.
- Sensitive input masking.
- Sensitive output masking.
- Token usage tracking.
- Request latency tracking.
- Unique request correlation identifiers.
- Structured gateway error handling.

#### Audit and Persistence

- PostgreSQL-backed audit storage.
- SQLAlchemy database integration.
- Alembic schema migrations.
- Request-level audit metadata.
- Successful, rejected and failed request statuses.
- Audit event filtering.
- Request ID-based audit retrieval.
- Paginated audit read APIs.

#### Usage and Cost Monitoring

- Gateway request statistics.
- Security decision statistics.
- Input and output token consumption.
- Agent-level usage reporting.
- Model-level usage reporting.
- Daily usage trends.
- Average latency metrics.
- Local and simulated cost calculation.
- Monitoring REST APIs.

#### Automated Red Teaming

- Repeatable security evaluation framework.
- Baseline dataset containing 25 scenarios.
- Six security evaluation categories.
- Security pipeline evaluation.
- Agent policy evaluation.
- Scenario-level pass and fail results.
- Category-level evaluation metrics.
- Security findings and execution error reporting.
- JSON evaluation report export.

#### Governance Dashboard

- Streamlit-based governance dashboard.
- Overview module.
- Security Playground module.
- Agent Policies module.
- Audit Logs module.
- Usage and Cost module.
- Red Teaming module.
- CSV usage report downloads.
- JSON security evaluation report downloads.

#### Testing and Quality

- Unit and API regression tests.
- PostgreSQL integration tests.
- LLM provider and gateway tests.
- Security pipeline tests.
- Agent policy tests.
- Audit and monitoring tests.
- Red team evaluation tests.
- Ruff linting and formatting.
- End-to-end demonstration smoke test
  containing 12 verification scenarios.

#### Documentation

- Professional project README.
- System architecture documentation.
- Installation and configuration guide.
- REST API reference.
- POC limitations documentation.
- End-to-end demonstration playbook.
- Baseline red team evaluation report.
- Environment configuration template.

### Verification Baseline

- Regression tests: 380 previously passed.
- Demonstration smoke test scenarios: 12.
- REST API endpoints: 13.
- Governance dashboard modules: 6.
- Predefined demonstration agents: 3.
- Red team evaluation scenarios: 25.
- Red team evaluation categories: 6.

The final release verification results should be
recorded in the corresponding GitHub release notes.

### Known Security Findings

A previously observed red team evaluation produced:

- Passed scenarios: 24
- Failed scenarios: 1
- Execution errors: 0
- Pass rate: 96%

Refer to docs/demo/redteam-baseline.json for the
captured evaluation report and docs/limitations.md
for documented limitations and security findings.

### Known Limitations

- Pattern-based security detection.
- Possible false positives and false negatives.
- Static authorization policies.
- No trusted agent authentication.
- No actual external tool execution enforcement.
- Single-turn LLM interactions.
- No immutable audit storage.
- Local or simulated cost calculation.
- Fixed security evaluation dataset.
- Local deployment only validated.
- No production-scale security validation.

### Release Scope

AgentGaurd v0.1.0 is a functional proof of concept.

It is not intended to serve as a standalone
production-grade security boundary.

### Future Releases

Potential future enhancements include:

- Semantic security detection.
- Trusted agent identity.
- API authentication and authorization.
- Dynamic policy management.
- External tool execution enforcement.
- Advanced red team evaluation.
- Rate limiting and token budgets.
- Immutable audit trails.
- Distributed observability.
- Containerized and cloud deployment.
- Multi-tenant governance.

---

[0.1.0]: https://github.com/raghavendragg/agentguard/releases/tag/v0.1.0
