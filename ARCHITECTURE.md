# 📐 Architecture Documentation & System Diagrams

**AI Research Copilot** is designed following **Domain-Driven Design (DDD)** and **Clean Architecture** principles. The system enforces strict separation of concerns, ensuring high testability, maintainability, and modular replacement of AI infrastructure.

---

## 🏛️ Layered Clean Architecture

```mermaid
graph TD
    subgraph Presentation_Layer ["1. Presentation Layer (FastAPI & React)"]
        UI["React 19 Glassmorphism SPA"]
        Router["FastAPI Routers (/auth, /documents, /chat, /reports)"]
        DI["Dependency Injection Container"]
    end

    subgraph Application_Layer ["2. Application Layer (Use Cases & DTOs)"]
        ChatUC["ChatUseCase"]
        UploadUC["UploadDocumentUseCase"]
        ReportUC["GenerateReportUseCase"]
        DTOs["DTO Schemas & Data Contracts"]
    end

    subgraph Domain_Layer ["3. Domain Layer (Pure Enterprise Business Rules)"]
        Entities["Domain Entities (User, Document, Chunk, Conversation, Message, Report)"]
        VOs["Value Objects (Email, JWTToken, DocumentType)"]
        Interfaces["Repository & Service Interfaces (IDocumentRepository, IEmbeddingService)"]
    end

    subgraph Infrastructure_Layer ["4. Infrastructure Layer (Database & External AI)"]
        DB["PostgreSQL 16 (AsyncSQLAlchemy 2.0 & Alembic)"]
        Chroma["ChromaDB 0.5.23 Vector Store HTTP Server"]
        Gemini["Google Gemini SDK (text-embedding-004, gemini-1.5-pro, Vision)"]
        CrewAI["CrewAI Multi-Agent Orchestrator (Research, Vision, Synthesis Agents)"]
    end

    UI -->|HTTP / REST / SSE| Router
    Router -->|Resolves Dependencies| DI
    Router -->|Executes| Application_Layer
    Application_Layer -->|Manipulates| Domain_Layer
    Infrastructure_Layer -->|Implements| Interfaces
```

---

## 🔄 Multimodal RAG Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Frontend as React 19 Frontend
    participant API as FastAPI REST API
    participant Worker as Background Worker
    participant Chroma as ChromaDB Vector Store
    participant PG as PostgreSQL DB
    participant Gemini as Google Gemini API

    User->>Frontend: Upload Document (.pdf, .png)
    Frontend->>API: POST /api/v1/documents/upload
    API->>PG: Save Document (status: PENDING)
    API-->>Frontend: HTTP 202 Accepted (Document ID)

    Note over Worker: Background Processing Worker
    API->>Worker: Trigger process_document_background()
    Worker->>Worker: Parse text / Extract Visual OCR
    Worker->>Worker: Split text into sliding window chunks
    Worker->>Gemini: Generate 768-dim Embeddings
    Worker->>Chroma: Insert Vectors & Metadatas
    Worker->>PG: Save Chunks & Update (status: COMPLETED)

    User->>Frontend: Send Query ("Explain architecture diagram")
    Frontend->>API: POST /api/v1/chat
    API->>Gemini: Embed Query Vector
    API->>Chroma: Search Nearest Vector Chunks
    Chroma-->>API: Top-N Relevant Passages
    API->>Gemini: Synthesize Grounded Answer + Citations
    API-->>Frontend: Return Answer with Source Citations
    Frontend-->>User: Display Response with Glowing Citations Drawer
```

---

## 🤖 CrewAI Multi-Agent Sequential Workflow

```mermaid
graph LR
    subgraph Input_Sources ["Retrieved Context Passages & Visual Descriptions"]
        Passages["Text Document Chunks"]
        Visuals["Visual Image OCR Descriptions"]
    end

    subgraph CrewAI_Agents ["CrewAI Multi-Agent Team"]
        ResearchAgent["1. Research Agent<br/>(Extracts factual findings)"]
        VisionAgent["2. Vision Agent<br/>(Analyzes diagram data)"]
        SynthesisAgent["3. Synthesis Agent<br/>(Merges into Markdown Report)"]
    end

    Passages --> ResearchAgent
    Visuals --> VisionAgent
    ResearchAgent -->|Factual Points| SynthesisAgent
    VisionAgent -->|Visual Insights| SynthesisAgent
    SynthesisAgent -->|Output| FinalReport["Structured Research Report<br/>(Executive Summary + Findings)"]
```

---

## 🗄️ Relational Database Schema (PostgreSQL)

```mermaid
erDiagram
    users ||--o{ documents : owns
    users ||--o{ conversations : initiates
    users ||--o{ reports : generates
    users ||--o{ sessions : authenticates
    documents ||--o{ chunks : contains
    conversations ||--o{ messages : contains

    users {
        uuid id PK
        string email UK
        string password_hash
        timestamp created_at
    }

    documents {
        uuid id PK
        uuid user_id FK
        string filename
        string original_name
        string document_type
        string status
        int chunk_count
    }

    chunks {
        uuid id PK
        uuid document_id FK
        text content
        int chunk_index
        int token_count
    }

    reports {
        uuid id PK
        uuid user_id FK
        string title
        text content
        text summary
    }
```
