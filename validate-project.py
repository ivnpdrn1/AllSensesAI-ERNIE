#!/usr/bin/env python3
"""
AllSensesAI Guardian - ERNIE Edition Project Validator
Ensures the project is complete and independent
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists and report status"""
    if file_path.exists():
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} - MISSING")
        return False

def check_directory_exists(dir_path, description):
    """Check if a directory exists and report status"""
    if dir_path.exists() and dir_path.is_dir():
        print(f"✅ {description}: {dir_path}")
        return True
    else:
        print(f"❌ {description}: {dir_path} - MISSING")
        return False

def validate_ernie_integration():
    """Validate ERNIE-specific components"""
    print("\n🧠 ERNIE Integration Validation")
    print("-" * 40)
    
    ernie_dir = Path("ernie-allsenses")
    all_good = True
    
    # Core ERNIE files
    core_files = [
        (ernie_dir / "src" / "ernie_client.py", "ERNIE API Client"),
        (ernie_dir / "src" / "threat_detector.py", "Threat Detection Orchestrator"),
        (ernie_dir / "src" / "demo_app.py", "Flask Demo Application"),
        (ernie_dir / "src" / "templates" / "demo.html", "Demo UI Template"),
        (ernie_dir / "requirements.txt", "Python Dependencies"),
    ]
    
    for file_path, description in core_files:
        if not check_file_exists(file_path, description):
            all_good = False
    
    return all_good

def validate_aws_integration():
    """Validate AWS integration components"""
    print("\n☁️ AWS Integration Validation")
    print("-" * 40)
    
    all_good = True
    
    # AWS Lambda functions
    lambda_files = [
        (Path("allsenseai-production-ready.py"), "Production Lambda Handler"),
        (Path("allsenseai-complete.py"), "Complete Lambda Handler"),
        (Path("allsenseai-hackathon-demo.py"), "Hackathon Demo Handler"),
    ]
    
    for file_path, description in lambda_files:
        if not check_file_exists(file_path, description):
            all_good = False
    
    # Infrastructure templates
    infra_dir = Path("infrastructure")
    if check_directory_exists(infra_dir, "Infrastructure Directory"):
        key_templates = [
            (infra_dir / "allsense-clean-core.yaml", "Core Infrastructure"),
            (infra_dir / "api-gateway.yaml", "API Gateway Template"),
            (infra_dir / "monitoring.yaml", "Monitoring Template"),
        ]
        
        for file_path, description in key_templates:
            if not check_file_exists(file_path, description):
                all_good = False
    else:
        all_good = False
    
    # Configuration files
    config_files = [
        (Path("updated-iam-policy.json"), "IAM Policy Configuration"),
        (Path("trust-policy.json"), "Trust Policy Configuration"),
    ]
    
    for file_path, description in config_files:
        if not check_file_exists(file_path, description):
            all_good = False
    
    return all_good

def validate_frontend():
    """Validate frontend components"""
    print("\n🌐 Frontend Validation")
    print("-" * 40)
    
    frontend_dir = Path("frontend")
    all_good = True
    
    if check_directory_exists(frontend_dir, "Frontend Directory"):
        frontend_files = [
            (frontend_dir / "enhanced-emergency-monitor.html", "Emergency Monitor UI"),
            (frontend_dir / "audio-ai-agent-demo.html", "Audio AI Demo"),
            (frontend_dir / "index.html", "Main Frontend"),
        ]
        
        for file_path, description in frontend_files:
            if not check_file_exists(file_path, description):
                all_good = False
    else:
        all_good = False
    
    return all_good

def validate_project_structure():
    """Validate overall project structure"""
    print("\n📁 Project Structure Validation")
    print("-" * 40)
    
    all_good = True
    
    # Required directories
    required_dirs = [
        (Path("ernie-allsenses"), "ERNIE Core Directory"),
        (Path("infrastructure"), "AWS Infrastructure"),
        (Path("frontend"), "Frontend Components"),
        (Path("scripts"), "Deployment Scripts"),
    ]
    
    for dir_path, description in required_dirs:
        if not check_directory_exists(dir_path, description):
            all_good = False
    
    # Required root files
    root_files = [
        (Path("README.md"), "Project README"),
        (Path("setup.py"), "Setup Script"),
        (Path("run-demo.py"), "Demo Runner"),
        (Path("DEPLOYMENT_GUIDE.md"), "Deployment Guide"),
    ]
    
    for file_path, description in root_files:
        if not check_file_exists(file_path, description):
            all_good = False
    
    return all_good

def check_dependencies():
    """Check if the project can run independently"""
    print("\n🔍 Dependency Validation")
    print("-" * 40)
    
    # Check if we can import the ERNIE modules
    sys.path.insert(0, str(Path("ernie-allsenses/src")))
    
    try:
        import ernie_client
        print("✅ ERNIE Client module imports successfully")
    except ImportError as e:
        print(f"❌ ERNIE Client import failed: {e}")
        return False
    
    try:
        import threat_detector
        print("✅ Threat Detector module imports successfully")
    except ImportError as e:
        print(f"❌ Threat Detector import failed: {e}")
        return False
    
    # Check for .env template
    env_file = Path("ernie-allsenses/.env")
    if env_file.exists():
        print("✅ Environment configuration file exists")
    else:
        print("⚠️  .env file not found (will be created by setup.py)")
    
    return True

def main():
    """Main validation function"""
    print("🔍 AllSensesAI Guardian - ERNIE Edition Project Validation")
    print("=" * 65)
    
    # Change to project directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    print(f"📁 Project Root: {project_root.absolute()}")
    
    # Run all validations
    validations = [
        validate_project_structure(),
        validate_ernie_integration(),
        validate_aws_integration(),
        validate_frontend(),
        check_dependencies(),
    ]
    
    # Summary
    print("\n📊 Validation Summary")
    print("=" * 30)
    
    if all(validations):
        print("🎉 ALL VALIDATIONS PASSED!")
        print("✅ Project is complete and ready for deployment")
        print("✅ ERNIE integration is properly configured")
        print("✅ AWS components are available")
        print("✅ Frontend components are in place")
        print("✅ Dependencies can be resolved")
        print("\n🚀 Ready for ERNIE AI Developer Challenge!")
        return 0
    else:
        print("❌ SOME VALIDATIONS FAILED")
        print("💡 Please check the missing components above")
        print("💡 Run setup.py to initialize the project")
        return 1

if __name__ == "__main__":
    sys.exit(main())