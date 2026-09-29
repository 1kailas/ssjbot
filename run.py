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

def print_banner(host: str, port: int, ollama_url: str, model: str, thinking: bool, enable_settings: bool, enable_home_button: bool = True, enable_sidebar_home: bool = False, enable_autocomplete: bool = True, report_email: str = ""):
    local_ip = get_local_ip()
    print("=" * 72)
    print("  🎓 COLLEGE JUBILEE RAG AI ASSISTANT & KNOWLEDGE ENGINE (SSJ-V3) 🎓")
    print("=" * 72)
    print(f"  • Local Web UI:       http://localhost:{port}")
    if host == "0.0.0.0":
        print(f"  • LAN Access URL:     http://{local_ip}:{port}")
    print(f"  • Remote Ollama Host: {ollama_url}")
    print(f"  • Active Model:       {model}")
    print(f"  • Thinking/Reasoning: {'Enabled' if thinking else 'Disabled (Direct Fast Response)'}")
    print(f"  • Header Home Button: {'Enabled' if enable_home_button else 'Disabled'}")
    print(f"  • Sidebar Home:       {'Enabled' if enable_sidebar_home else 'Disabled'}")
    print(f"  • Dev Settings UI:    {'Enabled (Debug/Dev Mode)' if enable_settings else 'Disabled (Production Mode)'}")
    print(f"  • Ghost Autocomplete: {'Enabled (Smart Compose)' if enable_autocomplete else 'Disabled'}")
    if report_email:
        print(f"  • Report Issue Email: {report_email}")
    print(f"  • Obsidian Vault:     {Path(__file__).parent / 'obsidian_vault'}")
    print("=" * 72)
    print("  ⭐ Ready! Open the Web UI in your browser to start chatting.")
    print("=" * 72 + "\n")

