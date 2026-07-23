# 🤝 Contributing to AI Research Copilot

Thank you for your interest in contributing to **AI Research Copilot**! We welcome contributions from developers, researchers, and open-source enthusiasts.

---

## 📜 Code of Conduct

Please treat all contributors with respect and maintain a professional, collaborative environment.

---

## 🛠️ Development Setup

### 1. Fork & Clone
```bash
git clone https://github.com/YOUR-USERNAME/ai-research-copilot.git
cd ai-research-copilot
```

### 2. Backend Setup (Python 3.12)
```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
pytest
```

### 3. Frontend Setup (Node.js 20+)
```bash
cd frontend
npm install
npm run dev
```

---

## 📐 Architecture Guidelines

This project strictly adheres to **Domain-Driven Design (DDD)** and **Clean Architecture**:

- **Domain Layer (`backend/src/domain/`)**: Pure Python domain entities, value objects, domain errors, and repository interfaces. Must have **ZERO external framework dependencies** (no SQLAlchemy, no FastAPI, no Pydantic).
- **Application Layer (`backend/src/application/`)**: Use-cases and DTOs. Orchestrates domain entities to execute business logic.
- **Infrastructure Layer (`backend/src/infrastructure/`)**: Concrete implementations of repositories (SQLAlchemy, ChromaDB) and external services (Gemini AI, CrewAI).
- **Presentation Layer (`backend/src/presentation/`)**: FastAPI APIRouters, Pydantic v2 schemas, and dependency injection container.

---

## 🧪 Testing Requirements

- Every new feature or bug fix must include corresponding unit tests in `backend/tests/`.
- Ensure all tests pass prior to submitting a Pull Request:
  ```bash
  pytest -v
  ```

---

## 📝 Commit Conventions

We follow Conventional Commits format:

- `feat(scope): add new feature`
- `fix(scope): fix runtime issue`
- `docs(scope): update documentation`
- `refactor(scope): internal code refactoring`
- `test(scope): add or update unit tests`

---

## 🔀 Pull Request Process

1. Create a descriptive feature branch: `git checkout -b feature/my-new-feature`.
2. Commit changes using conventional commit messages.
3. Ensure `pytest` passes with 100% success.
4. Push your branch and open a Pull Request against `main`.
