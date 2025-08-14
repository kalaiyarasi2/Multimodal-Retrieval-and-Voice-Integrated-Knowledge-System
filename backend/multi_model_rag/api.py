from fastapi import FastAPI, HTTPException, Query, Body, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
from pydantic import BaseModel
from typing import List, Optional
import os
import sys
from datetime import datetime
import uuid
import base64
from io import BytesIO
import shutil

# Import RAG utility functions and models
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from gemini_groq import (
    load_documents,
    create_faiss_index,
    rag_query,
    show_supported_formats,
    SentenceTransformer
)

app = FastAPI(title="Multi-Modal RAG API")

# CORS setup for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models for request and response
class QueryRequest(BaseModel):
    question: str
    llm_provider: str = "groq"

class Source(BaseModel):
    title: str
    url: str
    snippet: str
    filename: str

class QueryResponse(BaseModel):
    id: str
    type: str = "assistant"
    content: str
    timestamp: str
    sources: Optional[List[Source]] = None
    relatedQuestions: Optional[List[str]] = None

class AudioTranscriptionRequest(BaseModel):
    audio_data: str

class AudioTranscriptionResponse(BaseModel):
    transcript: str

# Global vars for RAG index and embedder
chunks = None
index = None
embedder = None
groq_client = None

# Load RAG system on startup
@app.on_event("startup")
async def startup_event():
    global chunks, index, embedder, groq_client
    import groq
    from dotenv import load_dotenv

    load_dotenv()
    try:
        os.chdir(BASE_DIR)
    except Exception:
        pass

    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key:
        groq_client = groq.Client(api_key=groq_api_key)

    document_folder = os.path.join(BASE_DIR, "knowledge_base")
    print(f"\n📂 Loading documents from: {document_folder}")
    chunks = load_documents(document_folder)
    if not chunks:
        print("⚠️ No text extracted. System may not work properly.")
        return

    print("\n🧠 Loading embedding model: 'intfloat/e5-large-v2'...")
    embedder = SentenceTransformer("intfloat/e5-large-v2")

    print("\n🔧 Creating or loading FAISS index...")
    index, chunks = create_faiss_index(chunks, embedder)
    print("\n🚀 RAG System is Ready!")

# Query endpoint for AI questions
@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    global chunks, index, embedder, groq_client
    if not chunks or not index or not embedder:
        raise HTTPException(status_code=500, detail="RAG not initialized")

    answer, context = rag_query(
        question=request.question,
        groq_client=groq_client,
        faiss_index=index,
        chunks=chunks,
        embedder=embedder,
        model_name="llama3-70b-8192",
        llm_provider=request.llm_provider
    )

    # Find the most recent processed file to use as source
    processed_dir = os.path.join(BASE_DIR, "processed")
    source_filename = "processed_content.txt"  # default fallback
    
    if os.path.exists(processed_dir):
        processed_files = [f for f in os.listdir(processed_dir) if f.endswith('.txt')]
        if processed_files:
            # Get the most recent file
            processed_files.sort(key=lambda x: os.path.getmtime(os.path.join(processed_dir, x)), reverse=True)
            source_filename = processed_files[0]
            print(f"📄 Using source file: {source_filename}")
        else:
            print("⚠️ No processed files found")
    else:
        print("⚠️ Processed directory not found")
    
    sources = [Source(
        title="Source",
        url="#",
        snippet=context[:200] + "..." if len(context) > 200 else context,
        filename=source_filename
    )]
    related_questions = [
        f"Tell me more about {request.question.split()[0]}",
        f"What are the key points about {' '.join(request.question.split()[:3])}",
        f"How does this relate to {request.question.split()[-1]}"
    ]

    return QueryResponse(
        id=str(uuid.uuid4()),
        content=answer,
        timestamp=datetime.now().isoformat(),
        sources=sources,
        relatedQuestions=related_questions
    )

