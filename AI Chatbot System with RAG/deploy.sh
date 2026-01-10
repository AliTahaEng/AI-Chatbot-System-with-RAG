#!/bin/bash

# AI Chatbot Deployment Script
echo "🚀 Starting AI Chatbot deployment..."

# Check if we're in the right directory
if [ ! -d "ai-chatbot-backend" ] || [ ! -d "ai-chatbot-frontend" ]; then
    echo "❌ Error: Please run this script from the directory containing both ai-chatbot-backend and ai-chatbot-frontend folders"
    exit 1
fi

# Check for Gemini API key
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  Warning: GEMINI_API_KEY environment variable not set"
    echo "   Please set it with: export GEMINI_API_KEY='your-api-key-here'"
    echo "   You can get an API key from: https://makersuite.google.com/app/apikey"
fi

# Set Node.js path
export PATH="/home/ubuntu/.nvm/versions/node/v22.13.0/bin:$PATH"

echo "📦 Building frontend for production..."
cd ai-chatbot-frontend

# Update API URL for production (if needed)
if [ "$1" = "production" ]; then
    echo "🔧 Updating API URL for production..."
    sed -i "s|http://localhost:5000/api|/api|g" src/App.jsx
fi

# Build frontend
npm run build

if [ $? -ne 0 ]; then
    echo "❌ Frontend build failed"
    exit 1
fi

echo "📁 Copying frontend build to Flask static directory..."
cp -r dist/* ../ai-chatbot-backend/src/static/

echo "🐍 Setting up backend..."
cd ../ai-chatbot-backend

# Activate virtual environment
source venv/bin/activate

# Update requirements.txt
pip freeze > requirements.txt

echo "✅ Deployment preparation complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Set your Gemini API key: export GEMINI_API_KEY='your-api-key-here'"
echo "2. Start the server: cd ai-chatbot-backend && source venv/bin/activate && python src/main.py"
echo "3. Access the application at: http://localhost:5000"
echo ""
echo "🌐 For production deployment:"
echo "- Deploy the ai-chatbot-backend folder to your hosting service"
echo "- Ensure GEMINI_API_KEY is set in production environment"
echo "- The frontend is now served from Flask's static directory"
echo ""
echo "📚 See README.md for detailed instructions"

