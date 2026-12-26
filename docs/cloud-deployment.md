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

- [x] 13.1 Cloud deployment preparation
- [x] 13.2 Cloud PostgreSQL setup
- [x] 13.3 Cloud LLM integration
  - [x] Cloud LLM provider setup and connectivity
  - [x] Groq model and LiteLLM verification
  - [x] Multi-provider implementation
  - [x] Provider-aware cost monitoring
  - [x] Cloud end-to-end verification
  - [x] Local backward compatibility
  - [x] Documentation and Git commit
- [x] 13.4 Basic cloud access security
- [x] 13.5 FastAPI deployment and runtime verification (completed)
- [x] 13.6 Streamlit Cloud deployment
- [ ] 13.7 End-to-end cloud POC acceptance (operator accepted; documentation publication pending)
- [ ] 13.8 Stakeholder access and feedback


## 9. Deployment URLs

| Component | URL |
|---|---|
| Streamlit Dashboard | https://agentguard-poc.streamlit.app (private) |
| FastAPI Backend | https://agentguard-api-u5yw.onrender.com |

Database connection strings and API keys must
never be included in this document.

## 10. Deployment Status

Cloud PostgreSQL and cloud LLM integrations have
been implemented and validated.

AgentGaurd supports two operating modes:

- Local PostgreSQL with Ollama inference.
- Neon PostgreSQL with Groq inference.

FastAPI is hosted on Render with basic API access protection. Local operation remains supported. Private hosted Streamlit is deployed and functionally verified. Stakeholder onboarding remains pending.

The proposed cloud release version is v0.2.0.
The current application version remains v0.1.0.


The following milestone sections retain historical configuration and observations from their respective implementation stages. Later milestones supersede earlier pending-status statements.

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


---

## 13.3 – Cloud LLM Integration

**Status:** Completed.

### Objective

Extend the existing protected LLM gateway to support
cloud inference through Groq while preserving local
Ollama functionality.

The implementation reuses the existing LiteLLM
abstraction, security pipeline, audit services,
monitoring APIs and governance dashboard.

### 13.3.1 – Validated Architecture

```mermaid
flowchart TD
    U[User or Client Application]
    S[Local Streamlit Dashboard]
    F[Local FastAPI Gateway]
    C[Environment Configuration]
    L[Local Mode]
    R[Cloud Mode]
    O[Ollama - Qwen3 1.7B]
    P[(Local PostgreSQL)]
    G[Groq - GPT OSS 20B]
    N[(Neon PostgreSQL)]

    U --> S
    S --> F
    F --> C
    C --> L
    C --> R
    L --> O
    L --> P
    R --> G
    R -->|TLS verify-full| N
```

Both operating modes use the same application
codebase.

The selected environment determines the database,
LLM provider and cost calculation configuration.

### 13.3.2 – Operating Modes

| Parameter | Local | Cloud |
|---|---|---|
| Environment file | .env | .env.cloud |
| APP_ENV | local | cloud |
| Database | Local PostgreSQL | Neon PostgreSQL |
| LLM provider | ollama | groq |
| LLM model | ollama_chat/qwen3:1.7b | groq/openai/gpt-oss-20b |
| LLM abstraction | LiteLLM | LiteLLM |
| Cost mode | local | simulated |
| Maximum output tokens | 256 | 1024 |
| LLM timeout | 120 seconds | 60 seconds |
| Temperature | 0.2 | 0.2 |
| Application hosting | Local | Local |

The local mode remains available for development
and offline inference.

Cloud mode requires internet connectivity and
valid cloud service credentials.

### 13.3.3 – Cloud LLM Configuration

The following non-secret configuration values are
used for the cloud demonstration environment.

```dotenv
APP_ENV=cloud

LLM_PROVIDER=groq
LLM_MODEL=groq/openai/gpt-oss-20b
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=1024
LLM_TIMEOUT=60
LLM_REASONING_EFFORT=low

COST_MODE=simulated
COST_CURRENCY=USD
COST_INPUT_PRICE_PER_MILLION=0.50
COST_OUTPUT_PRICE_PER_MILLION=1.50

DASHBOARD_API_BASE_URL=http://127.0.0.1:8000
DASHBOARD_API_TIMEOUT=30
DASHBOARD_GATEWAY_TIMEOUT=150
```