# File upload endpoint saving files in knowledge_base folder
@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    print(f"\n📁 File upload request received: {file.filename}")

    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    # Max file size 50MB check
    if hasattr(file, "size") and file.size and file.size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Max 50MB")

    # Supported file types
    supported_exts = {
        ".pdf", ".docx", ".txt", ".jpg", ".jpeg", ".png", ".gif", ".webp",
        ".mp3", ".wav", ".m4a", ".mp4", ".avi", ".mov"
    }
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in supported_exts:
        raise HTTPException(status_code=400, detail=f"File type {ext} not supported.")

    kb_dir = os.path.join(BASE_DIR, "knowledge_base")
    os.makedirs(kb_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{timestamp}_{file.filename.replace(' ', '_')}"
    save_path = os.path.join(kb_dir, safe_name)

    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    print(f"✅ File saved to {save_path}")
    return {"message": "File uploaded successfully", "filename": safe_name}

# Reload RAG system to include new docs
@app.post("/api/reload")
async def reload_rag_system():
    global chunks, index, embedder
    try:
        print("\n🔄 Reloading RAG system...")
        kb_dir = os.path.join(BASE_DIR, "knowledge_base")
        chunks = load_documents(kb_dir)
        if not chunks:
            raise HTTPException(status_code=500, detail="No documents found")

        index, chunks = create_faiss_index(chunks, embedder)
        print("✅ RAG reloaded successfully")
        return {"message": "RAG system reloaded", "chunks_count": len(chunks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reload error: {str(e)}")

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "system_ready": chunks is not None and index is not None}

# Audio transcription endpoint (uses Deepgram)
@app.post("/api/transcribe", response_model=AudioTranscriptionResponse)
async def transcribe_audio(request: AudioTranscriptionRequest):
    try:
        from dotenv import load_dotenv
        load_dotenv()
        deepgram_api_key = os.getenv("DEEPGRAM_API_KEY")
        
        if not deepgram_api_key:
            raise HTTPException(
                status_code=400, 
                detail="Deepgram API key not configured. Please add DEEPGRAM_API_KEY to your .env file."
            )
        
        # Decode base64 audio data
        audio_bytes = base64.b64decode(request.audio_data)
        audio_buffer = BytesIO(audio_bytes)
        
        # Convert to numpy array for processing
        from gemini_groq import transcribe_with_deepgram_live
        import soundfile as sf
        
        try:
            # Try to read audio data with soundfile
            audio_data, samplerate = sf.read(audio_buffer)
        except Exception as sf_error:
            print(f"Soundfile error: {sf_error}")
            # Fallback: try to convert to WAV format first
            try:
                from pydub import AudioSegment
                import io
                
                # Convert to WAV format
                audio_buffer.seek(0)
                audio = AudioSegment.from_file(audio_buffer)
                wav_buffer = io.BytesIO()
                audio.export(wav_buffer, format="wav")
                wav_buffer.seek(0)
                
                # Read WAV data
                audio_data, samplerate = sf.read(wav_buffer)
                print("✅ Audio converted to WAV format successfully")
            except Exception as convert_error:
                print(f"Audio conversion error: {convert_error}")
                raise HTTPException(status_code=400, detail="Unsupported audio format. Please use MP3, WAV, or M4A.")
        
        # Transcribe audio
        transcript = transcribe_with_deepgram_live(audio_data, samplerate)
        
        if not transcript:
            raise HTTPException(status_code=500, detail="Failed to transcribe audio")
        
        return AudioTranscriptionResponse(transcript=transcript)
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        print(f"Transcription error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error transcribing audio: {str(e)}")

# Text-to-speech endpoint (using gTTS)
@app.post("/api/speak")
async def speak_text(request: dict):
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        from gtts import gTTS
        tts = gTTS(text=text, lang='en', slow=False)
        mp3_fp = BytesIO()
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        audio_base64 = base64.b64encode(mp3_fp.read()).decode("utf-8")
        return {"audio": audio_base64}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS error: {str(e)}")

# File serving endpoint for source files
@app.get("/api/source/{filename:path}")
async def get_source_file(filename: str):
    try:
        # Security: prevent directory traversal
        if ".." in filename or filename.startswith("/"):
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        # Look for the file in the processed directory first
        file_path = os.path.join(BASE_DIR, "processed", filename)
        
        # If not found in processed, check knowledge_base directory
        if not os.path.exists(file_path):
            file_path = os.path.join(BASE_DIR, "knowledge_base", filename)
            
            # Also check in subdirectories of knowledge_base
            if not os.path.exists(file_path):
                for root, dirs, files in os.walk(os.path.join(BASE_DIR, "knowledge_base")):
                    if filename in files:
                        file_path = os.path.join(root, filename)
                        break
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail=f"File not found: {filename}")
        
        # Check if it's a file (not a directory)
        if not os.path.isfile(file_path):
            raise HTTPException(status_code=400, detail="Not a file")
        
        # Return the file
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type='application/octet-stream'
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error serving file: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
