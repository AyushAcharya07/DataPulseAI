
# DataPulse AI

**Intelligent Data Pipeline Management, Execution and Monitoring Platform**

DataPulse AI is a data pipeline management platform designed to help users register, execute, monitor and investigate their Python-based ETL pipelines.

The platform follows a Bring Your Own Pipeline (BYOP) approach, allowing users to bring their own Python scripts, dependencies and configurations without modifying the platform's source code.

## Project Vision

The goal of DataPulse AI is to simplify the management of data pipelines through a unified platform that combines:

- Pipeline registration and management.
- Isolated pipeline execution.
- Dataset management.
- Execution monitoring and metadata.
- Log and error analysis.
- AI-assisted failure investigation (planned).

## Technology Stack

### Backend
- Python
- FastAPI
- PostgreSQL
- Pandas
- Docker
- Uvicorn
- Psycopg

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query
- Recharts
- Lucide React

### Development Environment
- Git and GitHub
- Windows / Linux / WSL
- Docker

## Architecture Overview

DataPulse AI follows a modular architecture with separate frontend, backend, database, storage and execution responsibilities.

```text
                User
                 |
                 v
          React Frontend
                 |
                 v
            FastAPI
                 |
       +---------+----------+
       |         |          |
       v         v          v
   Pipeline   Database   Storage
   Services   Layer      Layer
       |
       v
  Execution Engine
       |
       v
 Isolated Docker
  Containers
       |
       v
 Execution Results,
 Logs and Metadata
```

## Repository Structure

```text
DataPulseAI/
|
|-- datapulse/
|   |-- api/
|   |-- db/
|   |-- execution/
|   |-- services/
|   |-- storage/
|
|-- frontend/
|   |-- public/
|   |-- src/
|       |-- components/
|       |-- hooks/
|       |-- pages/
|       |-- services/
|       |-- types/
|
|-- migrations/
|-- tests/
|-- e2e_test/
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## Current Features

### Backend
- PostgreSQL database integration.
- Pipeline registration and repository layer.
- Multiple pipeline registration.
- Local storage abstraction.
- Pipeline resolution.
- Docker-based execution components.
- Execution metadata and metrics.
- Database migration runner.
- FastAPI health and pipeline registration endpoints.

### Frontend
- React and TypeScript application setup.
- Reusable UI components.
- Landing page.
- Platform overview.
- Feature showcase.
- How-it-works section.
- AI investigation concept showcase.

## Getting Started

### Prerequisites

- Python 3.11 or compatible version.
- Node.js and npm.
- PostgreSQL.
- Docker.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/AyushAcharya07/DataPulseAI.git
cd DataPulseAI
```

### 2. Set up the Python environment

```bash
python -m venv venv
```

Activate the environment.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a local `.env` file in the project root.

Configure the required database and application settings according to the backend configuration.

Never commit `.env` or other secret files.

### 4. Set up the frontend

```bash
cd frontend
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend development server is available at:

`http://localhost:5173/`

Build the frontend:

```bash
npm run build
```

### 5. Run the backend

From the repository root, activate the Python environment and start the FastAPI application:

```bash
uvicorn datapulse.api.main:app --reload
```

The API health endpoint is:

`http://127.0.0.1:8000/health`

API documentation:

`http://127.0.0.1:8000/docs`

Ensure PostgreSQL and the required environment configuration are available before starting the backend.

## API Capabilities

Currently implemented API capabilities include:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health check |
| GET | `/api/v1/pipelines/` | List registered pipelines |
| POST | `/api/v1/pipelines/` | Register a pipeline |

Additional API capabilities will be introduced as the platform develops.

## Development Roadmap

- [x] Backend foundation.
- [x] Pipeline registration.
- [x] PostgreSQL integration.
- [x] Docker execution foundation.
- [x] Execution metadata and metrics.
- [x] FastAPI registration API.
- [x] Initial frontend landing page.
- [ ] Application dashboard.
- [ ] Pipeline Registry interface.
- [ ] Dataset management.
- [ ] Execution management interface.
- [ ] Frontend-backend integration.
- [ ] AI-powered failure investigation.
- [ ] Authentication and authorization.
- [ ] End-to-end testing and deployment.

## Development Philosophy

DataPulse AI is being developed with the following principles:

- Modular and maintainable architecture.
- Open-source technologies.
- Local-first and zero-budget development.
- Secure and isolated pipeline execution.
- Extensible pipeline registration.
- Reliable execution monitoring.
- Practical AI-assisted investigation.

## Project Status

**Development Stage: Initial Foundation (V1)**

DataPulse AI is an actively developed project. Features listed as planned or incomplete should not be considered production-ready.

## License

License to be determined.