DATABASE_URL and GROQ_API_KEY must be supplied
through the ignored environment file or a secure
secret management mechanism.

Actual credentials must never be included in
documentation or committed to Git.

### 13.3.4 – Implementation Changes

- Extended centralized LLM configuration.
- Added provider-specific configuration validation.
- Added Groq inference through LiteLLM.
- Preserved local Ollama inference.
- Added trusted Groq model identifier validation.
- Added provider-specific inference parameters.
- Added sanitized provider error handling.
- Preserved existing gateway security decisions.
- Preserved input and output sensitive data masking.
- Enhanced sanitized audit persistence diagnostics.
- Added provider-aware simulated cost calculation.
- Updated summary, agent and model cost reporting.
- Updated dashboard cost presentation.
- Extended demonstration smoke tests.
- Added LLM configuration and provider tests.
- Added a Groq connectivity verification script.

No new database migration revision was required.

### 13.3.5 – Cost Calculation

Local mode reports zero modeled external LLM
API charges.

Simulated cloud pricing uses the following
illustrative rates:

| Token category | USD per million tokens |
|---|---:|
| Input tokens | 0.50 |
| Output tokens | 1.50 |

Simulated cost is calculated as:

Input cost =
(input tokens / 1,000,000) x input rate

Output cost =
(output tokens / 1,000,000) x output rate

Total cost = input cost + output cost

The configured simulated rates apply only to
the supported Groq model.

Historical Ollama records remain included in
overall usage statistics but are excluded from
simulated priced token totals.

Unknown or unpriced models report zero modeled
cost. This does not establish that inference
through those models is free.

Simulated pricing is not actual provider billing.

### 13.3.6 – Running AgentGaurd Locally

Run commands from the repository root.

Ensure local PostgreSQL and Ollama are running.

Start FastAPI:

```bash
uv run --env-file .env python -m uvicorn \
agentguard.main:app \
--host 127.0.0.1 \
--port 8000
```

Start Streamlit in a separate terminal:

```bash
uv run --env-file .env \
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

### 13.3.7 – Running AgentGaurd in Cloud Mode

Ensure the cloud environment file contains valid
Neon and Groq configuration.

Stop any previously running FastAPI and Streamlit
instances before switching environments.

Clear stale shell environment variables that
could override the selected configuration.

Verify database and LLM connectivity:

```bash
uv run --env-file .env.cloud \
python scripts/neon_connection_test.py

uv run --env-file .env.cloud \
python scripts/groq_connection_test.py
```

The Groq connectivity script may consume inference
quota.

Start FastAPI:

```bash
uv run --env-file .env.cloud python -m uvicorn \
agentguard.main:app \
--host 127.0.0.1 \
--port 8000
```

Start Streamlit in a separate terminal:

```bash
uv run --env-file .env.cloud \
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

The application remains locally hosted while
using external database and inference services.

### 13.3.8 – Environment Verification

Before performing gateway tests, confirm:

- The intended APP_ENV is selected.
- The database host matches the intended environment.
- The database name is agentguard_db.
- Cloud database connections use TLS verify-full.
- The intended LLM provider and model are selected.
- The intended cost mode is selected.
- PostgreSQL connectivity is successful.

Configuration should be validated in the same
process that starts the backend when diagnosing
environment switching problems.

The following historical unauthenticated monitoring example applies only to default local mode. Current cloud mode requires the matching X-API-Key header. The monitoring summary can be inspected using:

```bash
curl -fsS \
http://127.0.0.1:8000/api/v1/monitoring/summary
```

Local mode must report:

- pricing_mode: local
- is_simulated: false
- total_cost: zero

Cloud mode must report:

- pricing_mode: simulated
- is_simulated: true

Cost mode alone is not sufficient to establish
the identity of the connected database.

### 13.3.9 – Verification Results

Validation completed on 25 December 2026.

