#!/usr/bin/env python3

import subprocess
import sys
import os

def install_fastapi_deps():
    """Install FastAPI dependencies if needed"""
    try:
        import fastapi
        import uvicorn
        import pydantic
        print("✅ FastAPI dependencies found")
        return True
    except ImportError:
        print("📦 Installing FastAPI dependencies...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "fastapi>=0.104.0", "uvicorn[standard]>=0.24.0", "pydantic>=2.5.0"
            ])
            print("✅ FastAPI dependencies installed")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install FastAPI dependencies")
            return False

def main():
    """Start the FastAPI server"""
    print("🚀 Amazon Retail AI Agent - FastAPI Server")
    print("=" * 50)
    
    # Check and install dependencies
    if not install_fastapi_deps():
        sys.exit(1)
    
    # Start FastAPI server
    try:
        print("🔧 Starting FastAPI server...")
        subprocess.run([
            sys.executable, "fastapi_server.py"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == "__main__":
    main()