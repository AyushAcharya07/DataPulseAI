<div align="center">

<img src="datapulse_readme_assets/datapulse-ai-banner.png" alt="DataPulse AI — Intelligent Data Pipeline Monitoring and AI Investigation" width="100%" />

# DataPulse AI

### Intelligent Data Pipeline Monitoring, Data Quality & AI Investigation

**Bring Your Own Pipeline (BYOP). Keep your ETL. Gain operational visibility.**

[Overview](#-what-is-datapulse-ai) · [Architecture](#-architecture) · [Tech Stack](#-technology-stack) · [Getting Started](#-getting-started) · [Roadmap](#-roadmap)

</div>

---

## 🚀 What is DataPulse AI?

DataPulse AI is a local-first, full-stack data pipeline management and observability platform. It is being built to help developers register their own Python ETL pipelines, manage pipeline metadata, execute jobs in isolated environments, inspect run history and operational signals, and investigate issues with evidence-grounded AI assistance.

The project follows a **Bring Your Own Pipeline** approach: users bring their Python ETL scripts, dependencies and configuration rather than rewriting their workflows for a proprietary engine.

> **Project status:** Active development. The application foundation, authentication and workspace isolation, pipeline registration foundation, and initial frontend workspace are implemented. The complete asynchronous execution lifecycle, monitoring workflows, data-quality engine, incident management and AI investigation are planned milestones—not yet presented as completed features.

## ✨ Product direction

| Capability | Purpose | Status |
|---|---|---|
| Pipeline Registry | Register and manage Python pipeline metadata and entry points | Foundation implemented; workflows evolving |
| Authentication & Workspaces | User accounts, sessions and workspace-scoped access | Implemented; continued hardening planned |
| Isolated Execution | Run user pipelines in isolated Docker containers | Execution foundation exists; end-to-end run lifecycle pending |
| Run Monitoring | Inspect status, duration, logs and metrics | Planned/in progress |
| Data Quality | Apply deterministic checks such as null, duplicate and schema validation | Planned |
| Incident Management | Categorise failures and track investigation status | Planned |
| AI Investigation | Explain runs using logs, metrics and quality evidence | Planned |

## 🧭 How the platform is intended to work

1. **Register** a Python ETL pipeline and its dependencies/configuration.
2. **Associate** the input dataset and configuration for a run.
3. **Execute** the job in an isolated Docker environment through a background execution service.
4. **Observe** run state, structured logs, duration and record-level metrics.
5. **Validate** outputs with deterministic data-quality rules.
6. **Investigate** failures with AI-generated explanations grounded in run evidence.
7. **Review** recommended actions. AI suggestions remain advisory and do not modify production data automatically.

## 🏗️ Architecture

The target architecture separates the web/API layer, durable metadata, background execution and AI interpretation. Pipeline code must not execute inside the FastAPI request process.

```mermaid
flowchart TB
    U[User] --> UI[React + TypeScript UI]
    UI --> API[FastAPI REST API]
    API --> DB[(PostgreSQL)]
    API --> REG[Pipeline Registry]
    API --> Q[Background Task Queue\nCelery + Redis — planned]
    Q --> W[Isolated Python Worker\nDocker]
    W --> ETL[User ETL Scripts + Datasets]
    W --> DB
    DB --> OBS[Run Metadata, Logs & Quality Results]
    OBS --> AI[AI Investigation Service — planned]
    AI --> UI
```

### Engineering principles

- Keep pipeline registration separate from execution.
- Run user-supplied Python only in isolated containers, never directly inside the API process.
- Use deterministic code for execution, metrics, validation and safety; use AI for interpretation and recommendations.
- Associate input datasets with individual executions.
- Sanitize logs and context before any future LLM analysis.
- Keep AI recommendations advisory; require human review before remediation.
- Prefer free and open-source components. Discuss paid services before introducing them.
- Clearly distinguish implemented functionality from concepts and planned work.

## 🧰 Technology Stack

### Frontend

- React 19
- TypeScript
- Vite
- Tailwind CSS 4
- React Router
- TanStack Query
- Recharts
- Lucide React

### Backend & Data

- Python
- FastAPI
- PostgreSQL
- Psycopg
- Pandas
- Uvicorn
- python-dotenv
- python-multipart

### Execution & Developer Tooling

- Docker for isolated pipeline execution
- Celery + Redis are planned for asynchronous task orchestration
- Pytest
- Ruff
- pre-commit
- Git and GitHub

## 🖥️ Application Preview

The application uses a dark navy interface with violet/indigo accents and a custom DataPulse pulse mark. The current frontend includes the application shell, navigation, an Overview dashboard foundation, and a Pipeline Registry interface.

> Add real, current application screenshots here as the corresponding workflows stabilise. The banner above is a conceptual project illustration, not a screenshot of a live dashboard.

Suggested screenshot locations:

```text
docs/
└── screenshots/
    ├── overview.png
    ├── pipeline-registry.png
    ├── pipeline-details.png
    └── execution-details.png
```

When adding screenshots, use relative links, for example: `![Overview](docs/screenshots/overview.png)`.

## 📦 Getting Started

### Prerequisites

- Python 3.11 or a project-compatible Python version
- Node.js and npm
- PostgreSQL
- Docker Desktop (for isolated pipeline execution components)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/AyushAcharya07/DataPulseAI.git
cd DataPulseAI
```

### 2. Set up the Python environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure the backend

Configure the PostgreSQL connection and other required settings using the environment-variable names and defaults defined by the current backend configuration. Keep credentials in a local environment file; never commit secrets. Ensure PostgreSQL is running and apply the repository's database migrations before starting the API.

### 4. Install frontend dependencies

```bash
cd frontend
npm install
```

### 5. Start the services

Start the FastAPI application using the entry point and command configured in the repository. In a separate terminal, start the frontend development server:

```bash
cd frontend
npm run dev
```

> **Development note:** Backend startup, database migration and environment configuration are evolving. Check the current project configuration and migration instructions before running the stack; this README intentionally does not invent environment-variable names or claim a one-command Docker Compose setup that has not yet been verified.

### 6. Build the frontend for production

```bash
cd frontend
npm run build
```

## 🧪 Testing & Quality

Backend tests are maintained with Pytest. Frontend production compilation is verified with the Vite build (`tsc -b` and `vite build`). Ruff and pre-commit are used for Python formatting and repository checks.

Run the backend tests from the repository root:

```bash
pytest
```

Run the frontend production build:

```bash
cd frontend
npm run build
```

**Latest project checkpoint (6 December 2026):** the developer-reported backend suite passed **176 tests**. Password-recovery end-to-end validation passed **9/9 checks**. These are checkpoint results, not a guarantee that every future branch revision has been re-tested.

## 🔐 Security & Safety

- Never commit `.env` files, credentials, tokens, private keys or customer data.
- Keep database credentials least-privileged.
- Do not execute arbitrary user pipeline code inside the FastAPI process.
- Restrict pipeline execution to registered pipelines and configured entry points.
- Apply container resource limits and least-privilege settings as execution hardening is completed.
- Sanitize logs and redact secrets before any future AI analysis.
- Validate AI response structure and keep recommendations separate from verified metrics.

## 🗺️ Roadmap

| Milestone | Focus | Goal |
|---|---|---|
| M0 | Setup | Reproducible local development foundation |
| M1 | Registry | Create and manage pipeline metadata |
| M2 | Run Engine | Asynchronous execution and persisted run lifecycle |
| M3 | Monitoring UI | Run status, metrics, logs and history |
| M4 | Data Quality | Reusable deterministic validation rules |
| M5 | Incidents | Failure categorisation and incident workflow |
| M6 | AI Investigation | Evidence-grounded root-cause analysis and recommendations |
| M7 | Hardening | Security, retries, recovery, tests and reproducible documentation |
| M8 | Advanced | Optional scheduling, anomaly detection and dependency graphs |

The immediate engineering direction is to complete frontend authentication/session polish and then build the authenticated execution APIs and lifecycle.

## 🤝 Development Workflow

- Work incrementally and validate each milestone.
- Keep frontend and backend dependencies separate.
- Inspect `git status` before staging and stage only intended files.
- Preserve local runtime data and secrets outside version control.
- Run tests and the frontend production build before merging relevant changes.
- Update project status and documentation after meaningful milestones.

## 👨‍💻 Author

**Ayush Acharya**
GitHub: [@AyushAcharya07](https://github.com/AyushAcharya07)

## 📄 License

No license has been specified yet. Until a license is added to the repository, do not assume the project is open-source for reuse or redistribution.

---

<div align="center">

**DataPulse AI** · Making data pipelines easier to operate, understand and trust.

</div>