| Verification | Result |
|---|---|
| Groq API connectivity | Passed |
| LiteLLM cloud inference | Passed |
| Cloud functional tests | 6/6 passed |
| Cloud audit verification | 5/5 passed |
| Cloud usage and cost verification | 7/7 passed |
| Cloud smoke tests | 12/12 passed |
| Cloud smoke reconciliation | 4/4 passed |
| Cloud dashboard modules | 6/6 verified |
| Cloud dashboard reconciliation | 3/3 passed |
| Cloud restart persistence | 6/6 passed |
| Local regression suite | Passed |
| Local smoke tests | 12/12 passed |
| Local reconciliation | 4/4 passed |
| Local dashboard modules | 6/6 verified |
| Local dashboard reconciliation | 3/3 passed |
| Cloud configuration restoration | Passed |
| Cloud-local data isolation | 3/3 passed |
| Independent Neon SQL verification | Passed |

Both smoke-test runs evaluated the fixed dataset
of 25 red-team scenarios with zero execution errors.

Zero execution errors do not imply that every
security scenario passed.

The historical v0.1.0 security evaluation result
remains 22/25 passed, representing an 88% pass rate.

### 13.3.10 – Database Isolation Results

The local backward compatibility verification
produced two additional local gateway audit records.

The cloud database remained unchanged.

| Metric | Local before | Local after | Cloud before | Cloud after |
|---|---:|---:|---:|---:|
| Total requests | 34 | 36 | 15 | 15 |
| Successful requests | 19 | 20 | 8 | 8 |
| Rejected requests | 15 | 16 | 7 | 7 |
| Failed requests | 0 | 0 | 0 | 0 |
| Simulated or modeled cost (USD) | 0 | 0 | 0.0020225 | 0.0020225 |

The cloud database contained 2,086 total tokens
before and after local verification.

Cloud usage, security and cost summaries remained
unchanged.

Independent Neon SQL verification confirmed the
cloud request counts and token totals.

This verification demonstrates separation between
the configured local and cloud databases.

It does not establish production-grade tenant
isolation.

### 13.3.11 – Operational Observations

#### Environment Variable Precedence

Previously exported environment variables can
override values in the selected environment file.

Stop existing application processes, clear stale
environment variables and verify the effective
configuration before switching operating modes.

#### Virtual Environment Selection

Use the project-managed virtual environment
through uv run.

Deactivate unrelated parent virtual environments
when they cause environment selection warnings.

#### Neon Connectivity

Intermittent database connectivity failures were
observed during cloud backend startup.

Troubleshooting included:

- DNS resolution verification.
- TCP connectivity verification.
- PostgreSQL connection verification.
- Effective configuration validation.

Subsequent connectivity and application tests
passed.

The exact root cause of the intermittent failures
has not been established.

TLS verification must not be disabled as a
connectivity workaround.

#### Audit Persistence

An initial cloud audit persistence failure was
observed during gateway verification.

Sanitized diagnostic logging was enhanced to
improve failure-stage identification.

Subsequent audit persistence and restart
verification passed.

The original failure's exact root cause remains
unconfirmed.

#### Monitoring Snapshot Mismatch

An initial local reconciliation used a cloud
monitoring snapshot as the local after-state.

A controlled retry verified the environment,
captured fresh snapshots and confirmed the
expected local audit growth.

The original cloud database remained unchanged.

### 13.3.12 – Security and POC Restrictions

- Only synthetic demonstration data is permitted.
- Groq processes inference requests externally.
- Pattern-based masking cannot guarantee removal
  of every sensitive data element.
- Provider credentials remain outside Git.
- Neon connections require TLS verification.
- Simulated cost is not actual billing.
- Cloud service quotas and availability apply.
- No production-grade authentication is implemented.
- No per-user data isolation is implemented.
- No rate limiting or budget enforcement is implemented.
- Public application deployment remains pending.

### Next Step

Milestone 13.4 – Basic Cloud Access Security.

Introduce lightweight access protection,
request restrictions and secure configuration
before deploying the backend and dashboard
to hosted cloud services.


## Cloud Access Security

Cloud mode requires API authentication, disabled API documentation and enabled gateway rate limiting.

The backend API key and dashboard API key must match. Credentials must be supplied through environment variables or the hosting platform's secret management facilities.

Only GET `/health` is publicly accessible. Other HTTP endpoints require a valid `X-API-Key` header.

