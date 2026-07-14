# Cleveland-Cliffs Order Hold Enrichment MVP

A deterministic, auditable batch processing system for order hold enrichment. This monolithic application ingests 137-byte fixed-format order-hold records, enriches them using 111-byte VSAM reference data, evaluates named business rules and thresholds through a bounded agentic workflow, and produces 187-byte output records for eligible cases.

## Overview

The Cleveland-Cliffs Order Hold Enrichment MVP processes batch order-hold data through a five-agent workflow with complete audit traceability. The system validates structure, enriches records with reference data, applies deterministic business rules, evaluates quality thresholds, and classifies outcomes into three dispositions: auto-complete, review-required, or blocked.

### Key Features

- **Fixed-format record processing**: 137-byte input, 111-byte VSAM reference, 187-byte output
- **Five-agent workflow**: AGT-01 Intake Validation → AGT-02 Reference Enrichment → AGT-03 Rules & Thresholds → AGT-04 Output & Exception → AGT-05 Audit & Downstream
- **Deterministic rule execution**: 22 named rules (EX, MAP, TS, DEF, DOM-WH families) with fixed execution order
- **Quality thresholds**: TH-01 (exclusion > 25%), TH-02 (UNKNOWN > 10%)
- **Three-disposition classification**: auto-complete, review-required, blocked
- **Complete audit traceability**: 100% trace identifier coverage, immutable audit events, SOX-aligned logging
- **Operational UI**: Dashboard, run detail, exception queue, record trace, audit lineage, stewardship summary

### Architecture

**Backend**: Python 3.10+ with FastAPI, SQLAlchemy (sync), Pydantic, bcrypt, PyJWT, uvicorn  
**Frontend**: React 18+, TypeScript 5+, Vite 6+, TailwindCSS 3+, React Router 6+  
**Database**: SQLite 3.35+ with foreign key constraints  
**API Surface**: 7 REST endpoints under `/api/v1`

## Prerequisites

