# 🚀 Production Deployment Guide — Vercel & Render Architecture

This guide provides end-to-end instructions for deploying **AI Research Copilot** using the target production architecture:

- **Frontend:** Vercel (React 19 + Vite SPA)
- **Backend:** Render Web Service (FastAPI 0.115+ / Python 3.12)
- **Database:** Render PostgreSQL Managed Database
- **Vector Storage:** ChromaDB `PersistentClient` mounted on Render Persistent Storage Disk (`/var/data/chroma`)
- **AI Engine:** Google Gemini API (`gemini-2.5-pro`, `models/text-embedding-004`)

---

## 🏗️ Architecture Blueprint

```text
                     ┌────────────────────────┐
                     │     Vercel Frontend    │
                     │ (React 19 / Vite SPA)  │
                     └───────────┬────────────┘
                                 │ HTTPS / REST (JWT Auth)
                                 ▼
                     ┌────────────────────────┐
                     │   Render Web Service   │
                     │   (FastAPI Backend)    │
                     └────┬──────────────┬────┘
                          │              │
       ┌──────────────────┴─┐          ┌─┴──────────────────┐
       │ Render PostgreSQL  │          │ Render Disk Storage│
       │ (Users, Docs, Msg) │          │ (/var/data/chroma) │
       └────────────────────┘          └────────────────────┘
                                         │
                                         ▼
                               ┌───────────────────┐
                               │ Google Gemini API │
                               │ (gemini-2.5-pro)  │
                               └───────────────────┘
```

---

## 🛠️ Step 1 — Deploy PostgreSQL on Render

1. Log into your [Render Dashboard](https://dashboard.render.com/).
2. Click **New +** → **PostgreSQL**.
3. Configure the database parameters:
   - **Name:** `ai-copilot-db`
   - **Database Name:** `ai_copilot`
   - **User:** `ai_copilot_user`
   - **Region:** Oregon (or your preferred region)
   - **Plan:** Free (or Starter)
4. Click **Create Database**.
5. Once created, copy the **Internal Database URL** (e.g. `postgres://ai_copilot_user:PASSWORD@dpg-...-a/ai_copilot`).

---

## ⚙️ Step 2 — Deploy Backend Web Service on Render

### Option A: Automated Infrastructure Blueprint (`render.yaml`)

1. In Render Dashboard, click **New +** → **Blueprint**.
2. Select your connected GitHub repository `ai-research-copilot`.
3. Render automatically parses `render.yaml` and provisions:
   - Web Service `ai-copilot-backend`
   - Managed Database `ai-copilot-db`
   - Persistent Storage Disk `ai-copilot-storage` (1 GB mounted at `/var/data`)
4. Click **Apply**.

---

### Option B: Manual Web Service Creation

1. In Render Dashboard, click **New +** → **Web Service**.
2. Select your GitHub repository.
3. Configure settings:
   - **Name:** `ai-copilot-backend`
   - **Runtime:** `Python`
   - **Root Directory:** `backend`
   - **Build Command:** `pip install --upgrade pip && pip install -r requirements.txt`
   - **Start Command:** `python -m alembic upgrade head && uvicorn src.app:create_app --factory --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
4. Attach a **Persistent Disk**:
   - **Name:** `ai-copilot-storage`
   - **Mount Path:** `/var/data`
   - **Size:** 1 GB

---

## 🔑 Step 3 — Configure Backend Environment Variables

In Render Web Service → **Environment**, configure:

| Environment Variable | Production Value | Description |
|:---|:---|:---|
| `APP_ENV` | `production` | Enables production security mode & disables Swagger UI |
| `DEBUG` | `false` | Disables debug mode |
| `PORT` | `10000` | Server listening port |
| `DATABASE_URL` | *Paste Render PostgreSQL Connection String* | Auto-sanitized to `postgresql+asyncpg://` |
| `SECRET_KEY` | *Generated 64-char random hex key* | Generate: `python -c "import secrets; print(secrets.token_hex(32))"` |
| `GOOGLE_API_KEY` | *Your Gemini API Key* | Obtained from [Google AI Studio](https://aistudio.google.com/app/apikey) |
| `GEMINI_LLM_MODEL` | `gemini-2.5-pro` | LLM model for text synthesis & CrewAI agents |
| `GEMINI_VISION_MODEL` | `gemini-2.5-pro` | Vision model for visual chart/diagram analysis |
| `GEMINI_EMBEDDING_MODEL` | `models/text-embedding-004` | 3072-dimensional vector embedding model |
| `CHROMA_USE_HTTP_CLIENT` | `false` | Enables embedded `PersistentClient` on disk |
| `CHROMA_PERSIST_DIRECTORY` | `/var/data/chroma` | Persistent disk vector storage path |
| `UPLOAD_BASE_DIR` | `/var/data/uploads` | Document upload storage directory |
| `ALLOWED_ORIGINS` | `https://<your-vercel-domain>.vercel.app` | Allowed CORS origins |
| `LOG_LEVEL` | `INFO` | Logging level |

---

## 🎨 Step 4 — Deploy Frontend on Vercel

1. Log into your [Vercel Dashboard](https://vercel.com/new).
2. Click **Import Project** and select your GitHub repository.
3. Configure Vercel deployment:
   - **Framework Preset:** Vite
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
4. Add Environment Variable:

| Environment Variable | Value | Description |
|:---|:---|:---|
| `VITE_API_URL` | `https://ai-copilot-backend.onrender.com/api/v1` | Your live Render backend URL |

5. Click **Deploy**. Vercel will compile the React 19 application and issue a production HTTPS URL.

---

## 🔍 Step 5 — Verify Production Deployment

1. **Verify Backend Health**:
   - Access `https://ai-copilot-backend.onrender.com/health`
   - Expected JSON response:
     ```json
     {
       "status": "healthy",
       "app": "AI Copilot",
       "version": "1.0.0",
       "environment": "production"
     }
     ```

2. **Verify End-to-End Workflow**:
   - Navigate to your Vercel URL (`https://<your-vercel-domain>.vercel.app`).
   - **Register & Login:** Create a new account, obtain JWT tokens.
   - **Document Upload:** Upload a PDF document in Document Vault. Verify progress transitions `Pending` → `Processing` → `Completed`.
   - **ChromaDB Persistence:** Verify vectors are stored under `/var/data/chroma`.
   - **RAG Chat:** Ask a question in Copilot Chat. Verify grounded Gemini answers with interactive `↗ 1` citation badges.
   - **Report Generation:** Open Report Studio, generate a research summary report, export to PDF.
