# =============================
# 📦 IMPORTS & SETUP
# =============================
import os
import numpy as np
import pickle
import hashlib
import re
from PyPDF2 import PdfReader
from docx import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import faiss
from groq import Groq
from dotenv import load_dotenv
from PIL import Image
import google.generativeai as genai
import cv2
from moviepy.editor import VideoFileClip

# 🔊 AUDIO & VOICE DEPENDENCIES
import sounddevice as sd
from pydub import AudioSegment
from gtts import gTTS
from io import BytesIO
import wave

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# Initialize clients
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
if not GEMINI_API_KEY:
    raise ValueError("❌ GEMINI_API_KEY is required for image/video and Gemini LLM. Please add it to .env")
genai.configure(api_key=GEMINI_API_KEY)

# =============================
# 1. Text Cleaning Utility
# =============================
def clean_text(text):
    """Clean and normalize extracted text"""
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r' +', ' ', text)
    text = re.sub(r'\t+', ' ', text)
    return text.strip()

# =============================
# 2. Image Processing with Gemini (Updated Prompt!)
# =============================
def process_image_with_gemini(image_path):
    """Process image using Google Gemini Vision with enhanced prompt"""
    try:
        print(f"🖼️ Gemini Vision: {os.path.basename(image_path)}")
        img = Image.open(image_path)
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = """
Extract detailed information as follows:

Identified Person:

Provide the full name if confidently identified.

If uncertain, list possible candidates with reasons and distinguishing features.

If the person is unknown, clearly state that and describe notable facial features, attire, or other identifiable traits.

Action / Role:

Describe precisely what the person is doing or the activity visible.

Mention their possible role or profession if inferable (e.g., CEO, speaker, author).

Visible Text:

Transcribe all visible text in the image, if any.

Context, Setting, or Environment:

Describe the background, location, and setting in detail (e.g., studio, office, conference).

Note any contextual clues that might help identification.

Emotional Tone or Purpose:

Characterize the mood, expression, and intended effect of the photo (e.g., formal, friendly, promotional).
Be detailed, accurate, and structured. This output will be used in a RAG system.
"""

        response = model.generate_content([prompt, img])
        if response.text:
            cleaned = clean_text(response.text.strip())
            print(f"✅ Gemini processed: {os.path.basename(image_path)}")
            return cleaned
        else:
            print(f"⚠️ Gemini returned no text for: {os.path.basename(image_path)}")
            return None
    except Exception as e:
        print(f"❌ Gemini failed: {str(e)}")
        return None

def extract_text_from_image(image_path):
    """Extract text/description from image using Gemini"""
    description = process_image_with_gemini(image_path)
    if description:
        filename = os.path.basename(image_path)
        return f"Image File: {filename}\nImage Description:\n{description}"
    return ""

# =============================
# 3. Audio Processing with Deepgram
# =============================
def is_audio_file(filename):
    audio_exts = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.wma', '.aac'}
    return os.path.splitext(filename.lower())[1] in audio_exts

def is_image_file(filename):
    image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
    return os.path.splitext(filename.lower())[1] in image_exts

def is_video_file(filename):
    video_exts = {'.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'}
    return os.path.splitext(filename.lower())[1] in video_exts

def transcribe_audio_with_deepgram(audio_path , lang_code='ta'):
    """Transcribe audio using Deepgram API (v2 syntax)"""
    try:
        print(f"🎙️ Deepgram: {os.path.basename(audio_path)}")
        from deepgram import Deepgram
        dg_client = Deepgram(DEEPGRAM_API_KEY)
        with open(audio_path, "rb") as audio_file:
            source = {'buffer': audio_file.read(), 'mimetype': 'audio/mp3'}
        options = {
            'punctuate': True,
            'paragraphs': True,
            'language': lang_code,
            'tier': 'enhanced',
            'model': 'general'
        }
        response = dg_client.transcription.sync_prerecorded(source, options)
        transcript = response['results']['channels'][0]['alternatives'][0]['transcript']
        cleaned = clean_text(transcript.strip())
        print(f"✅ Deepgram transcribed: {os.path.basename(audio_path)}")
        return cleaned
    except Exception as e:
        print(f"❌ Deepgram error: {str(e)}")
        return None

