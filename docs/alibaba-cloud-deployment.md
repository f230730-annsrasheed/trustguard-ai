# Alibaba Cloud deployment readiness

The verified local ports are frontend `5173` and backend `8001`. Do not use port 8000 for this project.

## Recommended shape

Deploy the Vite production build to a static HTTPS host. Set `VITE_API_URL` at build time to the public HTTPS API origin. Run the FastAPI container on Function Compute, ECS, or another managed container service behind API Gateway. Use Alibaba Cloud Model Studio for the configured Qwen text and vision models.

## Backend production command

```powershell
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir ".\backend" --host 0.0.0.0 --port 8001
```

The Dockerfile exposes 8001 and runs the same application without reload. Configure `/health` as the readiness probe.

## Secrets and configuration

Store `QWEN_API_KEY` only in a server-side secret manager or protected runtime environment. Configure `QWEN_BASE_URL`, `QWEN_TEXT_MODEL`, and `QWEN_VISION_MODEL` for the same Alibaba region/account. Set `CORS_ORIGINS` to the exact production frontend origin, `MODEL_TIMEOUT_SECONDS`, upload limits, and `FEEDBACK_DATABASE_PATH`. Never place model credentials in `VITE_*`, static bundles, images, reports, or logs.

Operational logs contain route, status, latency, model name, attempt, and error type only. They must not include messages or image bytes. Use HTTPS, API Gateway quotas/WAF as appropriate, and private short-lived storage only if process-local screenshot handling is not possible.

No resources are created by this repository. Deployment is complete only after the public frontend, API health endpoint, text flow, and—if advertised—real vision flow are verified.
