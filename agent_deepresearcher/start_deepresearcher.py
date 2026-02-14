#!/usr/bin/env python3
"""
DeepResearcher Quick Start Script
Starts both the FastAPI backend and Streamlit frontend
"""

import subprocess
import sys
import os
import time
from pathlib import Path
import platform

# Detect OS
IS_WINDOWS = platform.system() == "Windows"

def check_dependencies():
    """Check if required packages are installed."""
    try:
        import streamlit
        import fastapi
        print("✅ All dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nRun: pip install -r requirements.txt")
        return False

def start_backend():
    """Start FastAPI backend."""
    print("\n🚀 Starting FastAPI Backend...")
    print("   → Running on http://localhost:8000")
    print("   → Press Ctrl+C to stop\n")
    
    if IS_WINDOWS:
        cmd = ["python", "-m", "uvicorn", "api.main:app", "--reload", "--port", "8000"]
    else:
        cmd = ["python3", "-m", "uvicorn", "api.main:app", "--reload", "--port", "8000"]
    
    return subprocess.Popen(cmd)

def start_frontend():
    """Start Streamlit frontend."""
    print("\n🎨 Starting Streamlit Frontend...")
    print("   → Running on http://localhost:8501")
    print("   → Press Ctrl+C to stop\n")
    
    # Wait for backend to start
    time.sleep(2)
    
    if IS_WINDOWS:
        cmd = ["streamlit", "run", "ui_streamlit.py", "--logger.level=info"]
    else:
        cmd = ["streamlit", "run", "ui_streamlit.py", "--logger.level=info"]
    
    return subprocess.Popen(cmd)

def main():
    """Main entry point."""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                   🔬 DeepResearcher v1.0                    ║
    ║                    Multi-Source Research AI                 ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Verify we're in the right directory
    if not Path("api").exists() or not Path("ui_streamlit.py").exists():
        print("\n❌ Error: Please run this script from the project root directory")
        print("   Should contain: api/, ui_streamlit.py, requirements.txt")
        sys.exit(1)
    
    print("\n📋 Starting DeepResearcher...")
    print("   • Backend: http://localhost:8000")
    print("   • Frontend: http://localhost:8501")
    print("   • Admin API: http://localhost:8000/docs")
    print("\n⏳ Initializing...\n")
    
    # Start backend
    backend_process = start_backend()
    
    # Start frontend
    frontend_process = start_frontend()
    
    # Wait for both
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    ✅ READY TO USE                          ║
    ║                                                              ║
    ║  🌐 Open your browser and go to:                           ║
    ║     → http://localhost:8501                               ║
    ║                                                              ║
    ║  📚 API Documentation:                                      ║
    ║     → http://localhost:8000/docs                          ║
    ║                                                              ║
    ║  🛑 To stop both servers:                                   ║
    ║     → Press Ctrl+C in this terminal                       ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Keep processes running
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopping services...")
        backend_process.terminate()
        frontend_process.terminate()
        
        try:
            backend_process.wait(timeout=3)
            frontend_process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            backend_process.kill()
            frontend_process.kill()
        
        print("✅ Services stopped")

if __name__ == "__main__":
    main()