The gateway rate limiter operates in memory within a single application process. The configured limit is shared across authenticated gateway requests and resets when the process restarts.

The initial cloud deployment must use a single backend worker to maintain consistent POC rate-limit behaviour.

Remote dashboard-to-backend communication must use HTTPS. Plain HTTP is permitted for loopback development connections.

The `.env`, `.env.cloud` and `.streamlit/secrets.toml` files must not be committed to Git.

Render hosting and public HTTPS validation passed. Stakeholder access testing remains pending.

## 13.5 – Render FastAPI Deployment

**Status:** Completed on 25 December 2026.

| Setting | Value |
|---|---|
| Service | agentguard-api |
| Runtime | Native Python, free tier |
| Branch | feature/cloud-deployment |
| Deployed commit | d6d329d |
| Python / uv | 3.12.10 / 0.6.14 |
| Health check | /health |
| Auto-deploy | Off |
| Workers | 1 |

Build command:

```bash
uv sync --locked --no-dev
```

Start command:

```bash
uv run --locked --no-dev python -m uvicorn agentguard.main:app --host 0.0.0.0 --port "$PORT" --workers 1
```

### Environment settings

Set the following non-secret variables in Render:

```dotenv
PYTHON_VERSION=3.12.10
UV_VERSION=0.6.14
APP_ENV=cloud
DB_SCHEMA=agentguard_audit
DB_POOL_SIZE=2
DB_MAX_OVERFLOW=1
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=300
DB_CONNECT_TIMEOUT=15
DB_ECHO=false
LLM_PROVIDER=groq
LLM_MODEL=groq/openai/gpt-oss-20b
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=1024
LLM_TIMEOUT=60
LLM_REASONING_EFFORT=low
COST_MODE=simulated
COST_CURRENCY=USD
COST_INPUT_PRICE_PER_MILLION=0.50
COST_OUTPUT_PRICE_PER_MILLION=1.50
API_AUTH_ENABLED=true
API_MAX_BODY_BYTES=16384
API_DOCS_ENABLED=false
GATEWAY_RATE_LIMIT_ENABLED=true
GATEWAY_RATE_LIMIT_REQUESTS=5
GATEWAY_RATE_LIMIT_WINDOW_SECONDS=60
```

Supply DATABASE_URL, GROQ_API_KEY and AGENTGUARD_API_KEY separately as secret environment variables. Do not commit their values. Use the existing direct Neon connection; the application enforces TLS verify-full. Render supplies PORT. Dashboard-specific settings are not required on the backend.

### Hosted verification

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

The remote smoke test completed in 4.67 seconds. At the recorded snapshot, monitoring reported 23 gateway requests, 2,654 tokens and USD 0.002554 rounded simulated cost. Independent reconciliation confirmed exact cost equality. These are historical test metrics, not live statistics or actual billing.

Evidence: [render-verification.json](demo/render-verification.json). Historical security counts are operator-confirmed. The report is consolidated from local test evidence, not an independent certification.

### Operational recovery

- Startup initially failed because the required API key was missing or empty at runtime. Correcting configuration and redeploying restored authentication. Historical unauthenticated exposure cannot be ruled out by subsequent checks.
- Hosted monitoring initially returned HTTP 500; subsequent endpoint and database diagnostics passed. The original cause was not established.
- Local Neon DNS resolution failed again after restoring automatic DNS. A working resolver restored connectivity. Do not disable TLS or hardcode IP addresses. Local DNS recovery does not establish hosted network behavior.
- Missing temporary reconciliation evidence was recovered using read-only checks. Exact Decimal comparison was introduced for evidence validation; the original assertion failure cause was not independently established.
- Render logs were reviewed by the operator. Free-tier cold starts and quotas remain applicable.

### Remote smoke test

From the repository root, use a clean shell without stale exported configuration, a valid ignored `.env.cloud`, and the matching dashboard key. Wait at least 65 seconds after recent gateway tests and allow the backend to wake using the public health endpoint.

```bash
curl --fail --max-time 120 https://agentguard-api-u5yw.onrender.com/health
DASHBOARD_API_BASE_URL=https://agentguard-api-u5yw.onrender.com \
  uv run --locked --no-dev --env-file .env.cloud python scripts/demo_smoke_test.py
```

