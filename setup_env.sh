#!/bin/bash

echo "🌞 Solar Panel Detection System - API Key Setup"
echo "================================================"
echo ""
echo "This script will help you set up your API keys."
echo ""

# Check if .env already exists
if [ -f .env ]; then
    echo "⚠️  .env file already exists!"
    read -p "Do you want to overwrite it? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 1
    fi
fi

echo ""
echo "📋 Step 1: Google Maps API Key"
echo "-------------------------------"
echo "1. Go to: https://console.cloud.google.com/google/maps-apis"
echo "2. Create a new project or select an existing one"
echo "3. Enable these APIs:"
echo "   - Maps Static API"
echo "   - Geocoding API"
echo "4. Go to 'Credentials' and create an API key"
echo ""
read -p "Enter your Google Maps API Key (or press Enter to skip): " GOOGLE_KEY

echo ""
echo "📋 Step 2: OpenAI API Key"
echo "--------------------------"
echo "1. Go to: https://platform.openai.com/api-keys"
echo "2. Sign in or create an account"
echo "3. Create a new API key"
echo ""
read -p "Enter your OpenAI API Key (or press Enter to skip): " OPENAI_KEY

# Create .env file
cat > .env << EOF
# Google Maps API Key
# Get it from: https://console.cloud.google.com/google/maps-apis
# Enable: Maps Static API, Geocoding API
GOOGLE_MAPS_API_KEY=${GOOGLE_KEY:-}

# OpenAI API Key
# Get it from: https://platform.openai.com/api-keys
OPENAI_API_KEY=${OPENAI_KEY:-}
EOF

echo ""
echo "✅ .env file created!"
echo ""
echo "📝 Note: You can edit .env file manually anytime to update your keys."
echo ""
echo "🚀 To start the server, run: python app.py"