# =============================
# 4. Video Processing: Audio + Frames
# =============================
def extract_audio_from_video(video_path, audio_output="temp_audio.wav"):
    """Extract audio from video as WAV for Deepgram"""
    try:
        print(f"🎧 Extracting audio from video: {os.path.basename(video_path)}")
        clip = VideoFileClip(video_path)
        if clip.audio is None:
            print("🔇 No audio track found in video.")
            return None
        clip.audio.write_audiofile(audio_output, codec='pcm_s16le')
        print(f"✅ Audio extracted: {audio_output}")
        return audio_output
    except Exception as e:
        print(f"❌ Failed to extract audio from video: {str(e)}")
        return None

def extract_keyframes(video_path, output_folder="keyframes", interval_sec=15):
    """Extract one frame every `interval_sec` seconds"""
    try:
        os.makedirs(output_folder, exist_ok=True)
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        interval_frames = int(fps * interval_sec)
        frame_count = 0
        saved_paths = []
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_count % interval_frames == 0:
                img_path = os.path.join(output_folder, f"frame_{frame_count}.jpg")
                cv2.imwrite(img_path, frame)
                saved_paths.append(img_path)
            frame_count += 1
        cap.release()
        print(f"✅ Extracted {len(saved_paths)} keyframes from {os.path.basename(video_path)}")
        return saved_paths
    except Exception as e:
        print(f"❌ Frame extraction failed: {str(e)}")
        return []

def process_video(video_path):
    """Process video: transcribe audio + analyze frames with Gemini"""
    filename = os.path.basename(video_path)
    print(f"🎥 Processing video: {filename}")
    combined_text = f"Video File: {filename}\n"
    # Step 1: Extract and transcribe audio
    audio_file = extract_audio_from_video(video_path)
    if audio_file and DEEPGRAM_API_KEY:
        transcript = transcribe_audio_with_deepgram(audio_file)
        if transcript:
            combined_text += f"\nTranscribed Audio Content:\n{transcript}"
        if os.path.exists(audio_file):
            os.remove(audio_file)
    elif not DEEPGRAM_API_KEY:
        print("⚠️ DEEPGRAM_API_KEY missing — skipping audio transcription.")
    else:
        print("⚠️ No audio extracted from video.")
    # Step 2: Extract and analyze keyframes
    keyframes = extract_keyframes(video_path, interval_sec=15)
    if keyframes:
        combined_text += "\nVisual Content (Keyframes):"
        for img_path in keyframes:
            desc = process_image_with_gemini(img_path)
            frame_num = int(img_path.split('_')[-1].split('.')[0])
            fps = 30  # approximate
            timestamp = int(frame_num / fps)
            if desc:
                combined_text += f"\n[Frame ~{timestamp}s]\n{desc}"
            if os.path.exists(img_path):
                os.remove(img_path)
    return combined_text.strip() if len(combined_text) > len(f"Video File: {filename}") else None

# =============================
# 5. Document Text Extraction
# =============================
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return clean_text(text)

def extract_text_from_docx(docx_path):
    doc = Document(docx_path)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    for table in doc.tables:
        for row in table.rows:
            row_text = "\t".join(cell.text.strip() for cell in row.cells)
            text += row_text + "\n"
    return clean_text(text)

def extract_text_from_txt(txt_path):
    """Read plain text file content"""
    try:
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()
        return clean_text(text)
    except Exception as e:
        print(f"❌ Failed to read TXT file {txt_path}: {e}")
        return ""