The smoke test makes gateway requests and adds audit records. Do not rerun blindly after ambiguous failures. Capture before/after monitoring and independent Neon snapshots when reconciling usage. Never run destructive integration tests against the demo database.

### Next milestone

13.6 – Deploy the Streamlit dashboard with restricted access and server-side backend credentials. No stakeholder access is claimed at this stage.

## 13.6 – Streamlit Community Cloud Deployment

**Status:** Completed on 26 December 2026.

| Setting | Value |
|---|---|
| Repository | raghavendragg/agentguard |
| Branch | feature/cloud-deployment |
| Dashboard code commit | 72fe906 |
| Backend code commit | d6d329d |
| Entrypoint | dashboard/app.py |
| Python | 3.12 |
| Dependencies | dashboard/requirements.txt (pinned) |
| Visibility | Private / specific authorized people |
| Dashboard URL | https://agentguard-poc.streamlit.app |
| Backend URL | https://agentguard-api-u5yw.onrender.com |

### Deployment and secure configuration

1. Connect the GitHub repository to Streamlit Community Cloud and select the branch, entrypoint and Python version above.
2. Configure the non-secret settings below in Advanced settings. Deploy without the API key initially; cloud startup must fail closed until the key is configured.
3. Set sharing to private (only specific people can view). Verify anonymous access is denied in a signed-out browser before adding the credential.
4. Add the matching dashboard API key through the app's Secrets settings, not Git. Restart only if required. Verify the authorized dashboard loads and repeat the anonymous-access check.
5. Confirm the Cloud POC Environment label, FastAPI Connected status and six navigation modules. Review sanitized platform logs.

Non-secret TOML settings:

```toml
APP_ENV = "cloud"
DASHBOARD_API_BASE_URL = "https://agentguard-api-u5yw.onrender.com"
DASHBOARD_API_TIMEOUT = "90"
DASHBOARD_GATEWAY_TIMEOUT = "150"
```

Add `DASHBOARD_API_KEY` as a top-level secret with the same value as the Render `AGENTGUARD_API_KEY`. Do not copy Neon or Groq credentials into Streamlit. Never print the key or commit `.streamlit/secrets.toml`. The initial missing-key startup error is expected; do not make the dashboard public to troubleshoot it.

### Local compatibility

The cloud-compatible Streamlit configuration no longer fixes the server address or port. Use explicit loopback binding for local development:

```bash
uv run streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Use a clean shell and the appropriate environment configuration. For local testing against the hosted backend, select cloud mode, the HTTPS backend URL and matching dashboard key. Never disable TLS verification.

### Functional verification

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

Read-only connectivity checks did not change request counts, token usage or simulated cost. Functional testing added two gateway records (one success and one rejection), 80 prompt tokens and 102 completion tokens. The successful request took 2713.28 ms total (operator-reported). The rejected request recorded no token usage. The exact simulated cost increase was USD 0.000193, using illustrative input/output rates of USD 0.50/1.50 per million tokens.

Evidence: [streamlit-verification.json](demo/streamlit-verification.json).

### Operational recovery and troubleshooting

- If the backend is unavailable, allow for Render cold start and refresh status. Check the configured HTTPS URL, matching server-side key and sanitized logs. Do not expose credentials or disable authentication.
- Standalone security scans and policy evaluations do not generate gateway audit records. Use protected gateway operations for audit verification.
- During functional testing, the expected current-run gateway records were initially absent. Controlled recovery produced new successful and rejected records, which were reconciled against the original baseline. The underlying cause was not established. Do not blindly retry gateway calls; inspect audit records and monitoring first.
- Respect the shared five-request/60-second gateway limit. Wait for cooldown if needed. Red-team evaluation does not require LLM inference.
- Documentation pushes to the tracked branch may trigger Streamlit refresh or redeployment. After the documentation commit, confirm authorized access, anonymous denial and backend connectivity without adding gateway requests. Render auto-deploy was disabled at setup.

### Next milestone

13.7 – End-to-end hosted cloud verification, followed by restricted stakeholder onboarding and feedback in 13.8. No release version change is made in 13.6.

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
