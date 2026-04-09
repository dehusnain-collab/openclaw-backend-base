#!/usr/bin/env python3
"""
Test script to verify the project structure and basic functionality.
"""

import os
import sys
import importlib.util
from pathlib import Path


def check_file_exists(path: str, description: str) -> bool:
    """Check if a file exists and print status."""
    exists = os.path.exists(path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {path}")
    return exists


def check_directory_structure():
    """Verify the project directory structure."""
    print("🔍 Checking project structure...")
    
    required_files = [
        ("requirements.txt", "Dependencies file"),
        (".env.example", "Environment variables template"),
        ("docker-compose.yml", "Docker Compose configuration"),
        ("Dockerfile", "Docker build file"),
        ("README.md", "Documentation"),
        
        # Core files
        ("app/main.py", "FastAPI application entry point"),
        ("app/core/config.py", "Configuration module"),
        ("app/core/security.py", "Security utilities"),
        ("app/core/logging.py", "Logging configuration"),
        ("app/core/middleware.py", "Middleware setup"),
        ("app/core/celery_app.py", "Celery configuration"),
        
        # API routes
        ("app/api/v1/routes/auth_routes.py", "Authentication routes"),
        ("app/api/v1/routes/user_routes.py", "User routes"),
        ("app/api/v1/deps.py", "API dependencies"),
        
        # Models and schemas
        ("app/models/user_model.py", "User model"),
        ("app/schemas/user_schema.py", "User schemas"),
        ("app/schemas/auth_schema.py", "Authentication schemas"),
        
        # Services
        ("app/services/user_service.py", "User service"),
        ("app/services/auth_service.py", "Authentication service"),
        
        # Repository
        ("app/repository/user_repository.py", "User repository"),
        
        # Database
        ("app/db/base.py", "Database base model"),
        ("app/db/session.py", "Database session management"),
        
        # Tasks
        ("app/tasks/email_tasks.py", "Email tasks"),
        ("app/tasks/background_tasks.py", "Background tasks"),
        ("app/tasks/worker.py", "Celery worker"),
        
        # Utilities
        ("app/utils/redis_client.py", "Redis client"),
        ("app/utils/helpers.py", "Helper functions"),
        
        # Exceptions
        ("app/exceptions/custom_exceptions.py", "Custom exceptions"),
        ("app/exceptions/handlers.py", "Exception handlers"),
    ]
    
    all_exist = True
    for file_path, description in required_files:
        if not check_file_exists(file_path, description):
            all_exist = False
    
    return all_exist


def check_python_imports():
    """Check if Python modules can be imported."""
    print("\n🔍 Checking Python imports...")
    
    # Add app directory to Python path
    app_dir = Path(__file__).parent / "app"
    sys.path.insert(0, str(app_dir))
    
    modules_to_test = [
        ("core.config", "settings"),
        ("core.security", "pwd_context"),
        ("db.session", "db_manager"),
        ("utils.redis_client", "redis_client"),
    ]
    
    all_imported = True
    for module_name, attribute_name in modules_to_test:
        try:
            spec = importlib.util.find_spec(module_name)
            if spec is None:
                print(f"❌ Module not found: {module_name}")
                all_imported = False
                continue
            
            module = importlib.import_module(module_name)
            
            # Try to access the attribute
            if hasattr(module, attribute_name):
                print(f"✅ Imported {module_name}.{attribute_name}")
            else:
                print(f"⚠️  Module {module_name} loaded but missing {attribute_name}")
                
        except Exception as e:
            print(f"❌ Failed to import {module_name}: {e}")
            all_imported = False
    
    return all_imported


def check_docker_compose():
    """Check Docker Compose file structure."""
    print("\n🔍 Checking Docker Compose configuration...")
    
    try:
        import yaml
        
        with open("docker-compose.yml", "r") as f:
            compose_config = yaml.safe_load(f)
        
        services = compose_config.get("services", {})
        required_services = ["app", "postgres", "redis", "celery_worker", "celery_beat"]
        
        all_services_present = True
        for service in required_services:
            if service in services:
                print(f"✅ Service found: {service}")
            else:
                print(f"❌ Service missing: {service}")
                all_services_present = False
        
        return all_services_present
        
    except Exception as e:
        print(f"❌ Failed to parse docker-compose.yml: {e}")
        return False


def check_requirements():
    """Check requirements.txt file."""
    print("\n🔍 Checking requirements.txt...")
    
    try:
        with open("requirements.txt", "r") as f:
            requirements = f.read()
        
        required_packages = [
            "fastapi",
            "uvicorn",
            "sqlalchemy",
            "asyncpg",
            "pydantic",
            "redis",
            "celery",
            "python-jose",
            "passlib",
        ]
        
        all_packages_present = True
        for package in required_packages:
            if package in requirements:
                print(f"✅ Package found: {package}")
            else:
                print(f"❌ Package missing: {package}")
                all_packages_present = False
        
        return all_packages_present
        
    except Exception as e:
        print(f"❌ Failed to check requirements.txt: {e}")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("OpenClaw Backend Base - Structure Verification")
    print("=" * 60)
    
    checks = [
        ("Directory Structure", check_directory_structure),
        ("Python Imports", check_python_imports),
        ("Docker Compose", check_docker_compose),
        ("Requirements", check_requirements),
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}")
        print("-" * 40)
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ Check failed with error: {e}")
            results.append((check_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Verification Summary")
    print("=" * 60)
    
    all_passed = True
    for check_name, passed in results:
        status = "PASSED" if passed else "FAILED"
        icon = "✅" if passed else "❌"
        print(f"{icon} {check_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 All checks passed! The project structure is valid.")
        print("\nNext steps:")
        print("1. Copy .env.example to .env and configure your settings")
        print("2. Run: docker-compose up -d")
        print("3. Access the API at: http://localhost:8000")
        print("4. View docs at: http://localhost:8000/docs")
    else:
        print("⚠️  Some checks failed. Please review the errors above.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())