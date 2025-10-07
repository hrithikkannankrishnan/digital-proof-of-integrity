#!/bin/bash

# 🚀 Digital Proof of Integrity - Quick Startup Script
# Created: October 8, 2025

echo "🔐 Starting Digital Proof of Integrity Application..."
echo "=================================================="
echo ""

# Check if we're in the right directory
if [ ! -f "streamlit_app_popup_metamask.py" ]; then
    echo "❌ Error: streamlit_app_popup_metamask.py not found"
    echo "💡 Please run this script from the project directory:"
    echo "   cd '/Users/hrithikkannankrishnan/Desktop/DBA5102 - Blockchain/Project'"
    exit 1
fi

echo "✅ Project directory confirmed"
echo "📂 Current directory: $(pwd)"
echo ""

# Check for Python and Streamlit
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python first."
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"

# Check for Streamlit
if ! python3 -c "import streamlit" &> /dev/null; then
    echo "⚠️  Streamlit not found. Installing..."
    pip3 install streamlit
fi

echo "✅ Streamlit ready"

# Check for required packages
echo "📦 Checking required packages..."

packages=("web3" "pyperclip")
missing_packages=()

for package in "${packages[@]}"; do
    if ! python3 -c "import $package" &> /dev/null; then
        missing_packages+=("$package")
    fi
done

if [ ${#missing_packages[@]} -gt 0 ]; then
    echo "⚠️  Installing missing packages: ${missing_packages[*]}"
    pip3 install "${missing_packages[@]}"
fi

echo "✅ All packages ready"
echo ""

# Kill any existing Streamlit processes on port 8507
echo "🧹 Cleaning up any existing processes..."
pkill -f "streamlit.*8507" 2>/dev/null || true

echo ""
echo "🚀 Starting Streamlit application..."
echo "📡 URL: http://localhost:8507"
echo ""
echo "🦊 Make sure MetaMask is installed and connected to Sepolia!"
echo "🔄 Session recovery will be available at the top of the page"
echo ""
echo "⏹️  Press Ctrl+C to stop the application"
echo "=================================================="
echo ""

# Start the application
streamlit run streamlit_app_popup_metamask.py --server.port 8507
