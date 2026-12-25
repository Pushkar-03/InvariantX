# InvariantX v1.0 — Development Guide

## 1. Prerequisites

- **Python**: 3.11 or 3.12
- **Node.js**: 18+ (20/22 recommended)
- **Ollama** (optional for AST-only mode, required for AI agent analysis):
  - Install from https://ollama.com
  - Pull the default model:
    ```bash
    ollama pull qwen2.5-coder:7b
    ```

## 2. Backend Setup

### Linux / macOS
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Windows (PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

FastAPI OpenAPI documentation is available at `http://localhost:8000/docs`.

## 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs on `http://localhost:5173` and proxies `/api` requests to `http://127.0.0.1:8000`.

## 4. Running Automated Tests

### Unit & API Tests (no Ollama required)
```bash
cd backend
.venv/bin/pytest -m "not integration" -v
```

On Windows PowerShell:
```powershell
cd backend
.\.venv\Scripts\pytest -m "not integration" -v
```

### Demonstration Example Tests
```bash
cd backend
.venv/bin/pytest ../examples/test_examples.py -v
```

### Optional Live Ollama Integration Test
```bash
cd backend
.venv/bin/pytest -m integration -v
```

## 5. Production Frontend Build

```bash
cd frontend
npm run build
```

## 6. Troubleshooting

- **Ollama shows as Unavailable**: Ensure `ollama serve` is running on `http://localhost:11434` and `ollama pull qwen2.5-coder:7b` has been executed. The app remains functional in AST-only partial mode.
- **SQLite locked or schema mismatch**: Delete `backend/invariantx.db` in development and restart Uvicorn to recreate tables cleanly.
- **CORS errors**: Verify `CORS_ORIGINS` in `backend/.env` includes `http://localhost:5173`.
