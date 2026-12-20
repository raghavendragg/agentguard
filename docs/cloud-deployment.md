
# AgentGaurd Cloud Deployment

## 1. Objective

Deploy AgentGaurd as a cloud-hosted proof of concept
for controlled stakeholder testing using free-tier
cloud services wherever possible.

## 2. Release Information

- Local baseline: v0.1.0
- Proposed cloud version: v0.2.0
- Development branch: feature/cloud-deployment
- Milestone: 13

## 3. Cloud Architecture

```mermaid
flowchart TD
    U[Invited Stakeholders]
    S[Streamlit Community Cloud]
    F[Render - FastAPI Backend]
    N[Neon PostgreSQL]
    G[Groq LLM API]

    U -->|HTTPS| S
    S -->|HTTPS and API Key| F
    F -->|SSL| N
    F -->|LiteLLM| G
```

## 4. Cloud Services

| Component | Provider | Plan |
|---|---|---|
| Frontend | Streamlit Community Cloud | Free |
| Backend | Render | Free |
| Database | Neon PostgreSQL | Free |
| LLM inference | Groq | Free |
| Source control | GitHub | Existing |

The target infrastructure cost is zero within
the available free-tier limits.

## 5. Deployment Principles

- Preserve existing local development functionality.
- Reuse the existing application architecture.
- Avoid unnecessary infrastructure complexity.
- Store credentials using cloud secret management.
- Use a separate cloud demonstration database.
- Do not transfer local database records.
- Restrict application access to invited stakeholders.
- Use HTTPS for cloud communication.
- Protect backend APIs using authentication.
- Limit request sizes and inference consumption.

## 6. Security Restrictions

- Only synthetic demonstration data is permitted.
- No real customer or banking data.
- No confidential organizational information.
- No production credentials.
- No sensitive personal information.
- No unrestricted public access.
- No production workload deployment.

Invited stakeholders share a demonstration
environment. Per-user data isolation is not
included in the current POC.

Cloud LLM requests are processed by an external
inference provider.

## 7. Known Limitations

- Free-tier resource and usage restrictions.
- Backend cold-start latency.
- Database compute suspension.
- LLM inference rate limits.
- Pattern-based security detection.
- Static agent authorization policies.
- No production-grade security assurance.
- No guaranteed service availability.

The v0.1.0 release recorded an 88% security
evaluation pass rate against 25 fixed scenarios.

Three security findings remain documented
in the release limitations.

## 8. Implementation Tracker

- [ ] 13.1 Cloud deployment preparation
- [ ] 13.2 Cloud PostgreSQL setup
- [ ] 13.3 Cloud LLM integration
- [ ] 13.4 Basic cloud access security
- [ ] 13.5 FastAPI deployment
- [ ] 13.6 Streamlit Cloud deployment
- [ ] 13.7 End-to-end cloud verification
- [ ] 13.8 Stakeholder access and feedback

## 9. Deployment URLs

| Component | URL |
|---|---|
| Streamlit Dashboard | Pending deployment |
| FastAPI Backend | Pending deployment |

Database connection strings and API keys must
never be included in this document.

## 10. Deployment Status

Cloud deployment preparation in progress.
