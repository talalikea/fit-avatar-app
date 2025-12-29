# Loomsy Unified Backend

This folder contains a Node.js Express backend that consolidates simple image compositing endpoints originally implemented in Python FastAPI.

Quick start

```bash
cd loomsy-ai-backend
npm install
npm run dev
```

Environment

- `PORT` (default 8000)
- `PYTHON_ENGINE_URL` — if you want Node to proxy requests to an existing Python engine (default http://localhost:8000)

Endpoints

- `GET /ping` — health check
- `POST /try-on` — multipart form upload fields `person` and `cloth`, returns PNG
- `POST /try-on/preset` — JSON body `{ avatarFile, pantsFile }`, returns PNG using images in `storage/tryon/avatar` and `storage/tryon/pants`
- `/* /python-proxy/*` — forwarded to `PYTHON_ENGINE_URL`

Notes

- ML-heavy logic from `loomsy-ai-engine` is not ported; use `PYTHON_ENGINE_URL` and the proxy or implement child-process wrappers as next step.
