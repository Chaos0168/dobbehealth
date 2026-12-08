"""
main.py — FastAPI application entry point
This is where the app boots up, middleware is configured, and routes are registered
"""
import asyncio
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from routes import auth, chat, doctor
from config import settings


# ── Lifespan: runs on startup and shutdown ─────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: anything you want to initialize (DB pool warms up automatically)
    print("✅ DOBBE AI Backend started")
    yield
    # Shutdown
    print("🛑 DOBBE AI Backend shutting down")


# ── Create the app ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="DOBBE AI — Doctor Appointment Assistant",
    description="Agentic AI with MCP for doctor appointment scheduling and reporting",
    version="1.0.0",
    lifespan=lifespan,
)


# ── CORS — allows the React frontend (localhost:3000) to talk to this backend ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.frontend_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Register Routes ────────────────────────────────────────────────────────────
app.include_router(auth.router,   prefix="/api/auth",   tags=["Authentication"])
app.include_router(chat.router,   prefix="/api/chat",   tags=["Patient Chat"])
app.include_router(doctor.router, prefix="/api/doctor", tags=["Doctor Dashboard"])


# ── Health check ──────────────────────────────────────────────────────────────
# Pinged by Render's health check and the uptime bot. HEAD is allowed because
# many uptime monitors use it. Returns 503 if the MCP server isn't reachable,
# since chat and reports can't work without it.
@app.api_route("/health", methods=["GET", "HEAD"])
async def health():
    host = urlparse(settings.mcp_server_url)
    try:
        _, writer = await asyncio.wait_for(
            asyncio.open_connection(host.hostname, host.port or 80), timeout=2
        )
        writer.close()
        await writer.wait_closed()
    except (OSError, asyncio.TimeoutError):
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "service": "DOBBE AI Backend", "mcp": "down"},
        )
    return {"status": "ok", "service": "DOBBE AI Backend", "mcp": "up"}
