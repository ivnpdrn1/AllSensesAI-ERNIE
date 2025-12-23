#!/usr/bin/env python3
"""
AllSensesAI Guardian - ERNIE Edition Setup Script
Automated setup for local development and demo execution
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Setup the AllSensesAI-ERNIE project for local development"""
    
    print("🤖 AllSensesAI Guardian - ERNIE Edition Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required. Current version:", sys.version)
        sys.exit(1)
    
    print("✅ Python version:", sys.version.split()[0])
    
    # Navigate to ernie-allsenses directory
    ernie_dir = Path(__file__).parent / "ernie-allsenses"
    if not ernie_dir.exists():
        print("❌ ernie-allsenses directory not found")
        sys.exit(1)
    
    os.chdir(ernie_dir)
    print("📁 Working directory:", ernie_dir)
    
    # Install dependencies
    print("\n📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print("❌ Failed to install dependencies:", e.stderr.decode())
        sys.exit(1)
    
    # Check for .env file
    env_file = ernie_dir / ".env"
    if not env_file.exists():
        print("\n🔑 Creating .env template...")
        with open(env_file, "w") as f:
            f.write("# ERNIE AI Studio Configuration\n")
            f.write("AI_STUDIO_API_KEY=your_baidu_ai_studio_token_here\n")
            f.write("\n# Optional Configuration\n")
            f.write("FLASK_DEBUG=False\n")
            f.write("PORT=5000\n")
        print("✅ Created .env template")
        print("⚠️  Please edit .env and add your AI_STUDIO_API_KEY")
    else:
        print("✅ .env file already exists")
    
    # Verify demo files
    demo_files = [
        "src/demo_app.py",
        "src/ernie_client.py", 
        "src/threat_detector.py",
        "src/templates/demo.html"
    ]
    
    print("\n🔍 Verifying demo files...")
    for file_path in demo_files:
        if (ernie_dir / file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
    
    print("\n🚀 Setup Complete!")
    print("\nNext steps:")
    print("1. Edit ernie-allsenses/.env and add your AI_STUDIO_API_KEY")
    print("2. Run: cd ernie-allsenses && python src/demo_app.py")
    print("3. Open: http://localhost:5000")
    print("\n🎯 Ready for ERNIE AI Developer Challenge demo!")

if __name__ == "__main__":
    main()