def main():
    default_thinking = os.getenv("OLLAMA_THINKING", "false").lower() in ("true", "1", "yes")
    default_settings = os.getenv("ENABLE_SETTINGS", os.getenv("ENABLE_DEV_SETTINGS", "false")).lower() in ("true", "1", "yes")
    default_home_button = os.getenv("ENABLE_HOME_BUTTON", "true").lower() in ("true", "1", "yes")
    default_sidebar_home = os.getenv("ENABLE_SIDEBAR_HOME", os.getenv("ENABLE_SIDEBAR_HOME_BUTTON", "true")).lower() in ("true", "1", "yes")
    default_autocomplete = os.getenv("ENABLE_AUTOCOMPLETE", os.getenv("AUTOCOMPLETE_ENABLED", "true")).lower() in ("true", "1", "yes")
    parser = argparse.ArgumentParser(description="College Jubilee RAG Chatbot Server")
    parser.add_argument("--host", type=str, default=os.getenv("HOST", os.getenv("APP_HOST", "0.0.0.0")), help="Host IP to bind to")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", os.getenv("APP_PORT", 8000))), help="Port to listen on")
    parser.add_argument("--ollama-url", type=str, default=os.getenv("OLLAMA_BASE_URL", "http://100.117.204.55:11435"), help="Remote Ollama LAN base URL")
    parser.add_argument("--model", type=str, default=os.getenv("OLLAMA_MODEL", "qwen3:8b"), help="Ollama model name")
    parser.add_argument("--thinking", dest="thinking", action="store_true", help="Enable model thinking mode")
    parser.add_argument("--no-thinking", dest="thinking", action="store_false", help="Disable model thinking mode")
    parser.set_defaults(thinking=default_thinking)
    parser.add_argument("--enable-settings", dest="enable_settings", action="store_true", help="Enable debug/dev settings modal in Web UI")
    parser.add_argument("--disable-settings", dest="enable_settings", action="store_false", help="Disable debug/dev settings modal in Web UI")
    parser.set_defaults(enable_settings=default_settings)
    parser.add_argument("--enable-home-button", dest="enable_home_button", action="store_true", help="Enable Home button in Web UI header")
    parser.add_argument("--disable-home-button", dest="enable_home_button", action="store_false", help="Disable Home button in Web UI header")
    parser.set_defaults(enable_home_button=default_home_button)
    parser.add_argument("--enable-sidebar-home", dest="enable_sidebar_home", action="store_true", help="Enable Home button in left sidebar above New Chat")
    parser.add_argument("--disable-sidebar-home", dest="enable_sidebar_home", action="store_false", help="Disable Home button in left sidebar above New Chat")
    parser.set_defaults(enable_sidebar_home=default_sidebar_home)
    parser.add_argument("--enable-autocomplete", dest="enable_autocomplete", action="store_true", help="Enable inline predictive autocomplete in Web UI")
    parser.add_argument("--disable-autocomplete", dest="enable_autocomplete", action="store_false", help="Disable inline predictive autocomplete in Web UI")
    parser.set_defaults(enable_autocomplete=default_autocomplete)
    parser.add_argument("--home-url", type=str, default=os.getenv("HOME_URL", ""), help="Target URL for Home button (optional)")
    parser.add_argument("--report-email", type=str, default=os.getenv("REPORT_EMAIL", os.getenv("REPORT_ISSUE_EMAIL", "coderclub@sahrdaya.ac.in")), help="Report issue contact email")
    parser.add_argument("--workers", type=int, default=int(os.getenv("WORKERS", 1)), help="Number of worker processes for crowd concurrency")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload on code change")

    args = parser.parse_args()

    # Sanitize Ollama URL if invalid bind address or outdated port was passed from environment
    ollama_url = args.ollama_url.strip()
    if "0.0.0.0" in ollama_url:
        print(f"\n⚠️ WARNING: OLLAMA_BASE_URL ('{ollama_url}') uses '0.0.0.0'.")
        print("  0.0.0.0 is a server bind address, not a valid target host for an HTTP client.")
        print("  Auto-falling back to remote Ollama host: http://100.117.204.55:11435\n")
        ollama_url = "http://100.117.204.55:11435"
        args.ollama_url = ollama_url
    elif "100.117.204.55" in ollama_url and ":11434" in ollama_url:
        print(f"\n⚠️ NOTICE: Correcting port for 100.117.204.55 from 11434 to 11435.\n")
        ollama_url = ollama_url.replace(":11434", ":11435")
        args.ollama_url = ollama_url

    # Set environment variables for config module
    os.environ["HOST"] = args.host
    os.environ["PORT"] = str(args.port)
    os.environ["OLLAMA_BASE_URL"] = args.ollama_url
    os.environ["OLLAMA_MODEL"] = args.model
    os.environ["OLLAMA_THINKING"] = "true" if args.thinking else "false"
    os.environ["ENABLE_SETTINGS"] = "true" if args.enable_settings else "false"
    os.environ["ENABLE_HOME_BUTTON"] = "true" if args.enable_home_button else "false"
    os.environ["ENABLE_SIDEBAR_HOME"] = "true" if args.enable_sidebar_home else "false"
    os.environ["ENABLE_AUTOCOMPLETE"] = "true" if args.enable_autocomplete else "false"
    os.environ["HOME_URL"] = args.home_url or ""
    os.environ["REPORT_EMAIL"] = args.report_email

    print_banner(args.host, args.port, args.ollama_url, args.model, args.thinking, args.enable_settings, args.enable_home_button, args.enable_sidebar_home, args.enable_autocomplete, args.report_email)

    uv_kwargs = {
        "app": "app.server.main:app",
        "host": args.host,
        "port": args.port,
        "reload": args.reload,
        "log_level": "info",
        "limit_concurrency": 500,
        "backlog": 2048,
        "timeout_keep_alive": 30,
    }
    if not args.reload and args.workers > 1:
        uv_kwargs["workers"] = args.workers

    uvicorn.run(**uv_kwargs)

if __name__ == "__main__":
    main()
