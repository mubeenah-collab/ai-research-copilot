# 🚀 AI Research Copilot — Production Enterprise SaaS

[![Production Ready](https://img.shields.io/badge/Production_Ready-100%25-brightgreen?style=for-the-badge&logo=vercel)](https://vercel.com)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.0-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5.23-FF6F61?style=for-the-badge)](https://www.trychroma.com/)
[![Render](https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com)
[![License](https://img.shields.io/badge/License-MIT-green.style=for-the-badge)](LICENSE)

An enterprise-grade, multimodal AI copilot and research synthesis engine designed with **Domain-Driven Design (DDD)** and **Clean Architecture**. Integrates **Google Gemini 1.5 Pro / Vision**, **ChromaDB**, **LangChain**, and **CrewAI Multi-Agent Teams** for high-precision grounded RAG querying, visual diagram analysis, interactive source citations, and automated research report synthesis.

Ready for production deployment on **Vercel** (Frontend) and **Render** (Backend API + Managed PostgreSQL).

---

## ✨ Production Features & Audit Summary

- **🌐 Grounded Multimodal RAG Pipeline**: Ingest textual documents (`.pdf`, `.txt`, `.md`, `.docx`, `.csv`, `.xlsx`) and visual media (`.png`, `.jpg`) with fallback OCR text extraction.
- **🏷️ Strict Citation & Grounding Engine**: Answers are strictly grounded in retrieved passages with interactive inline citation badges (`↗ 1`) and scroll-to-source highlighting.
- **🤖 CrewAI Multi-Agent Research Studio**: Specialized multi-agent crews synthesize comprehensive publication-grade markdown research reports.
- **🔒 Enterprise Security**: Decoupled JWT authentication (access & refresh tokens), bcrypt password hashing, input validation, and user-isolated document vaults.
- **💎 Glassmorphic Dark Design**: Built with React 19, TypeScript, and Tailwind CSS v4 featuring fluid micro-animations, loading skeletons, responsive layouts, and interactive components.
- **⚡ Production Operational Readiness**:
  - `postgresql+asyncpg` driver scheme auto-sanitization for Render PostgreSQL.
  - Automatic fallback from ChromaDB HTTP mode to embedded `PersistentClient`.
  - Rate limiting via `slowapi` and CORS enforcement.
  - Zero hardcoded secrets, Pydantic v2 type safety.

---

## 🛠️ Technology Stack

| Layer | Technologies & Frameworks |
|:---|:---|
| **Frontend UI (Vercel)** | React 19, TypeScript 5.7, Vite 6, Tailwind CSS v4, Lucide Icons, Axios |
| **Backend API (Render)** | Python 3.12, FastAPI 0.115+, Pydantic v2, Uvicorn, SSE-Starlette, SlowAPI |
| **Database & Vectors** | PostgreSQL 16 (AsyncSQLAlchemy 2.0, Alembic), ChromaDB 0.5.23 |
| **AI & Orchestration** | Google Gemini (1.5 Pro, Vision, text-embedding-004), LangChain, CrewAI |
| **DevOps & Deploy** | Vercel (`vercel.json`), Render (`render.yaml`), Docker Compose, Pytest |

---

## 🏗️ System Architecture

```text
                     ┌────────────────────────┐
                     │    Vercel Frontend     │
                     │  (React 19 + Vite SPA) │
                     └───────────┬────────────┘
                                 │ REST API (JWT Auth)
                                 ▼
                     ┌────────────────────────┐
                     │   Render Web Service   │
                     │   (FastAPI Backend)    │
                     └────┬──────────────┬────┘
                          │              │
       ┌──────────────────┴─┐          ┌─┴──────────────────┐
       │ Render PostgreSQL  │          │ Embedded ChromaDB  │
       │ (Users, Docs, Msg) │          │ (3072-dim Vectors) │
       └────────────────────┘          └────────────────────┘
                                         │
                                         ▼
                               ┌───────────────────┐
                               │ Google Gemini API │
                               │ (LLM / Embeddings)│
                               └───────────────────┘
```

---

## 🚀 Live Deployment Guide

### Deploy Backend to Render

1. Create a **New Blueprint Instance** on [Render](https://dashboard.render.com/).
2. Connect this repository — Render automatically provisions:
   - PostgreSQL Database (`ai-copilot-db`)
   - Backend Web Service (`ai-copilot-backend`)
   - Persistent Disk (`ai-copilot-storage`)
3. Add your `GOOGLE_API_KEY` under Environment Variables in Render.

### Deploy Frontend to Vercel

1. Import this repository into [Vercel](https://vercel.com/new).
2. Set root directory to `frontend`.
3. Add Environment Variable:
   - `VITE_API_URL`: `https://your-backend.onrender.com/api/v1`
4. Click **Deploy**.

For detailed setup instructions, see 🚀 [DEPLOYMENT.md](file:///c:/AI%20Copilot/DEPLOYMENT.md).

---

## 📁 Repository Structure

```text
ai-research-copilot/
├── backend/                  # FastAPI Clean Architecture Application
│   ├── src/
│   │   ├── domain/           # Entities, Value Objects, Repository Interfaces
│   │   ├── application/      # Use-Cases, DTOs
│   │   ├── infrastructure/   # Database, Vector Store, Gemini AI, CrewAI Agents
│   │   └── presentation/     # FastAPI Routers, Schemas, Dependency Container
│   ├── tests/                # Comprehensive Test Suite
│   ├── pyproject.toml
│   └── requirements.txt      # Pinned Dependencies
├── frontend/                 # React 19 SPA Frontend
│   ├── src/
│   │   ├── components/       # UI Components (Chat, Vault, Studio, Layout)
│   │   ├── context/          # Auth Context & Interceptors
│   │   └── api/              # Axios API Services & Client
│   ├── vercel.json           # Vercel Deployment Configuration
│   └── package.json
├── render.yaml               # Render Infrastructure Blueprint (IaC)
├── vercel.json               # Root Vercel Build Configuration
├── docker-compose.yml        # Docker Orchestration Stack
├── .env.example              # Environment Configuration Template
├── README.md                 # Project Documentation
├── DEPLOYMENT.md             # Production Deployment Guide
└── LICENSE                   # MIT License
```

---

## ⚡ Local Quick Start (Docker)

```bash
cp .env.example .env
docker compose up -d --build
```

Access local endpoints:
- **Frontend SPA**: `http://localhost:3000`
- **Interactive Demo**: `http://localhost:3000/demo.html`
- **FastAPI OpenAPI Docs**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

---

## ⚖️ License

Distributed under the MIT License. See `LICENSE` for details.
