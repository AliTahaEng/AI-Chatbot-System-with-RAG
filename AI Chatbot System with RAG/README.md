# AI Chatbot System with RAG Capabilities

A complete AI chatbot system built with React frontend, Flask backend, and Gemini API integration. Features document upload, RAG (Retrieval-Augmented Generation) capabilities, and efficient question answering.

## 🚀 Features

- **Modern React Frontend**: Clean, responsive UI with real-time chat interface
- **Flask Backend**: RESTful API with comprehensive error handling and logging
- **RAG Integration**: Upload documents (PDF, DOCX, TXT, images) for context-aware responses
- **Gemini AI**: Powered by Google's Gemini API for intelligent responses
- **Vector Database**: ChromaDB for efficient document embedding storage and retrieval
- **Document Processing**: Automatic text extraction and image analysis
- **Conversation Management**: Persistent chat history and conversation organization
- **Real-time Statistics**: System usage and performance metrics

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  Flask Backend  │    │   Gemini API    │
│                 │◄──►│                 │◄──►│                 │
│  - Chat UI      │    │  - REST API     │    │  - Text Gen     │
│  - File Upload  │    │  - RAG Logic    │    │  - Image Analysis│
│  - Conversations│    │  - Doc Process  │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   ChromaDB      │
                       │                 │
                       │  - Embeddings   │
                       │  - Vector Search│
                       │  - Persistence  │
                       └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- Google Gemini API Key

## 🛠️ Installation & Setup

### 1. Backend Setup

```bash
# Navigate to backend directory
cd ai-chatbot-backend

# Activate virtual environment
source venv/bin/activate

# Install dependencies (already installed)
pip install -r requirements.txt

# Set environment variable for Gemini API
export GEMINI_API_KEY="your-actual-gemini-api-key-here"

# Start the Flask server
python src/main.py
```

The backend will run on `http://localhost:5000`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd ai-chatbot-frontend

# Set Node.js path (if needed)
export PATH="/home/ubuntu/.nvm/versions/node/v22.13.0/bin:$PATH"

# Install dependencies (already installed)
npm install --legacy-peer-deps

# Start development server
npm run dev
```

The frontend will run on `http://localhost:5173`

### 3. Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Replace `"your-actual-gemini-api-key-here"` with your actual key

## 🎯 Usage

### Basic Chat
1. Open the frontend at `http://localhost:5173`
2. Click "New Conversation" to start chatting
3. Type your message and press Enter or click Send
4. The AI will respond using Gemini API

### Document Upload & RAG
1. Click on the "Docs" tab in the sidebar
2. Click "Upload Document" and select a file
3. Supported formats: PDF, DOCX, TXT, JPG, PNG, GIF, BMP, WEBP
4. The system will process and embed the document
5. Ask questions about your uploaded documents for context-aware responses

### Features Overview
- **Conversations**: Manage multiple chat sessions
- **Documents**: Upload and manage knowledge base
- **Stats**: View system usage statistics

## 🔧 API Endpoints

### Conversations
- `GET /api/conversations` - List all conversations
- `POST /api/conversations` - Create new conversation
- `GET /api/conversations/{id}` - Get conversation with messages
- `DELETE /api/conversations/{id}` - Delete conversation

### Messages
- `POST /api/conversations/{id}/messages` - Send message and get AI response

### Documents
- `GET /api/documents` - List all documents
- `POST /api/documents` - Upload and process document
- `DELETE /api/documents/{id}` - Delete document

### Statistics
- `GET /api/stats` - Get system statistics

## 📁 Project Structure

```
ai-chatbot-backend/
├── src/
│   ├── models/           # Database models
│   │   ├── user.py
│   │   ├── conversation.py
│   │   └── document.py
│   ├── routes/           # API routes
│   │   ├── user.py
│   │   └── chat.py
│   ├── services/         # Business logic
│   │   ├── rag_service.py
│   │   └── document_processor.py
│   ├── static/           # Frontend build files (for deployment)
│   ├── database/         # SQLite database
│   └── main.py           # Flask application entry point
├── uploads/              # Uploaded documents
├── chroma_db/           # ChromaDB persistence
├── venv/                # Python virtual environment
└── requirements.txt     # Python dependencies

ai-chatbot-frontend/
├── src/
│   ├── components/       # Reusable UI components
│   ├── App.jsx          # Main application component
│   ├── index.css        # Global styles with Tailwind
│   └── main.jsx         # React entry point
├── public/              # Static assets
├── node_modules/        # Node.js dependencies
└── package.json         # Node.js dependencies and scripts
```

## 🚀 Production Deployment

### Option 1: Full-Stack Deployment (Recommended)

```bash
# Build frontend for production
cd ai-chatbot-frontend
npm run build

# Copy build files to Flask static directory
cp -r dist/* ../ai-chatbot-backend/src/static/

# Deploy backend (includes frontend)
cd ../ai-chatbot-backend
# Use deployment service of choice (Heroku, Railway, etc.)
```

### Option 2: Separate Deployment

```bash
# Deploy frontend
cd ai-chatbot-frontend
npm run build
# Deploy dist/ folder to static hosting (Netlify, Vercel, etc.)

# Deploy backend
cd ai-chatbot-backend
# Deploy to backend hosting service
# Update frontend API_BASE_URL to backend URL
```

## 🔒 Environment Variables

Create a `.env` file in the backend directory:

```env
GEMINI_API_KEY=your-actual-gemini-api-key-here
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
```

## 🧪 Testing

The system has been tested with:
- ✅ Conversation creation and management
- ✅ Message sending and receiving
- ✅ Document upload and processing
- ✅ RAG functionality (requires valid API key)
- ✅ Error handling and logging
- ✅ Frontend-backend integration
- ✅ Responsive design

## 🔍 Troubleshooting

### Common Issues

1. **"API key not valid" error**
   - Ensure you have a valid Gemini API key
   - Check that the environment variable is set correctly

2. **Frontend can't connect to backend**
   - Verify backend is running on port 5000
   - Check CORS configuration in Flask app

3. **Document upload fails**
   - Check file format is supported
   - Ensure uploads directory exists and is writable

4. **ChromaDB errors**
   - Delete `chroma_db` directory and restart to reset vector database

### Logs

- Backend logs: Check terminal running Flask server
- Frontend logs: Check browser developer console

## 🛡️ Security Considerations

- API keys should be stored securely (environment variables)
- File uploads are validated for type and size
- CORS is configured for development (restrict in production)
- Input validation on all API endpoints

## 📈 Performance Optimization

- Document chunking for efficient embedding
- Vector search optimization with ChromaDB
- Conversation history limiting
- Efficient React state management
- Lazy loading for large document lists

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error messages
3. Ensure all dependencies are installed correctly
4. Verify API key configuration

---

**Built with ❤️ using React, Flask, and Gemini AI**

