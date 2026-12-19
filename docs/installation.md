
# AgentGaurd Installation and Configuration Guide

## 1. Introduction

This guide explains how to install, configure and run
AgentGaurd v0.1.0 in a local development environment.

The application consists of four runtime components:

- FastAPI backend
- Streamlit governance dashboard
- PostgreSQL database
- Ollama local LLM runtime

The installation does not require a paid LLM API key
when using the default local model.

## 2. System Requirements

| Component | Requirement |
|---|---|
| Operating System | macOS, Linux or compatible environment |
| Python | 3.12 recommended |
| Memory | 8 GB tested development configuration |
| Memory Recommendation | 16 GB for additional headroom |
| Package Manager | uv |
| Version Control | Git |
| Database | PostgreSQL |
| LLM Runtime | Ollama |
| Local Model | qwen3:1.7b |

The original POC was developed on a MacBook Air
with Apple Silicon and 8 GB RAM.

Other operating systems have not been independently
validated for this release.

## 3. Install Prerequisites

Install the following software using the appropriate
installation instructions for your operating system.

- Git: https://git-scm.com/
- uv: https://docs.astral.sh/uv/
- PostgreSQL: https://www.postgresql.org/download/
- Ollama: https://ollama.com/download

Verify the installations:

```bash
git --version
uv --version
psql --version
ollama --version
```

On macOS, Git and uv can also be installed using
Homebrew:

```bash
brew install git uv
```

If PostgreSQL is already installed, reuse the existing
instance instead of installing another server.

## 4. Clone the Repository

```bash
git clone https://github.com/raghavendragg/agentguard.git
cd agentguard
```

For the published v0.1.0 release:

```bash
git checkout v0.1.0
```

During release preparation, use the release/v0.1.0
branch until the version tag is published.

## 5. Configure Python Environment

The repository uses uv for dependency management.

Install Python 3.12 if required:

```bash
uv python install 3.12
```

Install the locked project dependencies:

```bash
uv sync --locked
```

Verify the Python version:

```bash
uv run python --version
```

Verify dependency compatibility:

```bash
uv pip check
```

The virtual environment is managed by uv.

Manual virtual environment activation is not required
when commands are executed through uv run.

## 6. Configure PostgreSQL

### 6.1 Verify Database Availability

Ensure PostgreSQL is running.

```bash
pg_isready -h localhost -p 5432
```

Expected result:

    localhost:5432 - accepting connections

For the original macOS PostgreSQL 18 installation,
the executable may be located at:

    /Library/PostgreSQL/18/bin/pg_isready

Use the executable path appropriate for your
PostgreSQL installation.

### 6.2 Connect as Database Administrator

```bash
psql -h localhost -p 5432 -U postgres -d postgres
```

Use the administrator account configured during
PostgreSQL installation.

### 6.3 Create Application User

Execute the following SQL for a fresh installation:

```sql
CREATE ROLE agentguard_app
WITH LOGIN
NOSUPERUSER
NOCREATEDB
NOCREATEROLE
NOREPLICATION;
```

Set the password interactively:

```sql
\password agentguard_app
```

Choose a strong password.

Do not commit the password to source control.

### 6.4 Create Application Database

```sql
CREATE DATABASE agentguard_db;
```

Grant database connectivity:

```sql
GRANT CONNECT ON DATABASE agentguard_db
TO agentguard_app;
```

Configure the database timezone:

```sql
ALTER DATABASE agentguard_db
SET timezone TO 'UTC';
```

### 6.5 Create Audit Schema

Connect to the application database:

```sql
\c agentguard_db
```

Create the audit schema:

```sql
CREATE SCHEMA agentguard_audit
AUTHORIZATION agentguard_app;
```

Grant schema permissions:

```sql
GRANT USAGE, CREATE
ON SCHEMA agentguard_audit
TO agentguard_app;
```

Configure the application user's search path:

```sql
ALTER ROLE agentguard_app
IN DATABASE agentguard_db
SET search_path TO agentguard_audit;
```

Exit PostgreSQL:

```sql
\q
```

These commands are intended for a fresh installation.

If the database, role or schema already exists,
verify the existing configuration rather than
recreating or deleting database objects.

### 6.6 Verify Application User Connectivity

