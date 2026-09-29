import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

import asyncio
import logging
from ..config import settings
from .api import router as api_router, ollama_client, retriever_engine

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize shared pooled client and trigger background dense embedding precomputation
    try:
        await ollama_client.get_client()
        asyncio.create_task(retriever_engine.ensure_dense_embeddings(ollama_client, settings.OLLAMA_EMBED_MODEL))
    except Exception as e:
        logger.warning(f"Startup init: {e}")
    yield
    # Cleanly close pooled connections on shutdown
    await ollama_client.close()

app = FastAPI(
    title=settings.APP_TITLE,
    description="College Jubilee RAG Knowledge Engine and AI Assistant",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Enable GZip Compression for all responses > 1KB (saves 70-80% bandwidth for crowds)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Enable CORS for LAN access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router, prefix="/api")

# Static files directory
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

# Add optimized Cache-Control headers for static assets
@app.middleware("http")
async def add_cache_headers_for_static(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path.startswith("/static/"):
        # Versioned CSS & JS assets (e.g. style.css?v=2.2.0, app.js?v=2.2.0)
        if request.url.query and "v=" in request.url.query:
            response.headers["Cache-Control"] = "public, max-age=86400, stale-while-revalidate=3600"
        # Static media (images, webp, png, jpeg, icons) - cache long-term
        elif path.startswith("/static/images/") or path.endswith((".png", ".webp", ".jpg", ".jpeg", ".ico", ".svg")):
            response.headers["Cache-Control"] = "public, max-age=604800, immutable"
        else:
            response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return response

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
async def serve_spa():
    """Serves the single page application with configured mailto email and home button settings."""
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        content = index_file.read_text(encoding="utf-8")
        if settings.mailto_url:
            content = content.replace(
                "mailto:coderclub@sahdaya.ac.in?subject=Jubilee%20AI%20Assistant%20-%20Issue%20Report",
                settings.mailto_url
            ).replace(
                "mailto:coderclub@sahrdaya.ac.in?subject=Jubilee%20AI%20Assistant%20-%20Issue%20Report",
                settings.mailto_url
            )
        # Server-render home buttons visibility based on ENABLE_HOME_BUTTON
        if not settings.ENABLE_HOME_BUTTON:
            content = content.replace('<body>', '<body class="home-disabled">')
        return HTMLResponse(content=content, media_type="text/html")
    return {"message": f"Welcome to {settings.APP_TITLE}. Static frontend not yet compiled."}

