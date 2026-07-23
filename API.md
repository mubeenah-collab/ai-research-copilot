# 📡 REST API Documentation

The **AI Research Copilot** backend exposes a RESTful JSON API documented using the OpenAPI 3.0 specification.

- **Base URL:** `http://localhost:8000/api/v1`
- **Swagger Interactive UI:** `http://localhost:8000/docs`
- **ReDoc UI:** `http://localhost:8000/redoc`

---

## 🔑 Authentication Endpoints (`/auth`)

All requests except registration and login require a `Bearer <jwt_token>` header.

### 1. Register User
- **HTTP Method:** `POST /api/v1/auth/register`
- **Request Body:**
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response (201 Created):**
  ```json
  {
    "id": "ef7ddddf-f1a1-4b84-af59-cf8774e751bd",
    "email": "user@example.com",
    "created_at": "2026-07-23T17:23:00Z"
  }
  ```

### 2. Login User
- **HTTP Method:** `POST /api/v1/auth/login`
- **Request Body:**
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "refresh_token": "d98f7e6a5b...",
    "token_type": "bearer",
    "expires_in": 900
  }
  ```

### 3. Refresh Access Token
- **HTTP Method:** `POST /api/v1/auth/refresh`
- **Request Body:**
  ```json
  {
    "refresh_token": "d98f7e6a5b..."
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "refresh_token": "e01f2a3b...",
    "token_type": "bearer",
    "expires_in": 900
  }
  ```

---

## 📄 Document Management Endpoints (`/documents`)

### 1. Upload Document
- **HTTP Method:** `POST /api/v1/documents/upload`
- **Headers:** `Authorization: Bearer <access_token>`
- **Content Type:** `multipart/form-data`
- **Form Data:** `file` (File binary: `.pdf`, `.txt`, `.md`, `.docx`, `.png`, `.jpg`)
- **Response (202 Accepted):**
  ```json
  {
    "id": "2ee16ed9-c64a-44c3-a7bc-736cb59ad13d",
    "user_id": "6e2e4939-1521-4e97-9c38-b7821a9f9715",
    "original_name": "architecture_spec.txt",
    "document_type": "txt",
    "status": "pending",
    "size_bytes": 382,
    "chunk_count": 0,
    "created_at": "2026-07-23T17:31:00Z"
  }
  ```

### 2. List User Documents
- **HTTP Method:** `GET /api/v1/documents`
- **Headers:** `Authorization: Bearer <access_token>`
- **Response (200 OK):**
  ```json
  {
    "documents": [
      {
        "id": "2ee16ed9-c64a-44c3-a7bc-736cb59ad13d",
        "original_name": "architecture_spec.txt",
        "status": "completed",
        "chunk_count": 1
      }
    ],
    "total": 1
  }
  ```

---

## 💬 Multimodal Chat Endpoints (`/chat`)

### 1. Send Multimodal Chat Turn
- **HTTP Method:** `POST /api/v1/chat`
- **Headers:** `Authorization: Bearer <access_token>`
- **Request Body:**
  ```json
  {
    "question": "What is the database architecture of the copilot?",
    "conversation_id": null,
    "document_id": "2ee16ed9-c64a-44c3-a7bc-736cb59ad13d"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "conversation_id": "8f7e6d5c-4b3a-2109-8765-43210fedcba9",
    "assistant_message": {
      "id": "a1b2c3d4-e5f6-7890-1234-56789abcdef0",
      "role": "assistant",
      "content": "The system utilizes PostgreSQL 16 for relational metadata and ChromaDB 0.5.23 for vector embeddings.",
      "sources": [
        {
          "document_name": "architecture_spec.txt",
          "chunk_content": "Database Tier: PostgreSQL 16 and ChromaDB 0.5.23",
          "relevance_score": 0.94
        }
      ]
    }
  }
  ```

### 2. Stream Response Tokens (SSE)
- **HTTP Method:** `POST /api/v1/chat/stream`
- **Headers:** `Authorization: Bearer <access_token>`
- **Response Content Type:** `text/event-stream`
- **Event Data Stream:**
  ```text
  data: {"token": "The "}

  data: {"token": "system "}

  data: {"token": "utilizes "}

  data: [DONE]
  ```

---

## 🤖 Research Report Endpoints (`/reports`)

### 1. Synthesize Research Report via CrewAI
- **HTTP Method:** `POST /api/v1/reports/generate`
- **Headers:** `Authorization: Bearer <access_token>`
- **Request Body:**
  ```json
  {
    "title": "System Architecture Overview",
    "document_ids": ["2ee16ed9-c64a-44c3-a7bc-736cb59ad13d"]
  }
  ```
- **Response (201 Created):**
  ```json
  {
    "id": "99887766-5544-3322-1100-aabbccddeeff",
    "title": "System Architecture Overview",
    "content": "## Executive Summary\n\nThis research report synthesizes the system architecture...",
    "summary": "This research report synthesizes the system architecture...",
    "created_at": "2026-07-23T17:31:30Z"
  }
  ```