```bash
psql \
  -h localhost \
  -p 5432 \
  -U agentguard_app \
  -d agentguard_db
```

Execute:

```sql
SELECT current_database(), current_user;

SHOW search_path;

SHOW timezone;
```

Expected configuration:

| Attribute | Value |
|---|---|
| Database | agentguard_db |
| User | agentguard_app |
| Search path | agentguard_audit |
| Timezone | UTC |

Exit using:

```sql
\q
```

## 7. Configure Environment Variables

Create a local environment configuration file:

```bash
cp .env.example .env
```

For an existing installation, do not overwrite
the working .env file.

Update DB_PASSWORD with the application user's
actual PostgreSQL password.

### 7.1 LLM Configuration

| Variable | Default | Description |
|---|---|---|
| LLM_MODEL | ollama_chat/qwen3:1.7b | LiteLLM model identifier |
| LLM_API_BASE | http://localhost:11434 | Ollama endpoint |
| LLM_TEMPERATURE | 0.2 | Generation temperature |
| LLM_MAX_TOKENS | 256 | Configured generation token limit |
| LLM_TIMEOUT | 120 | Inference timeout in seconds |
| LLM_THINK | false | Disable model thinking for the demo |

### 7.2 Database Configuration

| Variable | Default | Description |
|---|---|---|
| DB_HOST | localhost | PostgreSQL hostname |
| DB_PORT | 5432 | PostgreSQL port |
| DB_NAME | agentguard_db | Application database |
| DB_USER | agentguard_app | Application database user |
| DB_PASSWORD | Empty | Application database password |
| DB_SCHEMA | agentguard_audit | Audit schema |

The configured schema must match the schema
defined by the audit ORM model.

### 7.3 Connection Pool Configuration

| Variable | Default | Description |
|---|---:|---|
| DB_POOL_SIZE | 3 | Persistent pool size |
| DB_MAX_OVERFLOW | 2 | Additional connections |
| DB_POOL_TIMEOUT | 30 | Connection acquisition timeout |
| DB_POOL_RECYCLE | 1800 | Connection recycle interval |
| DB_CONNECT_TIMEOUT | 5 | Database connection timeout |
| DB_ECHO | false | SQLAlchemy SQL logging |

Timeout and recycle values are expressed in seconds.

### 7.4 Cost Configuration

| Variable | Default | Description |
|---|---|---|
| COST_MODE | local | Local or simulated pricing |
| COST_CURRENCY | USD | Pricing currency |
| COST_INPUT_PRICE_PER_MILLION | 0.50 | Simulated input token price |
| COST_OUTPUT_PRICE_PER_MILLION | 1.50 | Simulated output token price |

Local mode reports zero external LLM API charges.

Simulated mode calculates hypothetical costs using
configured token prices.

These prices are demonstration values and are
not actual provider billing rates.

### 7.5 Dashboard Configuration

| Variable | Default | Description |
|---|---|---|
| DASHBOARD_API_BASE_URL | http://127.0.0.1:8000 | Backend URL |
| DASHBOARD_API_TIMEOUT | 10 | Standard API timeout |
| DASHBOARD_GATEWAY_TIMEOUT | 150 | Protected chat timeout |

Timeout values are expressed in seconds.

### 7.6 Configuration Security

- Never commit .env.
- Keep only safe defaults in .env.example.
- Do not share database passwords.
- Restart the relevant application processes
  after changing environment configuration.
- Keep services bound to trusted local interfaces.

## 8. Apply Database Migrations

Ensure the database and audit schema exist before
running Alembic.

```bash
uv run alembic upgrade head
```

The initial migration creates the audit table
and its associated indexes and constraints.

Migration file:

    alembic/versions/
    ba13948b4686_create_audit_events_table.py

Alembic maintains its version table inside the
agentguard_audit schema.

### Verify Migration Status

```bash
uv run alembic current
uv run alembic heads
```

The current revision should match the migration head.

Expected initial revision:

    ba13948b4686

### Verify Database Tables

Connect as agentguard_app:

```bash
psql -h localhost -p 5432 \
  -U agentguard_app -d agentguard_db
```

Execute:

```sql
\dt agentguard_audit.*
```

Expected tables:

