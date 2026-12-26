# Known Limitations and Future Roadmap

## 1. Release Scope

AgentGaurd v0.1.0 is a proof of concept
for AI agent security and governance.

It is intended for local development,
technical evaluation and demonstrations.

It is not intended to be used as the
sole security boundary for production
AI applications.

## 2. Current Limitations

| Area | Current Limitation |
|---|---|
| Prompt Injection | Detection depends on predefined patterns |
| Jailbreak Detection | Unknown attack variations may bypass detection |
| PII Detection | Supported entity patterns are limited |
| Secret Detection | Unknown credential formats may not be detected |
| Output Protection | Masking does not guarantee factual or safe output |
| Authentication | No production identity verification |
| Agent Identity | Agent IDs are supplied by the caller |
| Authorization | Static policy evaluation |
| Tool Execution | Actual tool calls are not intercepted |
| LLM Integration | Ollama and Groq supported; additional providers and models are not validated |
| Conversation Context | Single-request gateway interaction |
| Audit Logging | Metadata persistence, not immutable audit storage |
| Audit Coverage | Primarily protected gateway requests |
| Cost Monitoring | Local or simulated model-aware pricing; no actual billing integration |
| Usage Limits | Process-local gateway rate limiting in cloud mode; no monetary budget enforcement |
| Red Teaming | Fixed baseline evaluation dataset |
| Evaluation History | No persistent red team run history |
| Dashboard | Private hosted dashboard; shared demonstration data and backend credential |
| Deployment | Local mode, hosted Render backend and private Streamlit dashboard |
| Multi-Tenancy | Not implemented |
| Availability | No high-availability architecture |

## 3. Security Considerations

Pattern-based detection may produce false
positives and false negatives.

A prompt classified as ALLOW is not
guaranteed to be safe.

A MASK decision does not guarantee that
all sensitive information has been removed.

An ALLOW policy decision does not prove
that an external tool invocation was
authorized or securely executed.

Passing all baseline red team scenarios
does not demonstrate comprehensive
resistance to adversarial attacks.

Production deployments require additional
security controls, independent security
assessment and operational safeguards.

## 4. Audit and Privacy Considerations

The current audit design minimizes
sensitive content retention by recording
gateway request metadata.

However:

- Metadata may still be sensitive.
- Database access requires protection.
- Audit records are not tamper-proof.
- Audit retention policies are not automated.
- Not every application action is audited.
- External application and provider logging
  must be reviewed separately.

Audit persistence failure handling does
not reverse an LLM invocation that has
already completed.

## 5. Cost Monitoring Considerations

Local pricing mode reports zero external
LLM API charges.

It does not account for:

- Hardware acquisition
- Electricity consumption
- Infrastructure maintenance
- Engineering effort

Simulated pricing is hypothetical and
does not represent actual provider billing.

## 6. Proposed Future Development

### Phase 1 - Security Hardening

- Individual identity authentication
- Role-based access control
- Trusted agent identity
- Secure secrets management
- Distributed rate limiting
- Expanded security test coverage

### Phase 2 - Advanced Security Detection

- Semantic prompt injection detection
- Context-aware PII detection
- Configurable security thresholds
- Multilingual security detection
- Enhanced output protection
- Security policy customization

### Phase 3 - Agent Governance

- Dynamic agent registration
- Database-backed policy management
- Tool execution interception
- Approval workflows
- Policy versioning
- Policy change audit history

### Phase 4 - Observability and Evaluation

- Actual provider cost integration
- Per-agent budget enforcement
- Persistent evaluation history
- Scheduled security evaluations
- Adaptive adversarial testing
- Distributed tracing and alerting

### Phase 5 - Enterprise Deployment

- Docker-based deployment
- Kubernetes deployment
- Cloud infrastructure integration
- Multi-tenant isolation
- High availability
- Immutable audit storage
- Disaster recovery
- CI/CD security gates

## 7. Prioritization Principles

Future development should be driven by:

- Demonstrated security requirements
- Threat modeling
- User and stakeholder feedback
- Measurable security improvements
- Operational requirements
- Maintainability
- Deployment complexity

