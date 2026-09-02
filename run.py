#!/usr/bin/env python3
import os
import sys
import socket
import argparse
import uvicorn
from pathlib import Path
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

def get_local_ip():
    """Gets the local LAN IP address of this machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def print_banner(host: str, port: int, ollama_url: str, model: str):
    local_ip = get_local_ip()
    print("=" * 72)
    print("  🎓 COLLEGE JUBILEE RAG AI ASSISTANT & KNOWLEDGE ENGINE (SSJ-V3) 🎓")
    print("=" * 72)
    print(f"  • Local Web UI:      http://localhost:{port}")
    if host == "0.0.0.0":
        print(f"  • LAN Access URL:    http://{local_ip}:{port}")
    print(f"  • Remote Ollama Host: {ollama_url}")
    print(f"  • Active Model:       {model}")
    print(f"  • Obsidian Vault:    {Path(__file__).parent / 'obsidian_vault'}")
    print("=" * 72)
    print("  ⭐ Ready! Open the Web UI in your browser to start chatting.")
    print("=" * 72 + "\n")

def main():
    parser = argparse.ArgumentParser(description="College Jubilee RAG Chatbot Server")
    parser.add_argument("--host", type=str, default=os.getenv("HOST", "0.0.0.0"), help="Host IP to bind to")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", 8000)), help="Port to listen on")
    parser.add_argument("--ollama-url", type=str, default=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"), help="Remote Ollama LAN base URL")
    parser.add_argument("--model", type=str, default=os.getenv("OLLAMA_MODEL", "llama3.2"), help="Ollama model name")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload on code change")

    args = parser.parse_args()

    # Set environment variables for config module
    os.environ["HOST"] = args.host
    os.environ["PORT"] = str(args.port)
    os.environ["OLLAMA_BASE_URL"] = args.ollama_url
    os.environ["OLLAMA_MODEL"] = args.model

    print_banner(args.host, args.port, args.ollama_url, args.model)

    uvicorn.run(
        "app.server.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )

if __name__ == "__main__":
    main()
