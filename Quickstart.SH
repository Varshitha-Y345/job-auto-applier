#!/bin/bash

echo "=========================================="
echo "🚀 Job Auto-Applier Setup & Quick Start"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python $PYTHON_VERSION found"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -q PyPDF2 beautifulsoup4 requests schedule flask 2>/dev/null

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "⚠️  Some dependencies may have failed to install"
fi
echo ""

# Check for resume
echo "=========================================="
echo "📋 Setup Checklist"
echo "=========================================="
echo ""
echo "1. ✅ Python installed"
echo "2. ✅ Dependencies installed"
echo "3. ⏳ Resume file needed"
echo ""
echo "Please provide your resume in PDF format."
echo ""
echo "=========================================="
echo "🎯 How to Use"
echo "=========================================="
echo ""
echo "Run once:"
echo "  python3 job_auto_applier.py your_resume.pdf"
echo ""
echo "Run on schedule:"
echo "  python3 scheduler.py your_resume.pdf"
echo ""
echo "View dashboard:"
echo "  python3 dashboard.py"
echo "  Then visit: http://localhost:5000"
echo ""
echo "=========================================="
echo "📖 For more information, read README.md"
echo "=========================================="