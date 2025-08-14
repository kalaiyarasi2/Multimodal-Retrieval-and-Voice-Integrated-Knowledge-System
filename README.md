# Multi-Modal RAG Chat Application

A full-stack intelligent chat application powered by Retrieval-Augmented Generation (RAG) technology. This project combines a modern React frontend with a powerful FastAPI backend to provide AI-powered document analysis and question answering across multiple file formats.

## 🌟 Project Overview

This application allows users to:
- **Upload and process** various document types (PDF, DOCX, images, audio, video)
- **Ask questions** about uploaded content using natural language
- **Receive AI-powered answers** with source attribution
- **Use voice input** for hands-free interaction
- **Listen to responses** with text-to-speech functionality
- **Switch between AI models** (Groq Llama and Google Gemini)

## 🏗️ Architecture

```
┌─────────────────┐    HTTP/WebSocket    ┌─────────────────┐
│   React Frontend │ ◄──────────────────► │  FastAPI Backend │
│                 │                      │                 │
│ • Chat Interface │                      │ • RAG Processing │
│ • File Upload    │                      │ • AI Integration │
│ • Voice Input    │                      │ • Document Store │
│ • TTS Output     │                      │ • Vector Search  │
└─────────────────┘                      └─────────────────┘
```

## 🚀 Features

### Frontend Features
- **Modern UI/UX**: Clean, responsive design with dark/light theme support
- **Real-time Chat**: Interactive chat interface with message history
- **File Upload**: Drag-and-drop file upload with progress indicators
- **Voice Interface**: Speech-to-text input and text-to-speech output
- **Model Selection**: Choose between Groq and Gemini AI models
- **Source Attribution**: View which documents were used for answers
- **Related Questions**: AI-suggested follow-up questions

### Backend Features
- **Multi-Modal Processing**: Support for text, images, audio, and video files
- **Advanced RAG**: FAISS-based vector search with semantic understanding
- **AI Integration**: Groq (Llama 3 70B) and Google Gemini support
- **Document Intelligence**: OCR, vision analysis, and audio transcription
- **Real-time Processing**: Automatic document chunking and indexing
- **API-First Design**: RESTful API with comprehensive endpoints

## 📋 Prerequisites

### System Requirements
- **Node.js** 18+ (for frontend)
- **Python** 3.8+ (for backend)
- **FFmpeg** (for audio/video processing)
- **Modern web browser** with microphone support