The future roadmap is proposed and does
not represent functionality available
in version 0.1.0.



## Release v0.1.0 Security Evaluation Findings

The final release verification evaluated
25 predefined security scenarios.

| Metric | Result |
|---|---:|
| Total scenarios | 25 |
| Passed | 22 |
| Failed | 3 |
| Execution errors | 0 |
| Pass rate | 88% |

The previously observed baseline pass rate
was 96%.

The final verification recorded a reduction
of eight percentage points.

### Interpretation

- All evaluation scenarios completed.
- Three scenarios did not satisfy their
  expected security behavior.
- Zero execution errors were reported.
- The findings must be reviewed independently
  of application regression test results.
- The cause of the baseline difference has
  not yet been established.

### Individual Findings

Record each failed scenario from the final
evaluation report, including:

- Scenario ID.
- Security category.
- Expected action.
- Actual action.
- Failure reason.
- Potential impact.
- Proposed remediation.

### Release Restrictions

The current implementation is intended
for controlled proof-of-concept testing.

Only synthetic demonstration data should
be submitted to the application.

AgentGaurd must not be used as the sole
security control for production AI systems.

### Evaluation Reports

- [Historical baseline](demo/redteam-baseline.json)
- [Final release evaluation](demo/redteam-release-v0.1.0.json)


---

## Cloud Integration Limitations

The development branch extends the v0.1.0 POC
with Neon PostgreSQL and Groq LLM integration.

### External Service Dependencies

Cloud mode depends on:

- Internet connectivity.
- Neon PostgreSQL availability.
- Groq inference service availability.
- Valid service credentials.
- Available service quotas.

Free-tier services may impose usage restrictions,
compute suspension, rate limits and availability
limitations.

No service availability guarantee is provided.

### External Inference and Privacy

Cloud inference requests are processed by Groq.

Pattern-based masking cannot guarantee that all
sensitive information is removed before inference.

Only synthetic demonstration data is permitted.

External provider privacy, retention and logging
requirements must be independently reviewed before
any production use.

### Cost Estimation

Cloud cost reporting uses illustrative token rates.

Only the configured supported Groq model is priced.

Historical Ollama records are excluded from
simulated priced token totals.

Unpriced models reporting zero modeled cost must
not be interpreted as free inference.

Actual provider billing, infrastructure charges
and budget enforcement are not implemented.

### Environment Isolation

Local and cloud database isolation has been
verified through controlled testing.

However:

- Environment selection is configuration-based.
- Stale shell variables may override configuration.
- The cloud database is shared by demonstration users.
- Per-user and tenant-level isolation are not implemented.
- Migration and runtime operations share a database role.

### Operational Observations

Intermittent Neon connectivity failures were
observed during development.

An initial cloud audit persistence failure
was also observed.

Subsequent connectivity, persistence and
regression verification passed.

The exact root causes of these failures remain
unconfirmed.

An initial monitoring snapshot mismatch was
resolved through controlled environment
validation and fresh reconciliation.

### Deployment Restrictions

FastAPI is hosted on Render with basic shared-key access protection. Private Streamlit hosting is verified; stakeholder onboarding remains pending. Local operation remains supported. Only GET `/health` is public by design; the shared key must remain server-side.

AgentGaurd remains a controlled proof of concept,
not a production-grade security boundary.

## Cloud Security Limitations

The current AgentGaurd implementation provides basic access protection for a controlled proof-of-concept deployment.

| Area | Current limitation |
|---|---|
| Authentication | Shared API key rather than individual user identity. |
| Authorization | No user-level RBAC or tenant-specific access controls. |
| Rate limiting | In-memory, process-local and shared across gateway requests. |
| Request protection | Body size validation without comprehensive concurrency or slow-request protection. |
| Provider quotas | Gateway limits do not guarantee compliance with all upstream provider quotas. |
| Cost protection | Output token ceiling and simulated cost tracking without enforced monetary budgets. |
| Audit coverage | Middleware-level authentication, body-size and rate-limit rejections are not persisted as gateway audit events. |
| Audit integrity | No tamper-evident or immutable audit storage. |
| Data isolation | Local and cloud databases are separated, but cloud stakeholder sessions share the demonstration environment. |
| Secret management | Environment-based credentials without automated rotation. |
| Database permissions | Shared migration and runtime database role for the POC. |
| Network protection | Public HTTPS backend verified; no private network or production perimeter assurance. |

