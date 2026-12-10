# NEXUS OS — Autonomous AI Engineering & Cloud Operations Platform

NEXUS OS transforms high-level engineering objectives into executable, observable, and verifiable workflows using multi-agent AI, RAG, MCP, distributed systems, and cloud-native infrastructure.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    REACT FRONTEND                       │
│                 Mission Control UI                      │
│  Dashboard · Missions · Agents · Security · Deploy     │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP / WebSocket
┌──────────────────────▼──────────────────────────────────┐
│                  FASTAPI BACKEND                        │
│               Python REST API + WebSocket               │
├─────────────────────────────────────────────────────────┤
│  Orchestrator     │  MCP Tool Router   │  RAG Engine   │
│  (LangGraph)      │  (Authorization)   │  (pgvector)   │
├─────────────────────────────────────────────────────────┤
│  Security Scanner │  Code Intelligence │  Deployment   │
│  (SAST/Secrets)   │  (Repo Analysis)   │  (Docker/K8s) │
├─────────────────────────────────────────────────────────┤
│  Observability    │  Incident Detector │  WebSocket    │
│  (Metrics)        │  (RCA Engine)      │  (Real-time)  │
└─────────────────────────────────────────────────────────┘
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
    PostgreSQL    Redis        LLM API
    (pgvector)    (Cache)     (OpenAI)
```

## Core Loop

```
Understand → Plan → Delegate → Retrieve Context → Use Tools → Execute → Validate → Approve → Observe → Report
```

## Project Structure

```
nexus-os/
├── backend/              # Python/FastAPI REST API
│   ├── app/
│   │   ├── api/          # REST endpoints (Auth, Missions, Agents, etc.)
│   │   ├── core/         # Config, Database, Security, Events
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── services/     # Business logic layer
│   │   ├── orchestrator/ # LangGraph mission orchestration
│   │   ├── mcp/          # MCP Tool Router
│   │   ├── security/     # SAST, secrets scanning
│   │   ├── code_intelligence/  # Repository analysis
│   │   ├── rag/          # RAG with pgvector
│   │   ├── deployment/   # Docker, K8s, Helm generators
│   │   ├── observability/# Metrics tracking
│   │   ├── incidents/    # Incident detection & RCA
│   │   ├── realtime/     # WebSocket manager
│   │   └── main.py       # FastAPI application
│   ├── tests/            # Pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/             # React + TypeScript + Tailwind
│   ├── src/
│   │   ├── pages/        # Dashboard, Missions, Agents, Security, etc.
│   │   ├── components/   # Layout, shared components
│   │   ├── services/     # API client (Axios)
│   │   ├── store/        # Zustand auth store
│   │   ├── types/        # TypeScript types
│   │   └── styles/       # Tailwind CSS
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── Makefile
└── .env.example
```

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- Docker & Docker Compose

### Option 1: Docker Compose (Recommended)

```bash
cp .env.example .env  # Add your LLM_API_KEY
docker-compose up -d
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Database
The app uses PostgreSQL with pgvector. Docker Compose starts a ready-to-use instance. Tables are auto-created on startup (use Alembic for production migrations).

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /api/auth/register | Register user |
| POST | /api/auth/login | Login |
| GET | /api/auth/me | Current user |
| POST | /api/missions | Create mission |
| GET | /api/missions | List missions |
| GET | /api/missions/{id} | Get mission |
| POST | /api/missions/{id}/start | Start mission |
| POST | /api/missions/{id}/cancel | Cancel mission |
| GET | /api/missions/{id}/tasks | List tasks |
| GET | /api/agents | List agents |
| POST | /api/repositories/connect | Connect repo |
| GET | /api/repositories | List repos |
| GET | /api/security/findings | Security findings |
| GET | /api/deployments | Deployments |
| GET | /api/incidents | Incidents |
| POST | /api/approvals/{id}/approve | Approve action |
| POST | /api/approvals/{id}/deny | Deny action |
| WS | /ws/missions/{id} | Live mission events |

## Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Tailwind CSS, React Router, React Query, Zustand, React Flow |
| Backend | Python 3.12, FastAPI, SQLAlchemy (async), Pydantic |
| Database | PostgreSQL 16 + pgvector |
| Cache | Redis 7 |
| Auth | JWT (python-jose, bcrypt) |
| AI | OpenAI API, LangGraph |
| Orchestration | LangGraph state machine |
| Real-time | WebSocket (FastAPI) |
| Monitoring | OpenTelemetry, Prometheus |
| Containers | Docker, Docker Compose |
| CI/CD | GitHub Actions |

## Security Model

- JWT authentication with role-based access control
- Tool-level authorization with risk classification (LOW/MEDIUM/HIGH/CRITICAL)
- Human approval required for HIGH and CRITICAL actions
- Full audit trail for all mission events, tool calls, and approvals
- Input validation and output sanitization

## License

MIT License
