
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

## 13.2 – Cloud PostgreSQL Setup

**Status:** Completed

### Objective

Enable AgentGaurd to support both local PostgreSQL and cloud PostgreSQL using a single application codebase and environment-based configuration.

### Cloud Database Configuration

| Parameter | Value |
|---|---|
| Database provider | Neon |
| Hosting plan | Free tier |
| Cloud provider | AWS |
| Region | us-east-2 (Ohio) |
| PostgreSQL version | 18.7 at setup |
| Database name | agentguard_db |
| Application role | agentguard_app |
| Database schema | agentguard_audit |
| Connection type | Direct |
| SSL verification | verify-full |
| Certificate provider | Certifi |
| Timezone | UTC |
| Database driver | psycopg |
| ORM | SQLAlchemy |
| Migration revision | ba13948b4686 |

### Environment Configuration

AgentGaurd supports two database environments.

| Configuration | Local | Cloud |
|---|---|---|
| Environment file | .env | .env.cloud |
| APP_ENV | local | cloud |
| Database connection | Individual DB_* variables | DATABASE_URL |
| Database provider | Local PostgreSQL | Neon |
| Pool size | 3 | 2 |
| Maximum overflow | 2 | 1 |
| Pool recycle | 1800 seconds | 300 seconds |
| Connection timeout | 5 seconds | 15 seconds |
| SSL configuration | Existing driver behavior | verify-full |

Cloud database credentials are stored outside version control. Cloud mode validates the database URL and requires a direct Neon connection.

### Implementation Changes

- Extended the centralized database configuration to support local and cloud environments.
- Added environment-specific database configuration validation.
- Added secure PostgreSQL connection string handling.
- Normalized the cloud database URL to use the psycopg SQLAlchemy driver.
- Enforced certificate and hostname verification for cloud connections.
- Added Certifi as a direct application dependency.
- Added nine cloud database configuration unit tests.
- Added a reusable Neon connectivity verification script.
- Preserved the existing SQLAlchemy engine, session management, ORM models, audit repository and monitoring services.
- Reused the existing Alembic migration without introducing additional migration revisions.

### Database Migration

The existing Alembic migration ba13948b4686 was successfully applied to Neon.

The following tables were created in the agentguard_audit schema:

- audit_events
- alembic_version

Database columns, constraints, indexes, schema permissions and migration revision were verified.

Alembic schema consistency and migration idempotency checks passed.

### Verification Results

| Verification | Result |
|---|---|
| Independent Neon connectivity | Passed |
| Client-side TLS verification | Passed |
| Application-level SQLAlchemy connectivity | Passed |
| Cloud database configuration unit tests | Passed |
| Alembic migration execution | Passed |
| ORM and database schema consistency | Passed |
| Migration idempotency | Passed |
| Gateway request scenarios | Passed |
| Cloud audit persistence | Passed |
| Audit REST APIs | Passed |
| Monitoring REST APIs | Passed |
| Monitoring SQL cross-validation | Passed |
| Cloud database mode smoke tests | 12/12 passed |
| Cloud database mode dashboard modules | 6/6 verified |
| Persistence after application restart | Passed |
| Local database connectivity | Passed |
| Local Alembic schema verification | Passed |
| Full local regression suite | Passed |
| Local smoke tests | 12/12 passed |
| Local dashboard modules | 6/6 verified |
| Local and cloud database isolation | Passed |
| Environment switching | Passed |

### Security Controls

- Cloud database connections enforce SSL certificate and hostname verification.
- Database credentials are excluded from Git version control.
- Cloud mode requires an explicit database connection string.
- Cloud database URL parameters are restricted to supported connection parameters.
- SQLAlchemy parameter logging is disabled through hide_parameters.
- Local and cloud databases maintain independent audit records.
- Only synthetic demonstration data is permitted.

### POC Limitations

- The same database role is used for migrations and runtime operations.
- Database role privileges have not been hardened for production.
- Cloud database support is currently restricted to direct Neon connections.
- The cloud database is shared by demonstration users.
- Existing local audit records are not migrated to Neon.
- Cloud database availability and resource consumption are subject to Neon free-tier limits.
- The LLM provider remains local Ollama at this stage.
- FastAPI and Streamlit continue to run locally.
- Successful smoke tests do not guarantee protection against all security attack scenarios.

### Next Step

Step 13.3 – Cloud LLM Integration using Groq.

The existing LiteLLM provider will be extended to support cloud inference while preserving local Ollama compatibility.