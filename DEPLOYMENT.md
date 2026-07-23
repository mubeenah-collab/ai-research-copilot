# 🚀 Production Deployment Guide

This guide provides instructions for deploying **AI Research Copilot** in production environments using **Docker Compose** or Kubernetes.

---

## 📋 Infrastructure Requirements

| Component | Minimum Specification | Recommended Specification |
|:---|:---|:---|
| **CPU** | 2 Cores | 4+ Cores |
| **RAM** | 4 GB | 8+ GB |
| **Disk Space** | 20 GB SSD | 50+ GB NVMe |
| **OS** | Ubuntu 22.04 LTS / Debian 12 | Ubuntu 22.04 LTS |
| **Docker** | Docker Engine 24.0+ | Docker Engine 26.0+ |

---

## 🐳 Production Deployment with Docker Compose

### 1. Environment Setup
Create a production `.env` file on your server:

```bash
cp .env.example .env.production
```

Configure key production variables in `.env.production`:

```env
# Environment
ENV=production
DEBUG=false
LOG_LEVEL=INFO

# Security (Generate strong random secrets)
SECRET_KEY=use-a-strong-64-character-random-hex-string-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Databases
POSTGRES_USER=copilot_admin
POSTGRES_PASSWORD=strong_postgres_password_here
POSTGRES_DB=ai_copilot_prod
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

CHROMA_HOST=chromadb
CHROMA_PORT=8000

# Google Gemini API
GOOGLE_API_KEY=your-actual-production-google-gemini-api-key
```

### 2. Launch Container Stack
Run Docker Compose in detached mode:

```bash
docker compose --env-file .env.production up -d --build
```

### 3. Verify Health & Running Containers
```bash
docker compose ps
docker logs -f ai_copilot_backend
```

Ensure all 4 containers report healthy:
- `ai_copilot_postgres`: Healthy
- `ai_copilot_chroma`: Healthy
- `ai_copilot_backend`: Healthy
- `ai_copilot_frontend`: Running

---

## 🔒 Reverse Proxy & SSL Configuration (Nginx)

For HTTPS deployment, set up an Nginx reverse proxy with Certbot SSL:

```nginx
server {
    listen 80;
    server_name copilot.yourdomain.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name copilot.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/copilot.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/copilot.yourdomain.com/privkey.pem;

    # Frontend SPA
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Backend REST API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # SSE Streaming Headers
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 86400s;
    }
}
```

---

## 💾 Database Backups & Persistence

### PostgreSQL Backup
```bash
docker exec -t ai_copilot_postgres pg_dump -U copilot_admin ai_copilot_prod > backup_$(date +%F).sql
```

### ChromaDB Vector Backup
Volume `chroma_data` stores vector collections at `/chroma/chroma` inside the container. Backup the persistent Docker volume using:
```bash
docker run --rm -v ai-research-copilot_chroma_data:/volume -v $(pwd):/backup ubuntu tar cvf /backup/chroma_backup_$(date +%F).tar /volume
```
