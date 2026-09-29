import json
import asyncio
import time
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field

from ..config import settings
from ..rag.hybrid_retriever import HybridRetrieverEngine
from ..rag.response_cache import ResponseCache
from ..rag.autocomplete import DynamicAutocompleteEngine
from ..ollama.client import OllamaClient
from .rate_limiter import rate_limiter, check_rate_limit
from .inference_queue import inference_queue, QueueFullException, QueueTimeoutException

router = APIRouter()

# Global engine, client, response cache, and dynamic autocomplete instances
retriever_engine = HybridRetrieverEngine(settings.VAULT_PATH, settings.CACHE_PATH)
ollama_client = OllamaClient(
    base_url=settings.OLLAMA_BASE_URL,
    timeout=settings.OLLAMA_TIMEOUT,
    max_concurrency=settings.OLLAMA_MAX_CONCURRENCY,
    num_predict=settings.OLLAMA_NUM_PREDICT,
    num_ctx=settings.OLLAMA_NUM_CTX
)
response_cache = ResponseCache(max_size=500, ttl_seconds=settings.CACHE_TTL_SECONDS)
autocomplete_engine = DynamicAutocompleteEngine()

def _reindex_and_clear_cache():
    stats = retriever_engine.reindex()
    autocomplete_engine.sync_from_vault(retriever_engine.all_notes)
    response_cache.clear()
    return stats

# Initial indexing & autocomplete sync
retriever_engine.reindex()
autocomplete_engine.sync_from_vault(retriever_engine.all_notes)

class ChatRequest(BaseModel):
    message: str = Field(..., max_length=2000)
    history: List[Dict[str, str]] = []
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0, le=1.0)
    strict_mode: Optional[bool] = None
    think: Optional[bool] = None

class ConfigUpdateRequest(BaseModel):
    ollama_base_url: Optional[str] = None
    ollama_model: Optional[str] = None
    ollama_thinking: Optional[bool] = None
    temperature: Optional[float] = Field(None, ge=0, le=1.0)
    strict_college_guardrail: Optional[bool] = None
    hybrid_alpha: Optional[float] = Field(None, ge=0, le=1.0)
    top_k_chunks: Optional[int] = Field(None, ge=1, le=20)
    report_email: Optional[str] = None
    enable_home_button: Optional[bool] = None
    enable_sidebar_home: Optional[bool] = None
    enable_autocomplete: Optional[bool] = None
    home_url: Optional[str] = None

class NoteSaveRequest(BaseModel):
    rel_path: str
    content: str

@router.get("/status")
async def get_status():
    """Returns system status, Ollama connectivity, knowledge base stats, and settings visibility."""
    if hasattr(settings, "reload_from_env"):
        settings.reload_from_env()
    ollama_status = await ollama_client.health_check()
    vault_stats = retriever_engine.get_stats()
    cache_stats = response_cache.get_stats()
    
    return {
        "app_version": settings.APP_VERSION,
        "app_title": settings.APP_TITLE,
        "app_subtitle": settings.APP_SUBTITLE,
        "college_name": settings.COLLEGE_NAME,
        "college_address": "Sahrdaya College of Engineering & Technology (Main Block), PB No. 12, Kodakara, Thrissur, Kerala — 680684",
        "college_maps_url": "https://www.google.com/maps/search/?api=1&query=10.359508,76.286030",
        "college_directions_url": "https://www.google.com/maps/dir/?api=1&destination=10.359508,76.286030",
        "report_email": settings.REPORT_EMAIL,
        "report_email_subject": settings.REPORT_EMAIL_SUBJECT,
        "mailto_url": settings.mailto_url,
        "enable_settings": settings.ENABLE_SETTINGS,
        "enable_home_button": settings.ENABLE_HOME_BUTTON,
        "enable_sidebar_home": settings.ENABLE_SIDEBAR_HOME,
        "enable_autocomplete": settings.ENABLE_AUTOCOMPLETE,
        "home_url": settings.HOME_URL,
        "ollama": {
            "base_url": ollama_client.base_url,
            "active_model": settings.OLLAMA_MODEL,
            "thinking": settings.OLLAMA_THINKING,
            "health": ollama_status
        },
        "vault": vault_stats,
        "cache": cache_stats,
        "rate_limiting": {
            "enabled": settings.RATE_LIMIT_ENABLED,
            "chat_limit_per_min": settings.RATE_LIMIT_CHAT_PER_MINUTE,
            "autocomplete_limit_per_min": settings.RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE
        },
        "queue": inference_queue.get_stats(),
        "config": {
            "temperature": settings.TEMPERATURE,
            "strict_mode": settings.STRICT_COLLEGE_GUARDRAIL,
            "hybrid_alpha": settings.HYBRID_ALPHA,
            "top_k": settings.TOP_K_CHUNKS,
            "thinking": settings.OLLAMA_THINKING,
            "model": settings.OLLAMA_MODEL,
            "report_email": settings.REPORT_EMAIL,
            "mailto_url": settings.mailto_url,
            "enable_settings": settings.ENABLE_SETTINGS,
            "enable_home_button": settings.ENABLE_HOME_BUTTON,
            "enable_sidebar_home": settings.ENABLE_SIDEBAR_HOME,
            "enable_autocomplete": settings.ENABLE_AUTOCOMPLETE,
            "home_url": settings.HOME_URL
        }
    }

