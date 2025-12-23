#!/usr/bin/env python3
"""
AllSensesAI Guardian - ERNIE Edition Demo Runner
Quick launcher for the ERNIE-powered demo
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run the AllSensesAI-ERNIE demo"""
    
    print("🤖 Starting AllSensesAI Guardian - ERNIE Edition Demo")
    print("=" * 55)
    
    # Navigate to ernie-allsenses directory
    ernie_dir = Path(__file__).parent / "ernie-allsenses"
    if not ernie_dir.exists():
        print("❌ ernie-allsenses directory not found")
        print("💡 Run setup.py first")
        sys.exit(1)
    
    # Check for .env file
    env_file = ernie_dir / ".env"
    if not env_file.exists():
        print("❌ .env file not found")
        print("💡 Run setup.py first to create .env template")
        sys.exit(1)
    
    # Check for AI_STUDIO_API_KEY
    with open(env_file) as f:
        env_content = f.read()
        if "your_baidu_ai_studio_token_here" in env_content:
            print("⚠️  Please edit .env and add your real AI_STUDIO_API_KEY")
            print("🔄 Demo will run in MOCK MODE without real ERNIE")
    
    # Change to ernie directory and run demo
    os.chdir(ernie_dir)
    demo_script = ernie_dir / "src" / "demo_app.py"
    
    if not demo_script.exists():
        print("❌ demo_app.py not found")
        sys.exit(1)
    
    print(f"📁 Working directory: {ernie_dir}")
    print("🚀 Launching ERNIE demo server...")
    print("🌐 Demo will be available at: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 55)
    
    try:
        # Run the demo app
        subprocess.run([sys.executable, "src/demo_app.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Demo server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Demo failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()