# =============================
# 6. Load & Process Documents
# =============================
def load_documents(folder_path):
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Folder '{folder_path}' not found.")
    chunks = []
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=64,
        separators=["\n", "\n\n", ". ", " ", ""]
    )
    os.makedirs("processed", exist_ok=True)
    for filename in sorted(os.listdir(folder_path)):
        file_path = os.path.join(folder_path, filename)
        text = ""
        if filename.lower().endswith(".pdf"):
            print(f"📄 PDF: {filename}")
            text = extract_text_from_pdf(file_path)
        elif filename.lower().endswith(".docx"):
            print(f"📎 DOCX: {filename}")
            text = extract_text_from_docx(file_path)
        elif filename.lower().endswith(".txt"):
            print(f"📄 TXT: {filename}")
            text = extract_text_from_txt(file_path)
        elif is_image_file(filename):
            print(f"🖼️ IMAGE: {filename}")
            text = extract_text_from_image(file_path)
            if not text.strip():
                print(f"⚠️ No content extracted from image: {filename}")
                continue
        elif is_audio_file(filename):
            print(f"🎙️ AUDIO: {filename}")
            if not DEEPGRAM_API_KEY:
                print("❌ DEEPGRAM_API_KEY not set. Skipping audio file.")
                continue
            raw_transcript = transcribe_audio_with_deepgram(file_path)
            if not raw_transcript or not raw_transcript.strip():
                print(f"⚠️ No transcription from audio: {filename}")
                continue
            text = f"Audio File: {filename}\nTranscribed Content:\n{raw_transcript}"
        elif is_video_file(filename):
            print(f"🎥 VIDEO: {filename}")
            if not DEEPGRAM_API_KEY and not GEMINI_API_KEY:
                print("❌ Missing DEEPGRAM or GEMINI API key. Skipping video.")
                continue
            video_text = process_video(file_path)
            if not video_text:
                print(f"⚠️ No content extracted from video: {filename}")
                continue
            text = video_text
        else:
            print(f"❌ Unsupported: {filename}")
            continue
        if text.strip():
            output_filename = f"{os.path.splitext(filename)[0]}.txt"
            with open(os.path.join("processed", output_filename), "w", encoding="utf-8") as f:
                f.write(text)
            file_chunks = text_splitter.split_text(text)
            print(f"✂️ {len(file_chunks)} chunks from {filename}")
            chunks.extend(file_chunks)
        else:
            print(f"⚠️ No text extracted from: {filename}")
    print(f"\n✅ Total chunks created: {len(chunks)}")
    return chunks

# =============================
# 7. Smart Cache with Folder Hash
# =============================
def calculate_folder_hash(folder_path):
    hash_md5 = hashlib.md5()
    for filename in sorted(os.listdir(folder_path)):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
    return hash_md5.hexdigest()

# =============================
# 8. FAISS Index with Caching
# =============================
def create_faiss_index(chunks, embedder, force_rebuild=False):
    index_file = "faiss_index.bin"
    chunks_file = "chunks.pkl"
    hash_file = "doc_hash.txt"
    current_hash = calculate_folder_hash("knowledge_base")
    previous_hash = ""
    if os.path.exists(hash_file):
        with open(hash_file, "r") as f:
            previous_hash = f.read().strip()
    if (not force_rebuild and
        os.path.exists(index_file) and
        os.path.exists(chunks_file) and
        current_hash == previous_hash):
        print("🔁 Loading cached FAISS index...")
        index = faiss.read_index(index_file)
        with open(chunks_file, "rb") as f:
            saved_chunks = pickle.load(f)
        return index, saved_chunks
    print("🆕 Building new FAISS index...")
    passages = ["passage: " + chunk for chunk in chunks]
    embeddings = embedder.encode(passages, show_progress_bar=True)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))
    faiss.write_index(index, index_file)
    with open(chunks_file, "wb") as f:
        pickle.dump(chunks, f)
    with open(hash_file, "w") as f:
        f.write(current_hash)
    print(f"✅ FAISS index built with {len(chunks)} chunks.")
    return index, chunks

# =============================
# 9. RAG Query Function (With Gemini & Groq Support)
# =============================
def rag_query(question, groq_client, faiss_index, chunks, embedder, 
              model_name="llama3-70b-8192", llm_provider="groq"):
    """
    Perform RAG query using either Groq (Llama) or Google Gemini.
    
    Args:
        question (str): User question
        groq_client: Groq client for Llama
        faiss_index: FAISS vector index
        chunks (list): List of text chunks
        embedder: SentenceTransformer model
        model_name (str): Model name for Groq
        llm_provider (str): 'groq' or 'gemini'
    
    Returns:
        answer (str), context (str)
    """
    print(f"\n🔍 Query: {question} [Using: {llm_provider.upper()}]")
    
    # Retrieve context
    query_emb = embedder.encode(["query: " + question])
    distances, indices = faiss_index.search(np.array(query_emb), k=6)
    context = "\n".join([chunks[i] for i in indices[0] if i < len(chunks)])
    
    full_prompt = f"""You are a helpful AI assistant. Use the context to answer the question precisely.
If the answer isn't in the context, say 'I don't know'.
Be concise and accurate.

Context:
{context}

Question:
{question}"""

    # === Groq (Llama) ===
    if llm_provider == "groq":
        if not groq_client:
            return "❌ Groq client not initialized. Check GROQ_API_KEY.", context
        try:
            response = groq_client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "user", "content": full_prompt}
                ],
                temperature=0.3,
                max_tokens=512,
                top_p=0.9,
                stream=False
            )
            answer = response.choices[0].message.content.strip()
            return answer, context
        except Exception as e:
            return f"❌ LLM Error (Groq): {str(e)}", context

    # === Gemini ===
    elif llm_provider == "gemini":
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(full_prompt)
            if response.text:
                answer = response.text.strip()
            else:
                answer = "I don't know."
            return answer, context
        except Exception as e:
            error_msg = str(e)
            if "API key" in error_msg:
                return "❌ Gemini API key error. Check GEMINI_API_KEY.", context
            return f"❌ LLM Error (Gemini): {error_msg}", context

    else:
        return f"❌ Unknown LLM provider: {llm_provider}", context