@router.post("/config")
async def update_config(req: ConfigUpdateRequest):
    """Updates runtime configuration settings (only allowed if ENABLE_SETTINGS is True)."""
    if not settings.ENABLE_SETTINGS:
        raise HTTPException(
            status_code=403,
            detail="Settings modification is disabled. Set ENABLE_SETTINGS=true in .env to enable."
        )

    if req.ollama_base_url is not None:
        settings.OLLAMA_BASE_URL = req.ollama_base_url
        ollama_client.update_base_url(req.ollama_base_url)
    if req.ollama_model is not None:
        settings.OLLAMA_MODEL = req.ollama_model
    if req.ollama_thinking is not None:
        settings.OLLAMA_THINKING = req.ollama_thinking
    if req.temperature is not None:
        settings.TEMPERATURE = req.temperature
    if req.strict_college_guardrail is not None:
        settings.STRICT_COLLEGE_GUARDRAIL = req.strict_college_guardrail
        retriever_engine.guardrails.strict_mode = req.strict_college_guardrail
    if req.hybrid_alpha is not None:
        settings.HYBRID_ALPHA = req.hybrid_alpha
    if req.top_k_chunks is not None:
        settings.TOP_K_CHUNKS = req.top_k_chunks
    if req.report_email is not None:
        settings.REPORT_EMAIL = req.report_email.strip()
    if req.enable_home_button is not None:
        settings.ENABLE_HOME_BUTTON = req.enable_home_button
    if req.enable_sidebar_home is not None:
        settings.ENABLE_SIDEBAR_HOME = req.enable_sidebar_home
    if req.enable_autocomplete is not None:
        settings.ENABLE_AUTOCOMPLETE = req.enable_autocomplete
    if req.home_url is not None:
        settings.HOME_URL = req.home_url.strip()

    return await get_status()

@router.get("/models")
async def get_models():
    """Fetches available models from the Ollama host."""
    models = await ollama_client.list_models()
    return {"models": models, "active": settings.OLLAMA_MODEL}

@router.get("/autocomplete")
async def get_autocomplete(request: Request, q: str = ""):
    """Dynamically predicts next words / inline sentence completion for chat textbox."""
    if not settings.ENABLE_AUTOCOMPLETE:
        return {"query": q, "continuation": "", "full_text": q, "enabled": False}

    if settings.RATE_LIMIT_ENABLED:
        client_ip = rate_limiter.get_client_ip(request)
        allowed, _, _, _ = rate_limiter.is_allowed(
            client_ip=client_ip,
            bucket="autocomplete",
            limit=settings.RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE,
            window_seconds=60.0
        )
        if not allowed:
            # Silent fallback to protect UI experience during ultra-rapid typing
            return {"query": q, "continuation": "", "full_text": q, "enabled": True, "rate_limited": True}

    return await autocomplete_engine.complete(user_text=q, ollama_client=ollama_client)

@router.post("/reindex")
async def reindex_vault():
    """Reindexes the Obsidian vault files and rebuilds the knowledge graph."""
    stats = _reindex_and_clear_cache()
    return {"message": "Vault successfully re-indexed!", "stats": stats}

@router.get("/graph")
async def get_graph():
    """Returns node-link graph data for D3 force-directed visualization."""
    if not retriever_engine.is_indexed:
        retriever_engine.reindex()
    return retriever_engine.graph_builder.export_d3_graph()

@router.get("/notes")
async def list_notes():
    """Lists all notes in the Obsidian vault with their category and titles."""
    if not retriever_engine.is_indexed:
        retriever_engine.reindex()

    notes_summary = []
    for rel_path, note in retriever_engine.all_notes.items():
        notes_summary.append({
            "rel_path": rel_path,
            "title": note.title,
            "category": Path(rel_path).parent.as_posix(),
            "tags": note.tags,
            "links_count": len(note.outgoing_links),
            "backlinks_count": len(note.backlinks)
        })

    notes_summary.sort(key=lambda x: (x["category"], x["title"]))
    return {"notes": notes_summary}