- **Python 3.10+** — [Download from python.org](https://python.org)
- **Node.js 18+** — [Download from nodejs.org](https://nodejs.org)
- **npm 9+** — Included with Node.js
- **pip** — Included with Python 3.10+

## Quick Start

### 1. Clone the repository

```bash
git clone <repository-url>
cd thiru1976
```

### 2. Start the application

**macOS / Linux:**
```bash
chmod +x start.sh stop.sh
./start.sh
```

**Windows:**
```cmd
start.bat
```

The startup script will:
- Check Python 3.10+ and Node 18+ prerequisites
- Find available ports (starting at 9000 for backend, 5173 for frontend)
- Install backend and frontend dependencies
- Initialize the SQLite database schema
- Seed five default users (one per role)
- Start backend API on `http://localhost:9000`
- Start frontend UI on `http://localhost:5173`
- Print default credentials and access URLs

### 3. Access the application

**Frontend UI**: [http://localhost:5173](http://localhost:5173)  
**Backend API**: [http://localhost:9000/api/v1](http://localhost:9000/api/v1)  
**Login Page**: [http://localhost:5173/login](http://localhost:5173/login)  
**Dashboard**: [http://localhost:5173/dashboard](http://localhost:5173/dashboard)

### 4. Login with default credentials

```
Admin:         admin@example.com / admin123
Operator:      operator@example.com / operator123
Data Steward:  steward@example.com / steward123
Audit Rev.:    auditor@example.com / auditor123
Support:       support@example.com / support123
```

### 5. Stop the application

**macOS / Linux:**
```bash
./stop.sh
```

**Windows:**
```cmd
stop.bat
```

## Environment Configuration

Copy `.env.example` to `.env` and configure as needed:

```bash
cp .env.example .env
```

### Required Variables

- `DATABASE_URL` — SQLite database file path (default: `sqlite:///./workspace/app.db`)
- `JWT_SECRET` — JWT signing secret (⚠️ **REQUIRED** — generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)

### Optional Variables

- `BACKEND_PORT` — Backend API port (default: `9000`)
- `FRONTEND_PORT` — Frontend port (default: `5173`)
- `CORS_ORIGINS` — Comma-separated CORS allowed origins (default: `http://localhost:5173`)
- `RETENTION_DAYS` — Audit and lineage retention period in days (default: `90`)
- `LOG_LEVEL` — Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: `INFO`)

## Project Structure

```
.
├── app/                          # Backend application
│   ├── agents/                   # Five-agent workflow modules
│   │   ├── agt01_intake_validation.py    # AGT-01: Intake validation
│   │   ├── agt02_reference_enrichment.py # AGT-02: Reference enrichment
│   │   ├── agt03_rules_thresholds.py     # AGT-03: Rules and thresholds
│   │   ├── agt04_output_exception.py     # AGT-04: Output and exception
│   │   └── agt05_audit_downstream.py     # AGT-05: Audit and downstream
│   ├── api/                      # REST API endpoints
│   │   ├── auth.py               # POST /api/v1/auth/login
│   │   ├── runs.py               # GET/POST /api/v1/runs
│   │   ├── exceptions.py         # GET /api/v1/exceptions
│   │   ├── records.py            # GET /api/v1/records/{trace_id}
│   │   ├── audit.py              # GET /api/v1/audit/{run_id}
│   │   └── schemas/              # Pydantic request/response schemas
│   ├── domain/                   # Domain models and contracts
│   │   ├── models.py             # SQLAlchemy ORM models (12 tables)
│   │   ├── enums.py              # Domain enumerations
│   │   ├── contracts.py          # Data transfer objects
│   │   └── errors.py             # Custom exception classes
│   ├── orchestration/            # Workflow orchestration
│   │   ├── run_coordinator.py   # End-to-end run lifecycle
│   │   ├── stage_machine.py     # Stage transition enforcement
│   │   └── rerun_manager.py     # Rerun logic with lineage
│   ├── parsers/                  # Fixed-length record parsers
│   │   ├── input_137_parser.py  # 137-byte input parser
│   │   ├── reference_111_adapter.py # 111-byte VSAM reference
│   │   └── output_187_formatter.py  # 187-byte output formatter
│   ├── repositories/             # Database access layer
│   │   ├── run_repository.py    # Run and stage persistence
│   │   ├── record_repository.py # Record processing state
│   │   ├── audit_repository.py  # Immutable audit events
│   │   ├── lineage_repository.py # Lineage metadata
│   │   └── exception_repository.py # Exception classifications
│   ├── rules/                    # Business rules and thresholds
│   │   ├── ex_rules.py           # EX-01 through EX-08
│   │   ├── map_rules.py          # MAP-01 through MAP-08
│   │   ├── ts_rules.py           # TS-01 through TS-03
│   │   ├── def_rules.py          # DEF-01 through DEF-02
│   │   ├── dom_wh_rules.py       # DOM-WH-01
│   │   ├── thresholds.py         # TH-01, TH-02 evaluators
│   │   └── registry.py           # Rule execution registry
│   ├── services/                 # Application services
│   │   ├── auth_service.py       # Authentication and JWT
│   │   ├── dashboard_service.py  # Dashboard metrics
│   │   ├── run_query_service.py  # Run detail queries
│   │   └── record_trace_service.py # Record trace queries
│   ├── tools/                    # MCP tool adapter interfaces
│   │   ├── mcp_t01_input_acquisition.py  # File acquisition
│   │   ├── mcp_t02_fixed_length_parser.py # Record parsing
│   │   ├── mcp_t03_reference_lookup.py   # Reference lookup
│   │   ├── mcp_t04_rules_mapping.py      # Rule execution
│   │   ├── mcp_t05_threshold_scoring.py  # Threshold evaluation
│   │   ├── mcp_t06_exception_routing.py  # Exception classification
│   │   ├── mcp_t07_audit_lineage.py      # Audit logging
│   │   ├── mcp_t08_output_packaging.py   # Output generation
│   │   └── mcp_t09_metadata_publication.py # Metadata publication
│   ├── config.py                 # Environment configuration
│   ├── main.py                   # FastAPI application entry
│   └── seed.py                   # Database seed script
├── frontend/                     # Frontend application
│   ├── src/
│   │   ├── components/           # React components
│   │   │   ├── auth/             # LoginPage, RequireAuth
│   │   │   ├── layout/           # Layout, Sidebar, Header
│   │   │   ├── dashboard/        # Dashboard, MetricsGrid, RunTable
│   │   │   ├── runs/             # RunDetail, StageTimeline
│   │   │   ├── exceptions/       # ExceptionQueue, ExceptionFilters
│   │   │   ├── records/          # RecordTrace, LineageFlow
│   │   │   ├── audit/            # AuditLineage, AuditEvents
│   │   │   └── stewardship/      # StewardshipSummary
│   │   ├── lib/                  # Shared utilities
│   │   │   ├── auth-context.tsx  # Auth provider and hooks
│   │   │   └── utils.ts          # Formatting and helpers
│   │   ├── services/
│   │   │   └── api.ts            # Centralized API client
│   │   ├── App.tsx               # Router configuration
│   │   └── main.tsx              # Application entry
│   ├── package.json              # Frontend dependencies
│   └── vite.config.ts            # Vite configuration
├── workspace/                    # File processing directories
│   ├── inbound/                  # 137-byte input files
│   ├── staging/                  # Processing workspace
│   └── outbound/                 # 187-byte output files
├── .env.example                  # Environment variable template
├── shared_config.json            # Shared frontend/backend config
├── pyproject.toml                # Python project metadata
├── start.sh / start.bat          # Startup scripts
├── stop.sh / stop.bat            # Shutdown scripts
└── README.md                     # This file
```

## API Endpoints

All endpoints under `/api/v1`:

1. **POST `/auth/login`** — Authenticate user, returns JWT token
2. **GET `/runs`** — Paginated run list with status filtering
3. **POST `/runs/execute`** — Start new run or rerun with execution_mode
4. **GET `/runs/{run_id}`** — Run detail with stage timeline and metrics
5. **GET `/exceptions`** — Exception queue with disposition/category filtering
6. **GET `/records/{trace_id}`** — Complete record trace with source, validation, enrichment, rules, thresholds, disposition, lineage
7. **GET `/audit/{run_id}`** — Audit events, metadata publications, access events

### Authentication

All endpoints except `/auth/login` require a JWT token in the `Authorization` header:

```
Authorization: Bearer <token>
```

Obtain a token via POST `/api/v1/auth/login` with credentials:

```bash
curl -X POST http://localhost:9000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin@example.com","password":"admin123"}'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLC...",
  "token_type": "Bearer",
  "user": {
    "user_id": "user_manager_001",
    "username": "admin@example.com",
    "role": "manager"
  }
}
```

## Testing

### Run Unit Tests

```bash
# Backend tests
source .venv/bin/activate
pytest tests/ -v

# Frontend tests (if implemented)
cd frontend
npm test
```

### Run Linters

```bash
# Backend (Python)
ruff check app/ --select E,F

# Frontend (TypeScript)
cd frontend
npx biome check src/
```

## Database Schema

The application uses 12 SQLite tables:

1. **users** — User accounts with roles
2. **processing_runs** — Run metadata and status
3. **run_stages** — Stage transitions per run
4. **input_records** — 137-byte input records
5. **validation_results** — Structural validation outcomes
6. **reference_lookups** — 111-byte VSAM reference enrichment
7. **rule_evaluations** — Rule execution outcomes
8. **threshold_evaluations** — Threshold evaluation outcomes
9. **exception_classifications** — Exception disposition and reasons
10. **output_records** — 187-byte output records
11. **audit_events** — Immutable audit log
12. **lineage_metadata** — Source-to-output lineage with SCD Type 2

## Five-Agent Workflow

### AGT-01: Intake Validation
- Ingests 137-byte fixed-format input files
- Validates structural integrity (exact byte length, required fields)
- Assigns unique trace_id to each record
- Records validation failures with explicit reasons

### AGT-02: Reference Enrichment
- Performs 111-byte VSAM reference lookups
- Flags missing, invalid, stale, or ambiguous reference data
- Extracts 8 reference attributes for enrichment
- Records lookup status and outcomes

### AGT-03: Rules and Thresholds
- Executes 22 named rules in deterministic order:
  - EX-01 through EX-08 (exception validation)
  - MAP-01 through MAP-08 (mapping validation)
  - TS-01 through TS-03 (timestamp validation)
  - DEF-01 through DEF-02 (definition validation)
  - DOM-WH-01 (domain warehouse validation)
- Evaluates TH-01 (exclusion > 25%) and TH-02 (UNKNOWN > 10%)
- Determines disposition: auto-complete, review-required, or blocked

### AGT-04: Output and Exception
- Generates 187-byte output records for auto-complete disposition
- Creates exception classifications for review-required and blocked
- Records explicit exclusion reasons and categories

### AGT-05: Audit and Downstream
- Publishes immutable audit events for all stage transitions
- Captures lineage metadata with SCD Type 2 fields
- Supports rerun tracking and material change detection

## Rule Execution Order

Rules execute in strict deterministic order:

| Family | Rules | Order | Purpose |
|--------|-------|-------|---------|
| EX | EX-01 to EX-08 | 1-8 | Exception validation |
| MAP | MAP-01 to MAP-08 | 9-16 | Mapping validation |
| TS | TS-01 to TS-03 | 17-19 | Timestamp validation |
| DEF | DEF-01 to DEF-02 | 20-21 | Definition validation |
| DOM-WH | DOM-WH-01 | 22 | Domain warehouse validation |

Threshold evaluation follows rule execution:
- **TH-01**: Fails if exclusion percentage > 25%
- **TH-02**: Triggers review if UNKNOWN percentage > 10%

## Disposition Classification

Every record is classified into exactly one disposition:

- **auto-complete**: All rules passed, thresholds passed, 187-byte output generated
- **review-required**: Threshold review conditions triggered or inconclusive decisions
- **blocked**: Critical validation or reference enrichment failures, no output

## Performance Targets

- **Batch validation**: 50,000 records in 10 minutes (83.3 records/second)
- **End-to-end processing**: 50,000 records in 30 minutes (27.8 records/second)
- **Availability**: 99.5% during scheduled batch windows

## Security

- **Password hashing**: bcrypt with automatic salt generation
- **JWT authentication**: 8-hour token expiration
- **Parameterized queries**: No raw SQL string interpolation
- **CORS restrictions**: Explicit allowed origins only
- **Security headers**: X-Content-Type-Options, X-Frame-Options, X-XSS-Protection
- **Rate limiting**: Login endpoint protection (future enhancement)

## User Roles

Five user roles with distinct permissions:

- **manager** — Full system access, run execution, exception review
- **operator** — Run monitoring, rerun initiation, status queries
- **data_steward** — Reference data review, stewardship metrics
- **audit_reviewer** — Audit trail access, lineage queries
- **support_admin** — User management, system configuration

## Troubleshooting

### Backend fails to start

**Problem**: `uvicorn: command not found`  
**Solution**: Activate virtual environment: `source .venv/bin/activate`

**Problem**: `JWT_SECRET environment variable is required`  
**Solution**: Set `JWT_SECRET` in `.env` file or environment

### Frontend fails to start

**Problem**: `npm: command not found`  
**Solution**: Install Node.js 18+ from [nodejs.org](https://nodejs.org)

**Problem**: Frontend cannot reach backend API  
**Solution**: Check `frontend/.env` has correct `VITE_API_URL=http://localhost:9000`

### Login fails

**Problem**: `401 Unauthorized` on login  
**Solution**: Verify credentials match seeded users (admin@example.com / admin123)

**Problem**: `CORS error` in browser console  
**Solution**: Check backend `CORS_ORIGINS` includes frontend URL (http://localhost:5173)

### Port conflicts

**Problem**: `Port 9000 already in use`  
**Solution**: start.sh automatically finds next available port, or set `BACKEND_PORT` in `.env`

## Development

### Adding new rules

1. Create rule in appropriate family file (`app/rules/ex_rules.py`, etc.)
2. Register in `app/rules/registry.py` with execution order
3. Add unit tests in `tests/test_rules/`
4. Update documentation

### Adding new API endpoints

⚠️ **Warning**: System is constrained to 7 REST endpoints maximum.  
Adding new endpoints requires removing existing ones or architectural approval.

## Production Deployment

⚠️ **This is an MVP for development/demo purposes.**

For production deployment:
- Generate strong JWT_SECRET: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- Use production-grade database (PostgreSQL recommended over SQLite)
- Enable HTTPS/TLS
- Configure rate limiting
- Set up process supervision (systemd, supervisor)
- Configure log aggregation
- Implement backup and disaster recovery
- Review and harden CORS settings
- Enable security monitoring

## License

Copyright © Cleveland-Cliffs. All rights reserved.

## Support

For technical support or questions, contact the IT Help Desk.
