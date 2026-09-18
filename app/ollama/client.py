import asyncio
import httpx
import json
import time
import logging
from typing import List, Dict, Any, AsyncGenerator, Optional

logger = logging.getLogger(__name__)

class StreamingThinkFilter:
    """Filters out <think>...</think> reasoning blocks from text streams."""
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.inside_think = False
        self.buffer = ""

    def process(self, text: str) -> str:
        if not self.enabled or not text:
            return text
        
        self.buffer += text
        output = ""
        
        while self.buffer:
            if not self.inside_think:
                start_idx = self.buffer.find("<think>")
                if start_idx != -1:
                    output += self.buffer[:start_idx]
                    self.buffer = self.buffer[start_idx + len("<think>"):]
                    self.inside_think = True
                else:
                    prefix_match = False
                    for p_len in range(min(len(self.buffer), 6), 0, -1):
                        if "<think>"[:p_len] == self.buffer[-p_len:]:
                            output += self.buffer[:-p_len]
                            self.buffer = self.buffer[-p_len:]
                            prefix_match = True
                            break
                    if not prefix_match:
                        output += self.buffer
                        self.buffer = ""
                    else:
                        break
            else:
                end_idx = self.buffer.find("</think>")
                if end_idx != -1:
                    self.buffer = self.buffer[end_idx + len("</think>"):].lstrip("\r\n ")
                    self.inside_think = False
                else:
                    prefix_match = False
                    for p_len in range(min(len(self.buffer), 7), 0, -1):
                        if "</think>"[:p_len] == self.buffer[-p_len:]:
                            self.buffer = self.buffer[-p_len:]
                            prefix_match = True
                            break
                    if not prefix_match:
                        self.buffer = ""
                    break
        return output

    def flush(self) -> str:
        if not self.enabled or self.inside_think:
            return ""
        out = self.buffer
        self.buffer = ""
        return out