# =============================
# 10. Utilities & Info
# =============================
def show_supported_formats():
    print("\n📋 Supported Formats:")
    print("📄 Documents: PDF (.pdf), Word (.docx)")
    print("🖼️ Images: JPG, PNG, GIF, BMP, TIFF, WebP")
    print("🎙️ Audio: MP3, WAV, M4A, FLAC, OGG, AAC")
    print("🎥 Videos: MP4, AVI, MKV, MOV, WebM, FLV")
    print("\n🔧 APIs Used:")
    if GEMINI_API_KEY:
        print("✅ Google Gemini Vision & LLM (Images, Video, Text)")
    else:
        print("❌ Gemini API Key missing — image/video/Gemini LLM disabled")
    if DEEPGRAM_API_KEY:
        print("✅ Deepgram AI (Audio & Video Transcription)")
    else:
        print("❌ Deepgram API Key missing — audio/video processing skipped")

def analyze_folder_contents(folder_path):
    if not os.path.exists(folder_path):
        print(f"❌ Folder not found: {folder_path}")
        return
    files = os.listdir(folder_path)
    pdfs = [f for f in files if f.lower().endswith('.pdf')]
    docs = [f for f in files if f.lower().endswith('.docx')]
    txts = [f for f in files if f.lower().endswith('.txt')]
    imgs = [f for f in files if is_image_file(f)]
    audios = [f for f in files if is_audio_file(f)]
    videos = [f for f in files if is_video_file(f)]
    others = [f for f in files if f not in pdfs + docs + txts + imgs + audios + videos]
    print(f"\n📊 Folder Analysis: {folder_path}")
    print(f"📄 PDFs: {len(pdfs)}")
    print(f"📎 DOCX: {len(docs)}")
    print(f"TXTs: {len(txts)}")
    print(f"🖼️ Images: {len(imgs)}")
    print(f"🎙️ Audios: {len(audios)}")
    print(f"🎥 Videos: {len(videos)}")
    print(f"❓ Others: {len(others)}")
    if others:
        print(f"⚠️ Unsupported: {', '.join(others)}")

# =============================
# 11. Voice Input & Output
# =============================
SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.01
TIMEOUT = 1.5

def record_until_silence(samplerate=SAMPLE_RATE, max_duration=15):
    """Record audio until silence is detected"""
    chunk_duration = 0.25
    chunk_size = int(samplerate * chunk_duration)
    all_frames = []
    silent_chunks = 0
    max_silent_chunks = int(TIMEOUT / chunk_duration)

    print("🎙️ Speak now (will stop after silence)...")
    try:
        with sd.InputStream(samplerate=samplerate, channels=1, dtype='float32') as stream:
            while len(all_frames) < max_duration * samplerate:
                frames, _ = stream.read(chunk_size)
                all_frames.extend(frames)
                if np.mean(np.abs(frames)) < SILENCE_THRESHOLD:
                    silent_chunks += 1
                else:
                    silent_chunks = 0
                if silent_chunks > max_silent_chunks:
                    break
    except Exception as e:
        print(f"❌ Error recording: {e}")
        return None
    return np.array(all_frames, dtype='float32')

def save_wav_to_buffer(audio_data, samplerate=16000):
    """Convert numpy array to WAV bytes"""
    audio_data = (audio_data * 32767).astype(np.int16)
    with BytesIO() as buf:
        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(samplerate)
            wf.writeframes(audio_data.tobytes())
        return buf.getvalue()

