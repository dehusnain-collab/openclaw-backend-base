#!/bin/bash

# Script to create GitHub repository and push code

set -e

REPO_NAME="openclaw-backend-base"
DESCRIPTION="Production-grade FastAPI backend with Redis and Celery integration"

echo "🚀 Creating GitHub repository: $REPO_NAME"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install git first."
    exit 1
fi

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) is not installed. Please install it first."
    echo "📖 Installation guide: https://cli.github.com/"
    exit 1
fi

# Check if user is authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ Not authenticated with GitHub CLI."
    echo "🔐 Please run: gh auth login"
    exit 1
fi

# Initialize git repository if not already
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    git branch -M main
fi

# Create .gitignore if not exists
if [ ! -f ".gitignore" ]; then
    echo "📄 Creating .gitignore..."
    cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# Logs
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Runtime data
data/
*.pid
*.seed
*.pid.lock

# Docker
docker-data/

# OS
.DS_Store
Thumbs.db

# Test coverage
.coverage
htmlcov/
.pytest_cache/

# Celery
celerybeat-schedule
celerybeat.pid

# Redis
dump.rdb
EOF
fi

# Add all files
echo "📁 Adding files to git..."
git add .

# Commit initial code
echo "💾 Committing initial code..."
git commit -m "Initial commit: Production-grade FastAPI backend with Redis and Celery integration

Features:
- FastAPI with async/await support
- PostgreSQL with async SQLAlchemy
- Redis for caching and session management
- Celery for background tasks
- JWT-based authentication
- Clean architecture
- Docker Compose setup
- Comprehensive error handling
- Structured logging
- Rate limiting
- Health checks"

# Create GitHub repository
echo "🌐 Creating GitHub repository..."
gh repo create "$REPO_NAME" \
    --description "$DESCRIPTION" \
    --public \
    --source=. \
    --remote=origin \
    --push

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "🎉 Repository created successfully!"
    echo ""
    echo "🔗 Repository URL: https://github.com/$(gh api user | jq -r '.login')/$REPO_NAME"
    echo ""
    echo "Next steps:"
    echo "1. Set up GitHub Actions for CI/CD"
    echo "2. Configure secrets for deployment"
    echo "3. Add collaborators if needed"
    echo "4. Star the repository ⭐"
    echo "=========================================="
else
    echo "❌ Failed to create repository. Please check your GitHub CLI configuration."
    exit 1
fi