#!/usr/bin/env python3
"""
Recipe Archaeologist — Master Launcher
Starts both backend (FastAPI) and frontend (Vite) concurrently.
"""
import os
import sys
import subprocess
import threading
import signal
import time
from pathlib import Path

ROOT = Path(__file__).parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"

BACKEND_PORT = 8000
FRONTEND_PORT = 5173

# ANSI colors
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"
BOLD = "\033[1m"


def print_banner():
    print(f"\n{BOLD}{'='*55}")
    print(f"  ⟡  Recipe Archaeologist")
    print(f"  Ancient Cookbooks · Modern Kitchen · Multi-Agent AI")
    print(f"{'='*55}{RESET}\n")


def kill_port(port: int):
    """Kill any process on the given port (cross-platform)."""
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                f"netstat -ano | findstr :{port}",
                shell=True, capture_output=True, text=True
            )
            for line in result.stdout.splitlines():
                parts = line.strip().split()
                if parts:
                    pid = parts[-1]
                    subprocess.run(f"taskkill /PID {pid} /F", shell=True, capture_output=True)
        else:
            subprocess.run(
                f"lsof -ti tcp:{port} | xargs kill -9 2>/dev/null || true",
                shell=True, capture_output=True
            )
    except Exception:
        pass


def stream_output(proc, prefix: str, color: str):
    """Stream process output with colored prefix."""
    for line in iter(proc.stdout.readline, b""):
        print(f"{color}[{prefix}]{RESET} {line.decode('utf-8', errors='replace').rstrip()}")


def check_env():
    """Check system environment or .env file for a valid GEMINI_API_KEY."""
    
    # 1. First, check if it's already in the system environment variables (os)
    os_key = os.environ.get("GEMINI_API_KEY")
    if os_key and os_key != "your_key_here" and os_key.strip() != "":
        print(f"{GREEN}✓  GEMINI_API_KEY found in system environment variables{RESET}")
        return  # Key is valid, we can safely exit the check early!

    # 2. Fallback: If not in os, look for the .env file
    env_file = BACKEND_DIR / ".env"
    if not env_file.exists():
        print(f"{YELLOW}⚠  No .env file found at backend/.env and not found in system OS.{RESET}")
        print(f"   Creating template — please fill in your GEMINI_API_KEY:\n")
        env_file.write_text("GEMINI_API_KEY=your_key_here\n")
        print(f"   {BOLD}backend/.env created.{RESET}")
        print(f"   Edit it with your API key, or set it in your OS, then re-run.\n")
        sys.exit(1)

    # 3. If .env exists, check its content
    env_content = env_file.read_text()
    if "your_key_here" in env_content or "GEMINI_API_KEY=" not in env_content:
        print(f"{RED}✕  GEMINI_API_KEY is missing or invalid in both system OS and backend/.env{RESET}")
        print(f"   Get your key at: https://aistudio.google.com/app/apikey")
        sys.exit(1)

    print(f"{GREEN}✓  .env file found with GEMINI_API_KEY{RESET}")


def install_backend():
    """Install backend Python dependencies."""
    req = BACKEND_DIR / "requirements.txt"
    print(f"\n{BLUE}[Backend]{RESET} Installing dependencies...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(req), "-q"],
        cwd=str(BACKEND_DIR),
    )
    if result.returncode != 0:
        print(f"{RED}✕  Backend dependency install failed{RESET}")
        sys.exit(1)
    print(f"{GREEN}✓  Backend dependencies ready{RESET}")


def install_frontend():
    """Install frontend Node.js dependencies."""
    node_modules = FRONTEND_DIR / "node_modules"
    if not node_modules.exists():
        print(f"\n{GREEN}[Frontend]{RESET} Installing npm dependencies (first run)...")
        npm = "npm.cmd" if sys.platform == "win32" else "npm"
        result = subprocess.run(
            [npm, "install"],
            cwd=str(FRONTEND_DIR),
        )
        if result.returncode != 0:
            print(f"{RED}✕  Frontend dependency install failed{RESET}")
            sys.exit(1)
        print(f"{GREEN}✓  Frontend dependencies ready{RESET}")
    else:
        print(f"{GREEN}✓  Frontend dependencies found{RESET}")


def start_backend() -> subprocess.Popen:
    """Start uvicorn backend."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BACKEND_DIR)

    proc = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--reload",
            f"--port={BACKEND_PORT}",
            "--host=0.0.0.0",
        ],
        cwd=str(BACKEND_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=env,
    )
    print(f"{BLUE}[Backend]{RESET} Starting on http://localhost:{BACKEND_PORT}")
    return proc


def start_frontend() -> subprocess.Popen:
    """Start Vite dev server."""
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    proc = subprocess.Popen(
        [npm, "run", "dev", "--", f"--port={FRONTEND_PORT}"],
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(f"{GREEN}[Frontend]{RESET} Starting on http://localhost:{FRONTEND_PORT}")
    return proc


def main():
    print_banner()
    check_env()

    # Kill existing processes on ports
    print(f"\nCleaning up ports {BACKEND_PORT} and {FRONTEND_PORT}...")
    kill_port(BACKEND_PORT)
    kill_port(FRONTEND_PORT)
    time.sleep(0.5)

    install_backend()
    install_frontend()

    print(f"\n{BOLD}Starting servers...{RESET}\n")

    backend_proc = start_backend()
    time.sleep(1)
    frontend_proc = start_frontend()

    procs = [backend_proc, frontend_proc]

    # Stream output threads
    backend_thread = threading.Thread(
        target=stream_output, args=(backend_proc, "Backend", BLUE), daemon=True
    )
    frontend_thread = threading.Thread(
        target=stream_output, args=(frontend_proc, "Frontend", GREEN), daemon=True
    )
    backend_thread.start()
    frontend_thread.start()

    print(f"\n{BOLD}{GREEN}✓  Both servers running!{RESET}")
    print(f"   App:     {BOLD}http://localhost:{FRONTEND_PORT}{RESET}")
    print(f"   API:     http://localhost:{BACKEND_PORT}/api")
    print(f"   Docs:    http://localhost:{BACKEND_PORT}/docs")
    print(f"\n   {YELLOW}Ctrl+C to stop both servers{RESET}\n")

    def shutdown(signum, frame):
        print(f"\n\n{YELLOW}Shutting down...{RESET}")
        for p in procs:
            try:
                p.terminate()
                p.wait(timeout=5)
            except Exception:
                p.kill()
        print(f"{GREEN}✓  All servers stopped{RESET}")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    # Wait for either process to exit
    while True:
        for p in procs:
            if p.poll() is not None:
                print(f"{RED}A server process exited unexpectedly. Shutting down.{RESET}")
                shutdown(None, None)
        time.sleep(1)


if __name__ == "__main__":
    main()