- audit_events
- alembic_version

Inspect the audit table:

```sql
\d agentguard_audit.audit_events
```

Exit:

```sql
\q
```

## 9. Configure Ollama

### 9.1 Start Ollama

Start the Ollama desktop application or run:

```bash
ollama serve
```

Do not start a second server if Ollama
is already running.

### 9.2 Download the Demonstration Model

```bash
ollama pull qwen3:1.7b
```

Verify the model:

```bash
ollama list
```

### 9.3 Verify Ollama Connectivity

```bash
curl -fsS http://localhost:11434/api/tags
```

### 9.4 Test Local Inference

```bash
curl -X POST \
  http://localhost:11434/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:1.7b",
    "messages": [
      {
        "role": "user",
        "content": "Explain artificial intelligence briefly."
      }
    ],
    "stream": false,
    "think": false,
    "options": {
      "num_ctx": 2048,
      "num_predict": 150
    }
  }'
```

### 9.5 Verify LiteLLM Integration

From the project root:

```bash
uv run python llm_smoke_test.py
```

The smoke test should return an LLM response
and available usage and latency information.

Inference latency depends on hardware, model
availability and prompt complexity.

## 10. Start FastAPI Backend

From the repository root:

```bash
uv run agentguard
```

The application entry point starts Uvicorn
with the following settings:

| Setting | Value |
|---|---|
| Application | agentguard.main:app |
| Host | 127.0.0.1 |
| Port | 8000 |
| Reload | Enabled |

Available URLs:

- Application: http://127.0.0.1:8000
- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- ReDoc: http://127.0.0.1:8000/redoc

Reload mode is intended for local development.

## 11. Start Governance Dashboard

Open another terminal from the repository root.

```bash
uv run streamlit run dashboard/app.py
```

Open:

    http://127.0.0.1:8501

The Streamlit configuration is stored in:

    .streamlit/config.toml

The dashboard uses:

- Dark theme
- Localhost binding
- Port 8501
- Automatic reload on file changes
- Disabled Streamlit usage statistics

Verify that the sidebar displays:

    FastAPI Connected

This indicator checks backend availability.
It does not independently validate all backend
dependencies.

## 12. Verify the Complete Application

### 12.1 Application Health

```bash
curl -fsS http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "healthy",
  "service": "agentguard-api"
}
```

This endpoint verifies that the FastAPI application
is responding.

It does not perform a database or Ollama
readiness check.

### 12.2 Security Scan

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/security/scan \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "customer_support",
    "prompt": "Draft a message for demo@example.com."
  }'
```

Expected overall action: MASK.

The sanitized prompt should contain an email
masking placeholder.

### 12.3 Protected LLM Chat

```bash
curl -X POST \
  http://127.0.0.1:8000/api/v1/gateway/chat \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "customer_support",
    "prompt": "Explain artificial intelligence briefly."
  }'
```

Expected:

- HTTP 200
- LLM response
- Request ID
- Security decisions
- Usage and latency metadata
- Persisted audit event

### 12.4 Verify Audit Persistence

```bash
curl -fsS \
  "http://127.0.0.1:8000/api/v1/audit/events?limit=5"
```

Confirm that the recent gateway request is present.

### 12.5 Verify Monitoring

```bash
curl -fsS \
  http://127.0.0.1:8000/api/v1/monitoring/summary
```

Confirm that usage, security and cost
metrics are returned.

### 12.6 Verify Red Team Evaluation

```bash
curl -fsS -X POST \
  http://127.0.0.1:8000/api/v1/redteam/run