@router.get("/notes/{rel_path:path}")
async def get_note_content(rel_path: str):
    """Retrieves the raw content, frontmatter, and connections of an Obsidian note."""
    if not retriever_engine.is_indexed:
        retriever_engine.reindex()

    if rel_path not in retriever_engine.all_notes:
        # Try finding by filename
        norm = rel_path.lower()
        if norm in retriever_engine.loader.name_to_relpath:
            rel_path = retriever_engine.loader.name_to_relpath[norm]
        else:
            raise HTTPException(status_code=404, detail="Note not found in vault")

    note = retriever_engine.all_notes[rel_path]
    return {
        "rel_path": note.rel_path,
        "title": note.title,
        "content": note.content,
        "raw_content": note.raw_content,
        "frontmatter": note.frontmatter,
        "outgoing_links": note.outgoing_links,
        "backlinks": note.backlinks,
        "tags": note.tags
    }

@router.post("/notes")
async def save_note(req: NoteSaveRequest):
    """Creates or edits an Obsidian markdown note and triggers reindexing."""
    if ".." in req.rel_path:
        raise HTTPException(status_code=400, detail="Path traversal not allowed")
    
    clean_path = req.rel_path.strip().lstrip("/")
    if not clean_path.endswith(".md"):
        clean_path += ".md"

    file_path = settings.VAULT_PATH / clean_path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(req.content, encoding="utf-8")

    # Fast reindex & clear cache
    stats = _reindex_and_clear_cache()
    return {"message": f"Note '{clean_path}' saved successfully!", "stats": stats}

@router.delete("/notes/{rel_path:path}")
async def delete_note(rel_path: str):
    """Deletes an Obsidian note file and triggers reindexing."""
    if ".." in rel_path:
        raise HTTPException(status_code=400, detail="Path traversal not allowed")

    clean_path = rel_path.strip().lstrip("/")
    file_path = settings.VAULT_PATH / clean_path

    if file_path.exists() and file_path.is_file():
        file_path.unlink()
        stats = _reindex_and_clear_cache()
        return {"message": f"Note '{clean_path}' deleted.", "stats": stats}
    raise HTTPException(status_code=404, detail="Note not found")