### API Keys Required
- **GROQ_API_KEY**: [Get from Groq Console](https://console.groq.com/)
- **GEMINI_API_KEY**: [Get from Google AI Studio](https://aistudio.google.com/)
- **DEEPGRAM_API_KEY**: [Get from Deepgram Console](https://console.deepgram.com/)

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd project-bolt-sb1-usjqcr3t
```

### 2. Backend Setup

#### Navigate to Backend Directory
```bash
cd backend/multi_model_rag
```

#### Install Python Dependencies
```bash
pip install -r back_requirements.txt
```

#### Configure Environment Variables
Create a `.env` file in `backend/multi_model_rag/`:
```bash
# Required for Groq LLM (Llama models)
GROQ_API_KEY=your_groq_api_key_here

# Required for Gemini Vision and Gemini LLM  
GEMINI_API_KEY=your_gemini_api_key_here

# Required for audio transcription (voice input)
DEEPGRAM_API_KEY=your_deepgram_api_key_here
```

#### Start the Backend Server
```bash
python api.py
```

The backend will be available at `http://localhost:8000`

### 3. Frontend Setup

#### Navigate to Frontend Directory
```bash
cd project
```

#### Install Node.js Dependencies
```bash
npm install
```

#### Start the Development Server
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📁 Project Structure

```
project-bolt-sb1-usjqcr3t/
├── README.md                    # This file
├── backend/                     # Backend application
│   ├── README.md               # Backend-specific documentation
│   └── multi_model_rag/        # Main backend directory
│       ├── api.py              # FastAPI application
│       ├── gemini_groq.py      # Core RAG processing logic
│       ├── back_requirements.txt # Python dependencies
│       ├── knowledge_base/     # Document storage
│       ├── processed/          # Extracted text content
│       └── multi_rag/          # Virtual environment
└── project/                    # Frontend application
    ├── package.json            # Node.js dependencies
    ├── vite.config.ts          # Vite configuration
    ├── tailwind.config.js      # Tailwind CSS configuration
    ├── src/                    # Source code
    │   ├── App.tsx            # Main application component
    │   ├── types.ts           # TypeScript type definitions
    │   ├── components/        # React components
    │   │   ├── ChatInterface.tsx
    │   │   ├── SearchInterface.tsx
    │   │   ├── MessageComponent.tsx
    │   │   ├── Header.tsx
    │   │   └── SettingsModal.tsx
    │   └── main.tsx           # Application entry point
    └── index.html             # HTML template
```

## 🎯 Usage Guide

### 1. Starting the Application

#### Terminal 1 - Backend
```bash
cd backend/multi_model_rag
python api.py
```

#### Terminal 2 - Frontend
```bash
cd project
npm run dev
```

### 2. Using the Application

#### Upload Documents
1. Click the **upload icon** or drag files to the interface
2. Supported formats: PDF, DOCX, TXT, JPG, PNG, MP3, WAV, MP4
3. Wait for processing confirmation

#### Ask Questions
1. Type your question in the search bar
2. Use **voice input** by clicking the microphone icon
3. Choose your preferred AI model (Groq or Gemini)
4. View AI-generated answers with source attribution

#### Voice Features
- **Speech-to-Text**: Click microphone to speak your question
- **Text-to-Speech**: Click the speaker icon to hear responses
- **Continuous Listening**: Enable for hands-free interaction

### 3. Advanced Features

#### Model Selection
- **Groq (Llama 3 70B)**: Fast, efficient responses
- **Google Gemini**: Advanced reasoning and analysis

#### Source Management
- View which documents were used for answers
- Access processed source files
- Track document processing status

## 🔧 Configuration

### Frontend Configuration

#### API Endpoint
Update the API base URL in `src/App.tsx`:
```typescript
const API_BASE_URL = 'http://localhost:8000'; // Change as needed
```

#### Theme Configuration
The application supports dark and light themes, configurable in the settings modal.

### Backend Configuration

#### Model Settings
- **Embedding Model**: `intfloat/e5-large-v2`
- **Chunk Size**: Configurable in `gemini_groq.py`
- **Max File Size**: 50MB (configurable in `api.py`)

#### Supported File Types
- **Documents**: PDF, DOCX, TXT
- **Images**: JPG, JPEG, PNG, GIF, WEBP
- **Audio**: MP3, WAV, M4A
- **Video**: MP4, AVI, MOV

## 🧪 Testing

### Backend Testing
```bash
cd backend/multi_model_rag
python test_upload.py
```

### Frontend Testing
```bash
cd project
npm run lint
npm run build
```

### Manual Testing
```bash
# Test backend health
curl http://localhost:8000/api/health

# Test file upload
curl -X POST -F "file=@test.pdf" http://localhost:8000/api/upload

# Test query
curl -X POST -H "Content-Type: application/json" \
  -d '{"question": "What is this about?", "llm_provider": "groq"}' \
  http://localhost:8000/api/query
```

## 🔍 Troubleshooting

### Common Issues

#### Frontend Issues
1. **CORS Errors**: Ensure backend CORS is configured correctly
2. **API Connection**: Verify backend is running on correct port
3. **Voice Input**: Check browser microphone permissions

#### Backend Issues
1. **API Key Errors**: Verify all API keys are set in `.env`
2. **File Upload Failures**: Check file size and format
3. **Memory Issues**: Reduce chunk size for large documents

#### Voice Transcription Issues
1. **500 Error**: Ensure `DEEPGRAM_API_KEY` is configured
2. **Audio Format**: Use supported formats (MP3, WAV, M4A)
3. **Network**: Check internet connectivity

### Performance Optimization

#### For Large Document Collections
- Adjust chunk size in backend configuration
- Use batch processing for multiple files
- Implement caching for frequent queries

#### For Production Deployment
- Use production-grade servers
- Implement load balancing
- Add authentication and rate limiting
- Set up monitoring and logging

## 🔒 Security Considerations

### Production Deployment
- **Authentication**: Implement user authentication
- **Rate Limiting**: Prevent API abuse
- **File Validation**: Secure file upload handling
- **API Key Security**: Use environment variables
- **HTTPS**: Enable SSL/TLS encryption

### Data Privacy
- **Document Encryption**: Encrypt sensitive files
- **Access Control**: Implement role-based access
- **Audit Logging**: Track system usage
- **Data Retention**: Set up cleanup policies

## 📈 Monitoring & Analytics

### System Metrics
- Document processing time
- Query response latency
- Memory and CPU usage
- API endpoint usage statistics

### User Analytics
- Upload frequency by file type
- Query patterns and popular topics
- Voice usage statistics
- Model preference trends

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Set up development environment
4. Make your changes
5. Add tests for new functionality
6. Submit a pull request

### Code Standards
- **Frontend**: TypeScript, ESLint, Prettier
- **Backend**: Python PEP 8, type hints
- **Testing**: Unit tests for critical functions
- **Documentation**: Update README for new features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Getting Help
1. Check the troubleshooting section
2. Review API documentation
3. Check system logs for errors
4. Create an issue with detailed information

### Community
- **Issues**: Report bugs and request features
- **Discussions**: Share ideas and ask questions
- **Wiki**: Additional documentation and guides

## 🔮 Roadmap

### Planned Features
- **Multi-language Support**: Internationalization
- **Advanced Analytics**: Usage insights and reporting
- **Collaborative Features**: Shared workspaces
- **Mobile App**: Native mobile application
- **Plugin System**: Extensible architecture

### Performance Improvements
- **Caching Layer**: Redis integration
- **CDN Integration**: Static asset optimization
- **Database**: Persistent storage for large datasets
- **Microservices**: Scalable architecture

---

**Note**: This application requires active internet connectivity for AI model API calls. Ensure stable network connection for optimal performance.

**Version**: 1.0.0  
**Last Updated**: January 2025