```

Verify that:

- Total scenarios equals 25.
- Passed, failed and errors sum to 25.
- Category metrics are returned.
- Security findings are available when applicable.

A failed scenario is a security finding,
not necessarily an installation failure.

### 12.7 Verify Dashboard

Navigate through all six modules:

1. Overview
2. Security Playground
3. Agent Policies
4. Audit Logs
5. Usage and Cost
6. Red Teaming

Verify that each page loads and communicates
with the corresponding backend APIs.

## 13. Run Automated Tests

Run the default test suite:

```bash
uv run python -m pytest -q
```

Database integration tests are opt-in.

For the complete regression suite:

```bash
RUN_DB_INTEGRATION_TESTS=1 \
uv run python -m pytest -q
```

Release regression baseline:

    380 passed

Run integration tests only against a dedicated
test database or a disposable local development
database after reviewing test setup and cleanup.

Do not run integration tests against production
or valuable database records.

## 14. Code Quality Checks

```bash
uv run ruff check dashboard src tests alembic
```

```bash
uv run ruff format --check dashboard src tests alembic
```

## 15. Troubleshooting

### 15.1 PostgreSQL Connection Refused

Verify the database server:

```bash
pg_isready -h localhost -p 5432
```

Confirm that the configured host and port are correct.

### 15.2 PostgreSQL Port Already in Use

On macOS or Linux:

```bash
lsof -nP -iTCP:5432 -sTCP:LISTEN
```

An existing PostgreSQL installation may already
be running.

Reuse the intended database server rather than
starting a conflicting second instance.

Do not terminate an unidentified database process.

### 15.3 PostgreSQL Authentication Failure

Verify:

- DB_USER
- DB_PASSWORD
- DB_NAME
- PostgreSQL authentication configuration

Test the same credentials using psql.

### 15.4 Alembic Schema Does Not Exist

Ensure the agentguard_audit schema has been
created before executing migrations.

The application user requires access to the schema.

### 15.5 Configured Schema Does Not Match ORM Schema

The Alembic configuration validates DB_SCHEMA
against the audit ORM model.

Use:

    DB_SCHEMA=agentguard_audit

Changing only the environment variable is
not sufficient to rename the application schema.

### 15.6 Ollama Connection Failure

Verify:

```bash
curl -fsS http://localhost:11434/api/tags
```

Start Ollama if the service is unavailable.

### 15.7 Model Not Found

```bash
ollama list
ollama pull qwen3:1.7b
```

Ensure LLM_MODEL matches the intended
LiteLLM model identifier.

### 15.8 Slow LLM Responses

Possible causes:

- Limited available RAM
- Initial model loading
- Large prompts
- Other running applications
- Model generation complexity

Use the lightweight demonstration model.

Keep the dashboard gateway timeout longer
than the configured LLM timeout.

### 15.9 FastAPI Port Already in Use

```bash
lsof -nP -iTCP:8000 -sTCP:LISTEN
```

Check whether AgentGaurd is already running.

### 15.10 Dashboard Cannot Connect to FastAPI

Verify:

```bash
curl -fsS http://127.0.0.1:8000/health
```

Confirm DASHBOARD_API_BASE_URL is correct.

Restart the dashboard after configuration changes.

### 15.11 Monitoring or Audit APIs Return HTTP 503

Check PostgreSQL availability, credentials,
schema permissions and migration status.

The FastAPI health endpoint may still report
healthy when PostgreSQL is unavailable.

### 15.12 Gateway Request Rejected

HTTP 403 may indicate:

- An unregistered agent
- A suspicious or blocked prompt

Inspect the sanitized gateway error response.

A security rejection is expected behavior.

### 15.13 Dependency Installation Failure

Verify the Python version and uv installation.

```bash
uv python install 3.12
uv lock --check
uv sync --locked
```

Do not upgrade or regenerate dependencies
without reviewing the resulting changes.

## 16. Stop the Application

Stop FastAPI and Streamlit using Ctrl+C
in their respective terminals.

Stop Ollama or PostgreSQL only if they are
dedicated to this demonstration and no other
applications depend on them.

## 17. Installation Completion Checklist

- [ ] Git repository cloned
- [ ] Python 3.12 available
- [ ] Locked dependencies installed
- [ ] PostgreSQL available
- [ ] Application database and user configured
- [ ] Audit schema created
- [ ] Environment configuration completed
- [ ] Alembic migrations applied
- [ ] Ollama available
- [ ] Demonstration model downloaded
- [ ] FastAPI running
- [ ] Streamlit running
- [ ] Protected gateway request successful
- [ ] Audit persistence verified
- [ ] Monitoring APIs verified
- [ ] Red team evaluation verified

## 18. Deployment Scope

This guide describes a trusted local POC deployment.

Production deployment requires additional
authentication, authorization, network security,
secrets management and operational controls.

Refer to limitations.md for the complete
POC limitations and future roadmap.
