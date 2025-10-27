#!/bin/bash

# LegalMind GitHub Deployment Script
# This script initializes git and pushes to GitHub using GitHub CLI

set -e

echo "🚀 Deploying LegalMind to GitHub..."
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) is not installed"
    echo "Install it from: https://cli.github.com/"
    exit 1
fi

# Check if gh is authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ GitHub CLI is not authenticated"
    echo "Run: gh auth login"
    exit 1
fi

echo "✅ GitHub CLI is ready"
echo ""

# Initialize git if not already initialized
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    echo "✅ Git initialized"
else
    echo "✅ Git already initialized"
fi

# Add all files
echo "📝 Adding files to git..."
git add .

# Create initial commit
echo "💾 Creating initial commit..."
git commit -m "Initial commit: LegalMind AI-Powered Courtroom Simulator

- Multi-agent AI courtroom simulation
- Gemini 2.5 Flash for intelligent debates
- Veo 3 for cinematic video generation
- Real-time WebSocket streaming
- Comprehensive PDF reports
- Scalable microservices architecture on GCP

Features:
- Document processing and entity extraction
- Dynamic role assignment
- Live courtroom debates
- Video and PDF generation
- Legal database integration (IPC + US Law)
"

echo "✅ Initial commit created"
echo ""

# Ask user for repository details
echo "📋 Repository Configuration"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
read -p "Enter repository name (default: legalmind): " REPO_NAME
REPO_NAME=${REPO_NAME:-legalmind}

read -p "Enter repository description (press Enter for default): " REPO_DESC
REPO_DESC=${REPO_DESC:-"⚖️ LegalMind: AI-Powered Courtroom Simulator using Gemini 2.5, Veo 3, and Google Cloud"}

read -p "Make repository public? (y/n, default: y): " IS_PUBLIC
IS_PUBLIC=${IS_PUBLIC:-y}

if [[ $IS_PUBLIC == "y" || $IS_PUBLIC == "Y" ]]; then
    VISIBILITY="--public"
else
    VISIBILITY="--private"
fi

echo ""
echo "📊 Configuration Summary:"
echo "  Repository: $REPO_NAME"
echo "  Description: $REPO_DESC"
echo "  Visibility: $([ "$VISIBILITY" == "--public" ] && echo "Public" || echo "Private")"
echo ""
read -p "Proceed with deployment? (y/n): " CONFIRM

if [[ $CONFIRM != "y" && $CONFIRM != "Y" ]]; then
    echo "❌ Deployment cancelled"
    exit 0
fi

echo ""
echo "🚀 Creating GitHub repository..."

# Create repository using gh CLI
gh repo create "$REPO_NAME" \
    $VISIBILITY \
    --description "$REPO_DESC" \
    --source=. \
    --remote=origin \
    --push

echo ""
echo "✅ Repository created and code pushed!"
echo ""
echo "🎉 Success! Your repository is now live at:"
gh repo view --web

echo ""
echo "📝 Next steps:"
echo "  1. Add topics/tags to your repository"
echo "  2. Enable GitHub Actions (if needed)"
echo "  3. Configure branch protection rules"
echo "  4. Add collaborators"
echo "  5. Star your own repository! ⭐"
echo ""
echo "🔗 Quick links:"
echo "  Repository: https://github.com/$(gh api user -q .login)/$REPO_NAME"
echo "  Settings: https://github.com/$(gh api user -q .login)/$REPO_NAME/settings"
echo "  Issues: https://github.com/$(gh api user -q .login)/$REPO_NAME/issues"
echo ""
echo "✨ Happy coding!"
