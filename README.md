# 🚀 AI Research Copilot

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.0-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v4.0-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5.23-FF6F61?style=for-the-badge)](https://www.trychroma.com/)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-green.style=for-the-badge)](LICENSE)

An enterprise-grade, multimodal AI copilot and research synthesis engine built with **Domain-Driven Design (DDD)** and **Clean Architecture**. Integrates **Google Gemini 1.5 Pro / Vision**, **ChromaDB**, **LangChain**, and **CrewAI Multi-Agent Teams** for high-precision RAG querying, visual diagram analysis, and automated research report synthesis.

---

## ✨ Key Features

- **🌐 Multimodal RAG Pipeline**: Ingest text documents (`.pdf`, `.txt`, `.md`, `.docx`) and images (`.png`, `.jpg`) with visual OCR text extraction.
- **⚡ Real-time SSE Token Streaming**: Ultra-fast interactive AI response streaming over Server-Sent Events.
- **🤖 CrewAI Multi-Agent Research Studio**: Sequential team of specialized AI agents (Research Agent, Vision Agent, Synthesis Agent) synthesizing publication-grade Markdown reports.
- **🔒 Enterprise Security**: Decoupled JWT access/refresh token authentication, bcrypt password hashing, and user-isolated document vaults.
- **💎 Sleek Glassmorphism Dark UI**: Built with React 19, TypeScript, and Tailwind CSS v4 featuring fluid animations, responsive layouts, and interactive citations.
- **🐳 Full Containerization**: One-command orchestrations via `docker-compose` with PostgreSQL 16 relational storage and ChromaDB 0.5.23 vector storage.

---

## 🛠️ Technology Stack

| Layer | Technologies & Frameworks |
|:---|:---|
| **Frontend UI** | React 19, TypeScript 5.7, Vite 6, Tailwind CSS v4, Lucide Icons, Axios |
| **Backend REST API** | Python 3.12, FastAPI 0.115+, Pydantic v2, Uvicorn, SSE-Starlette |
| **Database & Vectors** | PostgreSQL 16 (AsyncSQLAlchemy 2.0, Alembic), ChromaDB 0.5.23 |
| **AI & Orchestration** | Google Gemini (1.5 Pro, Vision, text-embedding-004), LangChain, CrewAI 0.100+ |
| **DevOps & Testing** | Docker, Docker Compose, Pytest (204 unit tests), ESLint |

---

## 📁 Repository Structure

```text
ai-research-copilot/
├── backend/                  # FastAPI Clean Architecture Application
│   ├── src/
│   │   ├── domain/           # Entities, Value Objects, Repository Interfaces
│   │   ├── application/      # Use-Cases, DTOs
│   │   ├── infrastructure/   # Database, Vector Store, Gemini AI, CrewAI Agents
│   │   ├── presentation/     # FastAPI Routers, Schemas, Dependency Container
│   │   └── workers/          # Background Document Workers
│   ├── tests/                # Unit & Integration Tests (204 Passing)
│   └── requirements.txt      # Pinned Dependencies
├── frontend/                 # React 19 SPA Frontend
│   ├── src/
│   │   ├── components/       # UI Components (Chat, Vault, Studio, Layout)
│   │   ├── context/          # Auth Context & JWT Interceptors
│   │   ├── services/         # Axios API Services
│   │   └── types/            # TypeScript Interfaces
│   └── package.json
├── docker-compose.yml        # Multi-Container Stack (Postgres, ChromaDB, Backend, Frontend)
├── .env.example              # Environment Configuration Template
├── README.md                 # Project Documentation
├── DEPLOYMENT.md             # Production Deployment Guide
├── ARCHITECTURE.md           # System Architecture & Diagrams
├── API.md                    # REST API OpenAPI Documentation
├── CHANGELOG.md              # Project Changelog
├── RELEASE_NOTES.md          # Version 1.0.0 Release Notes
└── CONTRIBUTING.md           # Contribution Guidelines
```

---

## ⚡ Quick Start

### Prerequisites
- [Docker & Docker Compose](https://docs.docker.com/get-docker/) installed.
- (Optional) Python 3.12+ and Node.js 20+ for local development without Docker.

### 1. Clone & Configure
```bash
git clone https://github.com/mubeenah-collab/ai-research-copilot.git
cd ai-research-copilot
cp .env.example .env
```
*(Optionally set `GOOGLE_API_KEY` in `.env` to use live Gemini LLM APIs; defaults to mock fallbacks if unprovided).*

### 2. Launch with Docker Compose
```bash
docker compose up -d --build
```

Access the application services at:
- **Frontend SPA**: `http://localhost:3000`
- **FastAPI REST API Docs**: `http://localhost:8000/docs`
- **ChromaDB Vector Store**: `http://localhost:8001`
- **PostgreSQL Database**: `localhost:5432`

---

## 📖 Documentation Quick Links

- 📐 [Architecture & System Diagrams](file:///c:/AI%20Copilot/ARCHITECTURE.md)
- 📡 [API Specification](file:///c:/AI%20Copilot/API.md)
- 🚀 [Deployment Guide](file:///c:/AI%20Copilot/DEPLOYMENT.md)
- 📋 [Release Notes v1.0.0](file:///c:/AI%20Copilot/RELEASE_NOTES.md)
- 📝 [Changelog](file:///c:/AI%20Copilot/CHANGELOG.md)
- 🤝 [Contributing Guidelines](file:///c:/AI%20Copilot/CONTRIBUTING.md)

---

## ⚖️ License

Distributed under the MIT License. See `LICENSE` for details.
