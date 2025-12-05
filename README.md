# AI Help Desk (Hackathon ITFEST)

End-to-end AI-powered help desk that auto-classifies, routes, and resolves ~50% of incoming tickets with multilingual support (Kazakh + Russian). Backend is FastAPI + SQLModel + RQ + FAISS; frontend is React + TypeScript + Vite + Tailwind.

## Architecture
- FastAPI backend (`src/app`) with JWT auth, ticket workflows, AI endpoints, and monitoring.
- PostgreSQL for ticket/user persistence.
- Redis + RQ for background ticket processing and FAISS index building.
- FAISS CPU index built from markdown KB files (`docs/kb`).
- Local-friendly models: Qwen2.5-1.5B / Llama 3B quant for classify/generation, BGE-small embeddings.
- React admin dashboard (metrics, tickets, AI assistant).
- See diagram: `docs/architecture.svg`.

## Quickstart (CPU, local)
```bash
python -m venv .venv && .\.venv\Scripts\activate  # Windows
pip install -r requirements.txt
set DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/aihelpdesk
set REDIS_URL=redis://localhost:6379/0
uvicorn app.main:app --reload --app-dir src
```
Run Redis + Postgres locally (e.g., via Docker) and ensure `.env` (see `env.example`) is set.

## Docker Compose
```bash
docker-compose up --build
```
Services: postgres (5432), redis (6379), backend (8000), worker, frontend (5173).

## Models (lightweight, CPU-friendly)
- Classifier: Qwen2.5-1.5B instruct quant (`q4_0` gguf) or Llama 3B quant.
- Generator/Summarizer: Llama 3.1 3B instruct `q4_0`.
- Embeddings: `BAAI/bge-small-en-v1.5`.

Download examples (place under `models/`):
```bash
mkdir -p models
# Embeddings
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-en-v1.5')"
# GGUF via huggingface-cli (example; adjust model ids/filenames)
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct-GGUF qwen2.5-1.5b-instruct-q4_0.gguf --local-dir models
huggingface-cli download meta-llama/Llama-3.1-3B-Instruct-GGUF llama-3.1-3b-instruct-q4_0.gguf --local-dir models
```
Optional: use `llama_cpp_python` for gguf:
```bash
pip install llama-cpp-python
set MODEL_GENERATOR_PATH=models/llama-3.1-3b-instruct-q4_0.gguf
```
GPU (if available): ensure CUDA torch + set `device_map="auto"` in `config.py` paths.

## Build FAISS index
```bash
set KB_PATH=docs/kb
set FAISS_INDEX_PATH=data/faiss/index.faiss
python -m scripts.build_faiss_index
```
Outputs index + `.docs` file under `data/faiss/`.

## Database setup
- Dev: SQLModel `create_all` runs on startup.
- For prod, add Alembic migrations if needed.

## Running backend + worker
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir src
python -m app.workers.rq_worker --app-dir src  # in another shell
```

## Frontend
```bash
cd frontend
npm install
npm run dev -- --host --port 5173
```
Set `VITE_BACKEND_URL=http://localhost:8000`.

## Key Endpoints (examples)
```bash
curl -X POST http://localhost:8000/tickets -H "Content-Type: application/json" \
  -d '{"title":"VPN issue","description":"Cannot connect to VPN"}'
curl -X POST http://localhost:8000/ai/classify -H "Content-Type: application/json" \
  -d '{"text":"Password reset needed"}'
curl http://localhost:8000/monitor/stats
```

## Operator tools
- Summary: `/ai/summary`
- Draft/resolve via RAG: `/ai/resolve`
- Translation can be implemented via generator prompt; placeholder in UI.

## CI
GitHub Actions workflow `.github/workflows/ci.yml` runs pytest against services.

## Notes
- Multilingual via `langdetect`; KB includes kk/ru content.
- Threshold for auto-resolve set in `services/auto_resolver.py`.
- Replace model paths in `env.example` for your system.

## Repo layout
- `src/app` FastAPI app (routers, services, ai, workers, utils, tests)
- `frontend` React Vite app
- `docs` KB samples, architecture, API spec
- `scripts/build_faiss_index.py` index builder
- `docker-compose.yml` full stack

Happy hacking!




