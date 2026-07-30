#!/bin/bash

echo "=========================================="
echo "🚀 REAL Job Application System - Setup"
echo "=========================================="
echo ""

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.8 or higher from python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python $PYTHON_VERSION found"
echo ""

# Check Chrome
echo "Checking Google Chrome..."
if command -v google-chrome &> /dev/null || command -v chrome &> /dev/null; then
    echo "✅ Google Chrome is installed"
elif [ -d "/Applications/Google Chrome.app" ]; then
    echo "✅ Google Chrome is installed (Mac)"
elif [ -d "C:\Program Files\Google\Chrome" ] || [ -d "C:\Program Files (x86)\Google\Chrome" ]; then
    echo "✅ Google Chrome is installed (Windows)"
else
    echo "⚠️  Google Chrome not detected"
    echo "Please install Chrome from: https://www.google.com/chrome/"
fi
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install --quiet selenium webdriver-manager PyPDF2

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "⚠️  Some dependencies failed to install"
    echo "Try manually: pip install selenium webdriver-manager PyPDF2"
fi
echo ""

# Check for config file
echo "Checking configuration..."
if [ -f "real_config.json" ]; then
    echo "✅ Configuration file found"
    
    # Check if credentials are set
    if grep -q "YOUR_LINKEDIN_EMAIL" real_config.json; then
        echo "⚠️  LinkedIn credentials not configured!"
        echo "   Edit real_config.json and add your email/password"
    else
        echo "✅ LinkedIn credentials configured"
    fi
    
    if grep -q "YOUR_NAUKRI_EMAIL" real_config.json; then
        echo "⚠️  Naukri credentials not configured!"
        echo "   Edit real_config.json and add your email/password"
    else
        echo "✅ Naukri credentials configured"
    fi
else
    echo "❌ Configuration file not found: real_config.json"
fi
echo ""

# Summary
echo "=========================================="
echo "📋 Setup Summary"
echo "=========================================="
echo ""
echo "✅ Python installed"
echo "✅ Dependencies installed"
echo ""
echo "⚠️  IMPORTANT NEXT STEPS:"
echo ""
echo "1. Edit real_config.json with your credentials:"
echo "   - LinkedIn email & password"
echo "   - Naukri.com email & password"
echo ""
echo "2. Prepare your resume in PDF format"
echo ""
echo "3. Run the system:"
echo "   python3 real_job_applier.py your_resume.pdf"
echo ""
echo "4. Read REAL_SETUP_GUIDE.md for detailed instructions"
echo ""
echo "=========================================="
echo "⚠️  WARNING"
echo "=========================================="
echo ""
echo "This system applies to REAL jobs on live platforms!"
echo "- Use responsibly"
echo "- Max 15 applications/day recommended"
echo "- Risk of account suspension"
echo "- Read the guide before running"
echo ""
echo "=========================================="