@router.post("/chat")
async def chat_endpoint(req: ChatRequest, request: Request):
    """
    Main SSE streaming chat endpoint with Rate Limiting, Inference Queuing, Guardrails, RAG, and Ollama integration.
    """
    # 1. Enforce Per-IP Rate Limiting (HTTP 429 if exceeded)
    check_rate_limit(request, bucket="chat")

    query = req.message.strip()
    if settings.ENABLE_SETTINGS:
        model = req.model or settings.OLLAMA_MODEL
        temp = req.temperature if req.temperature is not None else settings.TEMPERATURE
        think = req.think if req.think is not None else settings.OLLAMA_THINKING
    else:
        model = settings.OLLAMA_MODEL
        temp = settings.TEMPERATURE
        think = settings.OLLAMA_THINKING
    
    # 2. Guardrail Check (instant, zero GPU resource usage)
    is_allowed, predefined_resp = retriever_engine.guardrails.check_query_scope(query)
    
    async def event_generator():
        start_time = time.time()
        
        # If guardrail caught a greeting or off-topic query, stream canned response without entering queue
        if not is_allowed and predefined_resp:
            yield f"data: {json.dumps({'type': 'start', 'status': 'guardrail_triggered'}, ensure_ascii=False)}\n\n"
            words = predefined_resp.split(" ")
            for i in range(0, len(words), 3):
                if await request.is_disconnected():
                    return
                chunk_txt = " ".join(words[i:i+3]) + (" " if i+3 < len(words) else "")
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk_txt}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.02)
            
            elapsed = round(time.time() - start_time, 2)
            yield f"data: {json.dumps({'type': 'end', 'citations': [], 'graph_notes': [], 'elapsed_s': elapsed}, ensure_ascii=False)}\n\n"
            return

        # 3. Response Cache Check (instant <5ms, zero GPU resource usage)
        cached = response_cache.get(query, req.history)
        if cached:
            yield f"data: {json.dumps({'type': 'start', 'citations': cached.citations, 'graph_notes': cached.graph_notes, 'cached': True}, ensure_ascii=False)}\n\n"
            words = cached.response_text.split(" ")
            for i in range(0, len(words), 8):
                if await request.is_disconnected():
                    return
                chunk_txt = " ".join(words[i:i+8]) + (" " if i+8 < len(words) else "")
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk_txt}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.005)

            elapsed = round(time.time() - start_time, 2)
            yield f"data: {json.dumps({'type': 'end', 'citations': cached.citations, 'graph_notes': cached.graph_notes, 'elapsed_s': elapsed, 'cached': True}, ensure_ascii=False)}\n\n"
            return

        # 4. Enter Inference Queue for GPU LLM Generation
        req_id = str(uuid.uuid4())
        try:
            async with inference_queue.acquire_slot(req_id) as slot:
                if slot.queued:
                    # Notify client that request is in queue with position and estimate
                    yield f"data: {json.dumps({'type': 'queue_status', 'position': slot.position, 'estimated_wait_s': slot.estimated_wait_s}, ensure_ascii=False)}\n\n"
                    await slot.wait_for_turn()

                if await request.is_disconnected():
                    return

                # 5. RAG Hybrid Retrieval + Graph Link Expansion
                retrieval_res = await retriever_engine.retrieve_context(
                    query=query,
                    top_k=settings.TOP_K_CHUNKS,
                    alpha=settings.HYBRID_ALPHA,
                    graph_depth=settings.GRAPH_EXPANSION_DEPTH,
                    ollama_client=ollama_client,
                    embed_model=settings.OLLAMA_EMBED_MODEL
                )

                # Notify frontend retrieval is complete & stream citation metadata
                yield f"data: {json.dumps({'type': 'start', 'citations': retrieval_res.citations, 'graph_notes': retrieval_res.connected_notes}, ensure_ascii=False)}\n\n"

                # 6. Construct System Prompt with Context
                system_instruction = retriever_engine.guardrails.build_system_prompt_with_context(
                    system_prompt=settings.SYSTEM_PROMPT,
                    context_str=retrieval_res.context_str,
                    graph_notes_str=retrieval_res.graph_context_str
                )

                messages = [{"role": "system", "content": system_instruction}]
                
                # Add conversation history
                for msg in req.history[-6:]:
                    if msg.get("role") in ("user", "assistant") and msg.get("content"):
                        messages.append({"role": msg["role"], "content": msg["content"]})
                
                messages.append({"role": "user", "content": query})

                # 7. Stream response from Ollama
                full_response = ""
                stream_error = None

                try:
                    async for chunk_info in ollama_client.chat_stream(messages=messages, model=model, temperature=temp, think=think):
                        if await request.is_disconnected():
                            return
                        if chunk_info.get("type") == "chunk":
                            token = chunk_info.get("content", "")
                            full_response += token
                            yield f"data: {json.dumps({'type': 'chunk', 'content': token}, ensure_ascii=False)}\n\n"
                        elif chunk_info.get("type") == "error":
                            stream_error = chunk_info.get("error")
                            yield f"data: {json.dumps({'type': 'error', 'error': stream_error}, ensure_ascii=False)}\n\n"
                            break
                except Exception as e:
                    stream_error = str(e)
                    yield f"data: {json.dumps({'type': 'error', 'error': f'Generation error: {stream_error}'}, ensure_ascii=False)}\n\n"

                # If LLM service is temporarily offline, provide clean institutional guidance
                if stream_error and not full_response:
                    fallback_text = (
                        "I am currently experiencing a brief delay connecting to the AI inference service. "
                        "Please try asking your question again in a moment.\n\n"
                        "For official information, you may also consult our portals:\n"
                        "- 📅 **Sahrdaya Silver Jubilee (26 Sept 2026)**: [sahrdaya.ac.in](https://sahrdaya.ac.in)\n"
                        "- 🚀 **IEDC Summit 2026 (28 Sept 2026)**: [iedcsummit.in](https://iedcsummit.in)"
                    )
                    yield f"data: {json.dumps({'type': 'chunk', 'content': fallback_text}, ensure_ascii=False)}\n\n"
                    full_response = fallback_text

                # Cache response for subsequent crowd queries (only cache successful responses, never errors)
                if full_response and not stream_error:
                    response_cache.set(
                        query=query,
                        response_text=full_response,
                        citations=retrieval_res.citations,
                        graph_notes=retrieval_res.connected_notes,
                        history=req.history
                    )

                elapsed = round(time.time() - start_time, 2)
                yield f"data: {json.dumps({'type': 'end', 'citations': retrieval_res.citations, 'graph_notes': retrieval_res.connected_notes, 'elapsed_s': elapsed}, ensure_ascii=False)}\n\n"

        except QueueFullException:
            yield f"data: {json.dumps({'type': 'error', 'error': 'Server Peak Traffic: The request processing queue is at maximum capacity. Please wait a few moments and try again.'}, ensure_ascii=False)}\n\n"
        except QueueTimeoutException:
            yield f"data: {json.dumps({'type': 'error', 'error': 'Queue Timeout: Your request waited too long in queue due to heavy traffic. Please ask your question again.'}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
