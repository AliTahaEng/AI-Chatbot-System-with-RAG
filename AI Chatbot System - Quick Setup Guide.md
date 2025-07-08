# AI Chatbot System - Quick Setup Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Get Your Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy your API key

### Step 2: Set Environment Variable
```bash
export GEMINI_API_KEY="your-actual-api-key-here"
```

### Step 3: Start the System
```bash
# Navigate to backend directory
cd ai-chatbot-backend

# Activate virtual environment
source venv/bin/activate

# Start the server
python src/main.py
```

### Step 4: Access the Application
Open your browser and go to: **http://localhost:5000**

That's it! 🎉

## 📋 What You Can Do

### 1. Chat with AI
- Click "New Conversation"
- Type your message and press Enter
- Get intelligent responses powered by Gemini AI

### 2. Upload Documents for RAG
- Click the "Docs" tab
- Upload PDF, DOCX, TXT, or image files
- Ask questions about your documents
- Get context-aware responses

### 3. Manage Conversations
- View all your chat history
- Switch between conversations
- Delete old conversations

## 🔧 System Requirements

- **Python**: 3.11+ (already installed)
- **Dependencies**: Already installed in virtual environment
- **API Key**: Google Gemini API key (free tier available)

## 📁 File Structure

```
ai-chatbot-backend/          # Main application
├── src/
│   ├── main.py             # Start the server with this file
│   ├── static/             # Frontend files (already built)
│   └── ...
├── venv/                   # Python environment (ready to use)
├── uploads/                # Your uploaded documents
├── chroma_db/             # Vector database (auto-created)
└── requirements.txt       # Dependencies list

ai-chatbot-frontend/        # Source code (for development)
└── ...
```

## 🛠️ Troubleshooting

### Problem: "API key not valid" error
**Solution**: Make sure you set the environment variable correctly:
```bash
export GEMINI_API_KEY="your-actual-api-key-here"
```

### Problem: Server won't start
**Solution**: Make sure you're in the right directory and virtual environment:
```bash
cd ai-chatbot-backend
source venv/bin/activate
python src/main.py
```

### Problem: Can't access the application
**Solution**: 
1. Check that the server is running (you should see "Running on http://127.0.0.1:5000")
2. Open http://localhost:5000 in your browser
3. Make sure no firewall is blocking port 5000

### Problem: Document upload fails
**Solution**: 
1. Check file format (PDF, DOCX, TXT, JPG, PNG, GIF, BMP, WEBP)
2. Make sure file size is reasonable (< 10MB recommended)
3. Check server logs for specific error messages

## 🌐 Production Deployment

### Option 1: Deploy to Cloud Platform
1. Upload the `ai-chatbot-backend` folder to your hosting service
2. Set `GEMINI_API_KEY` environment variable in your hosting platform
3. Install dependencies: `pip install -r requirements.txt`
4. Start with: `python src/main.py`

### Option 2: Deploy with Docker
```dockerfile
FROM python:3.11
WORKDIR /app
COPY ai-chatbot-backend/ .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["python", "src/main.py"]
```

## 🔒 Security Notes

- Keep your Gemini API key secure
- Don't commit API keys to version control
- In production, use environment variables or secure key management
- Consider rate limiting for production use

## 📊 Features Overview

| Feature | Description | Status |
|---------|-------------|--------|
| Chat Interface | Real-time messaging with AI | ✅ Ready |
| Document Upload | PDF, DOCX, TXT, Images | ✅ Ready |
| RAG System | Context-aware responses | ✅ Ready |
| Conversation History | Persistent chat sessions | ✅ Ready |
| Vector Search | Efficient document retrieval | ✅ Ready |
| Image Analysis | AI-powered image understanding | ✅ Ready |
| Statistics Dashboard | Usage metrics | ✅ Ready |

## 🆘 Need Help?

1. **Check the logs**: Look at the terminal where you started the server
2. **Verify API key**: Make sure it's set correctly and valid
3. **Check file permissions**: Ensure the application can write to uploads/ and chroma_db/
4. **Browser console**: Open developer tools to see any frontend errors

## 🎯 Next Steps

1. **Customize**: Modify the UI colors, add your branding
2. **Extend**: Add new document types or AI capabilities
3. **Scale**: Deploy to production with proper hosting
4. **Monitor**: Set up logging and monitoring for production use

---

**Enjoy your AI chatbot system! 🤖✨**