class OllamaClient:
    def __init__(
        self,
        base_url: str = "http://100.117.204.55:11435",
        timeout: float = 60.0,
        max_concurrency: int = 8,
        num_predict: int = 512,
        num_ctx: int = 4096
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_concurrency = max_concurrency
        self.num_predict = num_predict
        self.num_ctx = num_ctx
        self._limits = httpx.Limits(
            max_keepalive_connections=50,
            max_connections=200,
            keepalive_expiry=30.0
        )
        self._client: Optional[httpx.AsyncClient] = None
        self._semaphore = asyncio.Semaphore(max_concurrency)

    async def get_client(self) -> httpx.AsyncClient:
        """Returns or initializes the shared, connection-pooled AsyncClient."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                limits=self._limits,
                timeout=httpx.Timeout(connect=10.0, read=self.timeout, write=30.0, pool=10.0)
            )
        return self._client

    async def close(self):
        """Closes the pooled client on application shutdown."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    def update_base_url(self, new_url: str):
        self.base_url = new_url.rstrip("/")

    async def health_check(self) -> Dict[str, Any]:
        """Checks if the remote/local Ollama server is reachable using connection pool."""
        start_time = time.time()
        try:
            client = await self.get_client()
            resp = await client.get(f"{self.base_url}/api/version", timeout=5.0)
            latency_ms = round((time.time() - start_time) * 1000, 1)
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "status": "online",
                    "version": data.get("version", "unknown"),
                    "latency_ms": latency_ms,
                    "base_url": self.base_url
                }
            else:
                return {
                    "status": "warning",
                    "message": f"Server responded with HTTP {resp.status_code}",
                    "latency_ms": latency_ms,
                    "base_url": self.base_url
                }
        except httpx.ConnectError:
            return {
                "status": "offline",
                "message": f"Cannot connect to Ollama at {self.base_url}. Verify the host IP and ensure Ollama is running.",
                "base_url": self.base_url
            }
        except httpx.TimeoutException:
            return {
                "status": "timeout",
                "message": f"Connection to {self.base_url} timed out.",
                "base_url": self.base_url
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "base_url": self.base_url
            }

    async def list_models(self) -> List[Dict[str, Any]]:
        """Fetches list of available models from Ollama using pooled connection."""
        try:
            client = await self.get_client()
            resp = await client.get(f"{self.base_url}/api/tags", timeout=10.0)
            if resp.status_code == 200:
                data = resp.json()
                models = data.get("models", [])
                return [
                    {
                        "name": m.get("name"),
                        "size": m.get("size", 0),
                        "modified_at": m.get("modified_at", ""),
                        "details": m.get("details", {})
                    }
                    for m in models
                ]
            return []
        except Exception as e:
            logger.error(f"Failed to list Ollama models: {e}")
            return []

    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen3:8b",
        temperature: float = 0.2,
        think: bool = False
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Streams chat response chunks from Ollama /api/chat with thinking control and concurrency guard."""
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "think": think,
            "options": {
                "temperature": temperature,
                "num_predict": self.num_predict,
                "num_ctx": self.num_ctx,
                "top_k": 40,
                "top_p": 0.9
            }
        }
        
        think_filter = StreamingThinkFilter(enabled=(not think))
        
        # Concurrency control: limit simultaneous inference tasks to prevent remote GPU thrashing
        async with self._semaphore:
            try:
                client = await self.get_client()
                async with client.stream("POST", f"{self.base_url}/api/chat", json=payload, timeout=self.timeout) as response:
                    if response.status_code != 200:
                        err_body = await response.aread()
                        yield {
                            "type": "error",
                            "error": f"Ollama returned HTTP {response.status_code}: {err_body.decode(errors='ignore')}"
                        }
                        return

                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        try:
                            chunk_data = json.loads(line)
                            msg = chunk_data.get("message", {})
                            content = msg.get("content", "")
                            thinking = msg.get("thinking", "")
                            done = chunk_data.get("done", False)
                            
                            # Filter reasoning tags if thinking is disabled
                            filtered_content = think_filter.process(content) if content else ""

                            if filtered_content:
                                yield {
                                    "type": "chunk",
                                    "content": filtered_content,
                                    "done": done
                                }
                            elif thinking and think:
                                # Yield thinking only when explicitly enabled
                                yield {
                                    "type": "thinking",
                                    "content": thinking,
                                    "done": False
                                }
                            elif done:
                                remaining = think_filter.flush()
                                if remaining:
                                    yield {
                                        "type": "chunk",
                                        "content": remaining,
                                        "done": False
                                    }
                                yield {
                                    "type": "chunk",
                                    "content": "",
                                    "done": True
                                }
                                break
                        except json.JSONDecodeError:
                            continue
            except httpx.ConnectError:
                yield {
                    "type": "error",
                    "error": f"Failed to connect to Ollama at {self.base_url}. Please check that host 100.117.204.55 is online and Ollama is running."
                }
            except httpx.ReadTimeout:
                yield {
                    "type": "error",
                    "error": f"Ollama on {self.base_url} is busy processing or loading model layers. Please retry your question."
                }
            except Exception as e:
                yield {
                    "type": "error",
                    "error": f"Ollama streaming error: {str(e)}"
                }

    async def get_embeddings(self, texts: List[str], model: str = "nomic-embed-text") -> Optional[List[List[float]]]:
        """Fetches vector embeddings for texts using pooled Ollama connection."""
        try:
            client = await self.get_client()
            # Try new Ollama /api/embed batch endpoint first
            resp = await client.post(
                f"{self.base_url}/api/embed",
                json={"model": model, "input": texts},
                timeout=30.0
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("embeddings", [])
            
            # Fallback to single /api/embeddings endpoint
            embeddings = []
            for t in texts:
                r = await client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": model, "prompt": t},
                    timeout=15.0
                )
                if r.status_code == 200:
                    embeddings.append(r.json().get("embedding", []))
                else:
                    return None
            return embeddings
        except Exception as e:
            logger.error(f"Ollama embedding error: {e}")
            return None
