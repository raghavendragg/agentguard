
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
| LLM Integration | Local model used for the demonstration |
| Conversation Context | Single-request gateway interaction |
| Audit Logging | Metadata persistence, not immutable audit storage |
| Audit Coverage | Primarily protected gateway requests |
| Cost Monitoring | Local or simulated pricing |
| Usage Limits | No rate limiting or budget enforcement |
| Red Teaming | Fixed baseline evaluation dataset |
| Evaluation History | No persistent red team run history |
| Dashboard | Intended for trusted local access |
| Deployment | Local development environment |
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

- API authentication
- Role-based access control
- Trusted agent identity
- Secure secrets management
- Rate limiting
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
