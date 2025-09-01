#!/usr/bin/env python3
"""Run script for Multi-Agent Conversational Search."""

import argparse
import subprocess
import sys
import os
from pathlib import Path

project_root = Path(__file__).parent.parent

def run_development():
    """Run in development mode."""
    print("🚀 Starting Multi-Agent Conversational Search in development mode...")
    
    env = os.environ.copy()
    env['PYTHONPATH'] = str(project_root)
    
    cmd = [
        sys.executable, "-m", "uvicorn",
        "src.api.main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ]
    
    print("📡 Server will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    
    try:
        subprocess.run(cmd, cwd=project_root, env=env)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")

def run_tests():
    """Run the test suite."""
    print("🧪 Running tests...")
    cmd = [sys.executable, "-m", "pytest", "tests/", "-v"]
    subprocess.run(cmd, cwd=project_root)

def install_deps():
    """Install dependencies."""
    print("📦 Installing dependencies...")
    cmd = [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]
    subprocess.run(cmd, cwd=project_root)

def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Search Runner")
    parser.add_argument("command", choices=["dev", "test", "install"], 
                       help="Command to run")
    
    args = parser.parse_args()
    
    if args.command == "dev":
        run_development()
    elif args.command == "test":
        run_tests()
    elif args.command == "install":
        install_deps()

if __name__ == "__main__":
    main()
