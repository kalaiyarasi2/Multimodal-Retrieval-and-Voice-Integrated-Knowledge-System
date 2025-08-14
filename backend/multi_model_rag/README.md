# Multi-Modal RAG API Setup

## Environment Variables Required

Create a `.env` file in this directory with the following variables:

```bash
# Required for Groq LLM (Llama models)
GROQ_API_KEY=your_groq_api_key_here

# Required for Gemini Vision and Gemini LLM  
GEMINI_API_KEY=your_gemini_api_key_here

# Required for audio transcription (voice input)
DEEPGRAM_API_KEY=your_deepgram_api_key_here
```

## Installation

1. Install the required dependencies:
```bash
pip install -r back_requirements.txt
```

2. Make sure you have the required API keys:
   - **GROQ_API_KEY**: Get from [Groq Console](https://console.groq.com/)
   - **GEMINI_API_KEY**: Get from [Google AI Studio](https://aistudio.google.com/)
   - **DEEPGRAM_API_KEY**: Get from [Deepgram Console](https://console.deepgram.com/)

## Voice Transcription Issue Fix

If you get a 500 error when using the voice icon, it's likely due to:

1. **Missing DEEPGRAM_API_KEY**: Add it to your `.env` file
2. **Missing dependencies**: Run `pip install -r back_requirements.txt`
3. **API key not loaded**: Make sure your `.env` file is in the correct location

## Running the API

```bash
python api.py
```

The API will be available at `http://localhost:8000`

## Features

- **Text RAG**: Query your knowledge base with text
- **Voice Input**: Use voice to ask questions (requires Deepgram API key)
- **Text-to-Speech**: Listen to responses (uses gTTS)
- **Multi-Modal**: Supports PDF, DOCX, images, audio, and video files
- **Source Tracking**: Shows which processed files were used for answers