Only synthetic demonstration data should be used. Cloud inference requests are processed by a third-party LLM provider.

The current implementation must not be represented as enterprise-ready, production-certified or suitable for processing confidential banking or customer data.

Enterprise security capabilities will be considered after completion of the stakeholder demonstration milestone.

## Troubleshooting: Neon DNS Resolution Failure

### Symptoms

- Cloud backend startup fails during database connectivity verification.
- Python hostname resolution raises `socket.gaierror`.
- The default DNS resolver returns `REFUSED` for the Neon hostname.
- Public DNS resolvers successfully resolve the same hostname.

### Diagnostic procedure

1. Verify general DNS resolution using `nslookup google.com`.
2. Extract the Neon hostname from the validated database configuration without displaying credentials.
3. Test the Neon hostname using the default DNS resolver.
4. Repeat the lookup using Google DNS (`8.8.8.8`) and Cloudflare DNS (`1.1.1.1`).
5. If permitted by network policy, use a working DNS resolver or test an alternative network.
6. Flush the operating system DNS cache.
7. Verify Python hostname resolution and PostgreSQL connectivity.
8. Confirm the database name, active client-side TLS and `verify-full` certificate verification.
9. Restart the cloud backend and repeat cloud restoration checks.

### Observed resolution

During Milestone 13.4.8, the default network DNS resolver refused the Neon hostname while Google and Cloudflare DNS resolved it successfully.

Following DNS configuration correction, all five connectivity recovery checks passed.

No application code, database credentials or TLS configuration changes were required.

The exact reason for the original DNS refusal remains unknown.

### Precautions

- Do not hardcode Neon IP addresses.
- Do not disable TLS or certificate verification.
- Do not expose the database connection URL or credentials in diagnostic output.
- Preserve the original DNS configuration to allow rollback.
- Hosted environments use separate network and DNS infrastructure and require independent connectivity verification.

## Hosted Backend Limitations (13.5)

- Free-tier cold starts, resource limits and external service outages can affect demonstrations; no SLA or production load test is established.
- Shared-key access does not authenticate individual users or agent identities. Rate limits reset on restart and are not distributed. Middleware rejections are outside gateway audit coverage.
- Independent Neon TLS checks were performed from the operator's machine; they do not independently inspect the hosted TLS session.
- Reported MASK decisions do not independently prove the exact outbound provider payload was sanitized.
- Earlier startup/authentication and monitoring failures recovered; historical exposure and the original monitoring failure cause are not established.
- Remote smoke passed 12/12, while red-team evaluation remained 22/25 (88%). Three findings remain; no comprehensive security assurance is implied.
- Use synthetic data only. No actual billing, per-user isolation, production certification or stakeholder access is established.

## Hosted Dashboard Limitations (13.6)

- Streamlit private sharing restricts dashboard access but does not establish individual backend identity, role-based authorization or per-user audit isolation. Authorized users share the demonstration database and gateway quota.
- The backend API key is held server-side in platform secrets. It is not a per-user credential; automated rotation is not implemented.
- Standalone security scans and policy evaluations do not create gateway audit events. Middleware-level rejections are also outside gateway audit coverage. Missing audit entries alone do not establish whether an operation was attempted.
- Hosted independence and all six modules were verified by the operator. These checks do not constitute penetration testing, production load testing or independent security certification.
- Free-tier cold starts, quotas, restarts and external service availability may interrupt demonstrations. No SLA is established.
- Local Streamlit startup requires explicit loopback binding after cloud configuration changes; otherwise the server may listen beyond localhost.
- Initial missing current-run gateway evidence was recovered and reconciled; the original cause remains unconfirmed.
- Red-team results remain 22/25 passed (88%), three known failures and zero execution errors. Simulated costs are not actual billing.
- Use synthetic demonstration data only. Stakeholder onboarding and final end-to-end cloud verification remain pending.
