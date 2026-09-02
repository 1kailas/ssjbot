import httpx
import json
import time
from typing import List, Dict, Any, AsyncGenerator, Optional

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def update_base_url(self, new_url: str):
        self.base_url = new_url.rstrip("/")

    async def health_check(self) -> Dict[str, Any]:
        """Checks if the remote/local Ollama server is reachable."""
        start_time = time.time()
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/version")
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
                "message": f"Cannot connect to Ollama at {self.base_url}. Verify the LAN IP and ensure Ollama is running with OLLAMA_HOST=0.0.0.0.",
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
        """Fetches list of available models from Ollama."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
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
            print(f"Failed to list Ollama models: {e}")
            return []

    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = "qwen3:8b",
        temperature: float = 0.2
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Streams chat response chunks from Ollama /api/chat."""
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": 512,
                "top_k": 40,
                "top_p": 0.9
            }
        }
        
        client_timeout = httpx.Timeout(connect=15.0, read=self.timeout, write=30.0, pool=self.timeout)
        async with httpx.AsyncClient(timeout=client_timeout) as client:
            try:
                async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as response:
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
                            
                            # If content is present, yield it as token chunk
                            if content:
                                yield {
                                    "type": "chunk",
                                    "content": content,
                                    "done": done
                                }
                            elif thinking:
                                # Keep connection alive while model reasons
                                yield {
                                    "type": "thinking",
                                    "content": thinking,
                                    "done": False
                                }
                            elif done:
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
                    "error": f"Failed to connect to Ollama at {self.base_url}. Please check that the remote PC is on, reachable in LAN, and Ollama is running."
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
        """Fetches vector embeddings for texts using Ollama."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Try new Ollama /api/embed batch endpoint first
                resp = await client.post(
                    f"{self.base_url}/api/embed",
                    json={"model": model, "input": texts}
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("embeddings", [])
                
                # Fallback to single /api/embeddings endpoint
                embeddings = []
                for t in texts:
                    r = await client.post(
                        f"{self.base_url}/api/embeddings",
                        json={"model": model, "prompt": t}
                    )
                    if r.status_code == 200:
                        embeddings.append(r.json().get("embedding", []))
                    else:
                        return None
                return embeddings
        except Exception as e:
            print(f"Ollama embedding error: {e}")
            return None
