#!/bin/bash

# 🚀 GitHub Push Script for Digital Proof of Integrity
# This script will help you push your project to GitHub

echo "🔐 Digital Proof of Integrity - GitHub Setup"
echo "============================================"
echo ""

# Check if we're in a git repository
if [ ! -d ".git" ]; then
    echo "❌ Error: Not in a git repository!"
    echo "Please run this script from your project directory."
    exit 1
fi

echo "✅ Git repository confirmed"
echo ""

# Check if origin remote exists
if git remote get-url origin >/dev/null 2>&1; then
    echo "📡 Remote 'origin' already configured:"
    git remote get-url origin
    echo ""
    echo "🚀 Pushing to GitHub..."
    git push -u origin main
else
    echo "❓ GitHub username required..."
    echo ""
    echo "Please provide your GitHub username:"
    read -p "GitHub username: " github_username
    
    if [ -z "$github_username" ]; then
        echo "❌ Username cannot be empty!"
        exit 1
    fi
    
    echo ""
    echo "🔗 Setting up remote repository..."
    git remote add origin "https://github.com/$github_username/digital-proof-of-integrity.git"
    
    echo "✅ Remote added: https://github.com/$github_username/digital-proof-of-integrity.git"
    echo ""
    echo "🚀 Pushing to GitHub..."
    echo "Note: You may need to authenticate with GitHub (token or credentials)"
    echo ""
    
    git push -u origin main
fi

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 SUCCESS! Your project is now on GitHub!"
    echo ""
    echo "📋 Repository Details:"
    echo "   📁 Name: digital-proof-of-integrity"
    echo "   🔗 URL: $(git remote get-url origin)"
    echo "   📊 Files: $(git ls-files | wc -l | xargs) files committed"
    echo "   📝 Commit: $(git log --oneline -1)"
    echo ""
    echo "✨ Next steps:"
    echo "1. Visit your GitHub repository to see your code"
    echo "2. Add repository topics for better discoverability"
    echo "3. Consider enabling GitHub Pages for documentation"
    echo "4. Share your repository URL to showcase your work!"
else
    echo ""
    echo "❌ Push failed. Common issues:"
    echo "1. Repository doesn't exist on GitHub (create it first)"
    echo "2. Authentication required (GitHub token/password)"
    echo "3. Network connection issues"
    echo ""
    echo "💡 Manual setup:"
    echo "1. Go to https://github.com/new"
    echo "2. Create repository: digital-proof-of-integrity"
    echo "3. Don't initialize with README (we have one)"
    echo "4. Run: git push -u origin main"
fi

echo ""
echo "🔧 For future updates, simply run: git add . && git commit -m 'Update message' && git push"
