# 📜 Changelog

All notable changes to the **AI Research Copilot** project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-07-23

### 🚀 Added
- **Core Domain & Clean Architecture Foundation (Modules 1–4)**:
  - Enterprise Domain-Driven Design (DDD) layer containing core entities (`User`, `Document`, `Chunk`, `Conversation`, `Message`, `Report`, `Session`).
  - Strict Value Objects (`Email`, `PasswordHash`, `JWTToken`, `DocumentType`, `DocumentStatus`, `Role`).
  - Comprehensive Domain Exceptions (`DomainValidationError`, `NotFoundError`, `UnauthorizedError`, `DuplicateResourceError`).
  - Pydantic v2 configuration system (`AppSettings`, `DatabaseConfig`, `SecurityConfig`, `AIConfig`, `VectorStoreConfig`).

- **Vector Store & Ingestion Engine (Modules 5–6)**:
  - ChromaDB HTTP repository integration supporting vector similarity search (`0.5.23` pinned image & client).
  - Multi-format document loader supporting `.pdf`, `.txt`, `.md`, `.docx`, and image OCR (`.png`, `.jpg`) via Tesseract OCR.
  - Sliding-window text splitter producing overlapping token chunks.

- **AI Service Layer (Modules 7–8)**:
  - `GeminiEmbeddingService` with 768-dimensional embeddings via Google `text-embedding-004`.
  - `GeminiLLMService` supporting text generation and real-time SSE token streaming via `gemini-1.5-pro`.
  - `GeminiVisionService` supporting visual VLM analysis and diagram descriptions.
  - JWT Authentication Service with Access Tokens (15m) and Refresh Tokens (7d), bcrypt password hashing, and user-isolated repositories.

- **Multi-Agent Teams & Background Processing (Modules 9–10)**:
  - CrewAI Multi-Agent Research Studio featuring sequential execution of Research Agent, Vision Agent, and Synthesis Agent.
  - Asynchronous background document processing worker `process_document_background`.
  - `MultimodalOrchestrator` supporting Pure Text RAG, Pure Vision VLM, and Hybrid Text + Image context fusion.

- **Use-Cases & Presentation REST API (Modules 11–12)**:
  - Clean Use-Cases (`RegisterUser`, `AuthenticateUser`, `RefreshToken`, `UploadDocument`, `ListDocuments`, `DeleteDocument`, `ChatUseCase`, `GenerateReportUseCase`).
  - FastAPI Routers (`/auth`, `/documents`, `/chat`, `/reports`, `/health`) with OpenAPI annotations.
  - Centralized Dependency Injection Container with automatic router inclusion (`_try_include`).

- **React 19 Frontend SPA (Modules 14–15)**:
  - Glassmorphism Dark Mode design system built with Tailwind CSS v4, Lucide icons, and Outfit / Inter typography.
  - Auth Context with JWT local storage persistence and automatic Axios token refresh interceptors.
  - Interactive Copilot Chat interface with SSE streaming support and source citations drawer.
  - Document Vault UI with drag-and-drop dropzone, status badges, and polling updates.
  - Report Studio UI with multi-document picker, CrewAI synthesis trigger, and Markdown export functionality.

- **E2E Integration & Verification (Module 16)**:
  - Comprehensive 16-point integration test suite running against live Docker stack.
  - Full Docker Compose stack (`PostgreSQL 16`, `ChromaDB 0.5.23`, `FastAPI Backend`, `React Frontend`).

### 🔧 Fixed & Optimized
- **Config & Dependency Pins**:
  - Sanitized `LOG_FILE` environment parsing to strip inline comment strings.
  - Added `email-validator==2.2.0` dependency required by Pydantic `EmailStr`.
  - Pinned `langchain-openai==0.2.14` and `grpcio-status==1.71.2` to eliminate build-time backtracking.
  - Fixed FastAPI HTTP 204 endpoints with `response_class=Response, response_model=None`.
  - Pinned `chromadb/chroma:0.5.23` Docker image to match python client version and prevent `KeyError: '_type'` JSON schema mismatch.
  - Added graceful API key validation and deterministic mock vector fallbacks for Gemini AI services during offline or keyless testing.
  - Fixed method indentation in `GeminiEmbeddingService` and ensured transaction `commit()` calls across repositories.
  - Resolved FastAPI `Depends` injection issues in background document workers and routers.