def transcribe_with_deepgram_live(audio_data, samplerate=16000):
    """Transcribe live audio using Deepgram"""
    if not DEEPGRAM_API_KEY:
        print("❌ DEEPGRAM_API_KEY not set.")
        return None
    try:
        from deepgram import Deepgram
        dg = Deepgram(DEEPGRAM_API_KEY)
        buffer = save_wav_to_buffer(audio_data, samplerate)
        source = {'buffer': buffer, 'mimetype': 'audio/wav'}
        options = {'punctuate': True, 'language': 'en', 'model': 'nova-2'}
        res = dg.transcription.sync_prerecorded(source, options)
        transcript = res['results']['channels'][0]['alternatives'][0]['transcript']
        print(f"🧠 You said: {transcript}")
        return transcript.strip()
    except Exception as e:
        print(f"❌ Transcription failed: {e}")
        return None

import threading

def speak_text(text):
    """Non-blocking TTS playback using threading to avoid Streamlit freeze"""
    def play_in_thread():
        try:
            print("🔊 Generating speech response...")
            tts = gTTS(text=text, lang='en', slow=False)
            mp3_fp = BytesIO()
            tts.write_to_fp(mp3_fp)
            mp3_fp.seek(0)
            sound = AudioSegment.from_file(mp3_fp, format="mp3")
            samples = np.array(sound.get_array_of_samples())
            if sound.channels == 2:
                samples = samples.reshape(-1, 2)
            # Play in background thread
            sd.play(samples, sound.frame_rate)
            sd.wait()  # This blocks, but only in the thread
            print("✅ Response spoken.")
        except Exception as e:
            print(f"❌ TTS failed: {e}")

    # Start playback in a daemon thread
    thread = threading.Thread(target=play_in_thread, daemon=True)
    thread.start()

# =============================
# 12. Main Execution with Voice & LLM Switching
# =============================
if __name__ == "__main__":
    DOCUMENT_FOLDER = "knowledge_base"
    show_supported_formats()
    analyze_folder_contents(DOCUMENT_FOLDER)

    try:
        print(f"\n📂 Loading documents from: {DOCUMENT_FOLDER}")
        chunks = load_documents(DOCUMENT_FOLDER)
        if not chunks:
            print("⚠️ No text extracted. Exiting.")
            exit()
    except Exception as e:
        print(f"❌ Error loading documents: {str(e)}")
        exit()

    print("\n🧠 Loading embedding model: 'intfloat/e5-large-v2'...")
    embedder = SentenceTransformer("intfloat/e5-large-v2")

    print("\n🔧 Creating or loading FAISS index...")
    index, chunks = create_faiss_index(chunks, embedder)

    # Optional: View chunks
    if input("\n📊 Print all chunks? (y/n): ").strip().lower() == "y":
        for i, chunk in enumerate(chunks):
            print(f"\n--- Chunk {i+1} ---\n{chunk}")

    # =============================
    # 🎙️ Interactive Voice + Text Loop with LLM Switching
    # =============================
    print("\n🚀 RAG System is Ready!")
    print("🎤 Say 'voice' for voice input, or type your question.")
    print("⌨️  Type 'exit' to quit.")
    print("💡 Type 'llm' to switch between 'groq' and 'gemini'.")

    llm_provider = "groq"  # default

    while True:
        user_input = input(f"\n❓ Enter 'voice' for voice input, 'llm' to switch ({llm_provider}), or type text (or 'exit'): ").strip().lower()

        if user_input in ["exit", "quit", "bye"]:
            print("👋 Goodbye!")
            break

        if user_input == "llm":
            if GEMINI_API_KEY:
                llm_provider = "gemini" if llm_provider == "groq" else "groq"
                print(f"🔁 Switched to {llm_provider.upper()}")
            else:
                print("❌ Gemini not available (missing API key). Staying on Groq.")
            continue

        question = None
        if user_input == "voice":
            audio_data = record_until_silence()
            if audio_data is None or len(audio_data) == 0:
                print("⚠️ No audio recorded.")
                continue
            question = transcribe_with_deepgram_live(audio_data)
        else:
            question = user_input

        if not question:
            print("⚠️ Empty query.")
            continue

        # Run RAG with selected LLM provider
        answer, context = rag_query(
            question=question,
            groq_client=groq_client,
            faiss_index=index,
            chunks=chunks,
            embedder=embedder,
            model_name="llama3-70b-8192",
            llm_provider=llm_provider
        )

        print("\n💬 Answer:")
        print(answer)

        # Speak answer
        if "❌" not in answer and "I don't know" not in answer:
            speak_text(answer)
        else:
            fallback = "Sorry, I couldn't find an answer."
            print(f"🔊 {fallback}")
            speak_text(fallback)