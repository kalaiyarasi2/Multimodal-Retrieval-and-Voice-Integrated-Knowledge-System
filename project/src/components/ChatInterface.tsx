import React, { useState, useRef, useEffect } from 'react';
import {
  Mic,
  ArrowRight,
  Paperclip
} from 'lucide-react';
import { Message } from '../types';
import MessageComponent from './MessageComponent';
import axios from 'axios';

interface ChatInterfaceProps {
  messages: Message[];
  onSearch: (question: string) => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void; // pass from parent
  setMessages: (messages: Message[] | ((prev: Message[]) => Message[])) => void; // add this
  theme: 'dark' | 'light';
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  onSearch,
  isLoading,
  setIsLoading,
  setMessages,
  theme
}) => {
  const [query, setQuery] = useState('');
  const [isRecording, setIsRecording] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch(query);
      setQuery('');
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await transcribeAudio(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error accessing microphone:', error);
      alert('Error accessing microphone. Please make sure you have granted microphone permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const transcribeAudio = async (audioBlob: Blob) => {
    try {
      const reader = new FileReader();
      reader.readAsDataURL(audioBlob);
      reader.onloadend = async () => {
        const base64data = reader.result as string;
        const base64Audio = base64data.split(',')[1];

        const response = await axios.post('http://localhost:8000/api/transcribe', {
          audio_data: base64Audio
        });

        setQuery(response.data.transcript);
      };
    } catch (error: any) {
      console.error('Error transcribing audio:', error);
      
      // Show more specific error message
      let errorMessage = 'Error transcribing audio. Please try again.';
      
      if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      alert(`Voice transcription failed: ${errorMessage}`);
      
      // Add error message to chat
      const errorMsg: Message = {
        id: Date.now().toString(),
        type: 'assistant',
        content: `❌ Voice transcription failed: ${errorMessage}`,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMsg]);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    const file = files[0];
    const formData = new FormData();
    formData.append('file', file);

    try {
      setIsLoading(true);
      
      // Upload file
      const uploadResponse = await axios.post('http://localhost:8000/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      console.log('File uploaded:', uploadResponse.data);
      
      // Reload RAG system to include new file
      try {
        await axios.post('http://localhost:8000/api/reload');
        console.log('RAG system reloaded');
      } catch (reloadError) {
        console.warn('Failed to reload RAG system:', reloadError);
      }
      
      // Set query to ask about the uploaded file
      setQuery(`Tell me about the uploaded file: ${file.name}`);
      
      // Show success message
      alert(`File "${file.name}" uploaded successfully! You can now ask questions about it.`);
      
      // Add success message to chat
      const successMessage: Message = {
        id: Date.now().toString(),
        type: 'assistant',
        content: `✅ File "${file.name}" uploaded successfully! The system is now processing it. You can ask questions about this file.`,
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, successMessage]);
      
    } catch (error: any) {
      console.error('Error uploading file:', error);
      
      // Show more specific error message
      const errorMessage = error.response?.data?.detail || error.message || 'Unknown error occurred';
      alert(`Error uploading file: ${errorMessage}`);
    } finally {
      setIsLoading(false);
      // Clear the file input
      event.target.value = '';
    }
  };

  return (
    <div className="chat-interface flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4">
        {messages.map((message, idx) => (
          <MessageComponent
            key={idx}
            message={message}
            theme={theme} // ✅ Pass theme prop
          />
        ))}
        {isLoading && (
          <div className="text-center text-sm text-gray-500 my-2">
            AI Assistant is thinking...
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <form
        onSubmit={handleSubmit}
        className="flex items-center gap-2 border-t p-3"
      >
        <button
          type="button"
          onClick={() =>
            isRecording ? stopRecording() : startRecording()
          }
          className={`p-2 rounded-full ${isRecording ? 'bg-red-500' : ''}`}
          title={isRecording ? 'Stop Recording' : 'Start Recording'}
        >
          <Mic />
        </button>

        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask a follow-up question..."
          className={`flex-1 px-3 py-2 rounded-lg border focus:outline-none focus:ring focus:ring-blue-500 ${
            theme === 'dark'
              ? 'bg-slate-900 border-slate-700 text-white placeholder-slate-500'
              : 'bg-white border-slate-300 text-slate-900 placeholder-slate-400'
          }`}
          disabled={isLoading}
        />

        <button
          type="button"
          onClick={() => fileInputRef.current?.click()}
          className={`p-2 ${isLoading ? 'opacity-50 cursor-not-allowed' : 'hover:bg-gray-100 dark:hover:bg-gray-700'}`}
          disabled={isLoading}
          title="Upload file (PDF, DOCX, TXT, Images, Audio, Video)"
        >
          <Paperclip />
        </button>
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: 'none' }}
          onChange={handleFileUpload}
          accept=".pdf,.docx,.txt,.jpg,.jpeg,.png,.gif,.mp3,.wav,.m4a,.mp4,.avi,.mov"
          title="Supported files: PDF, DOCX, TXT, Images (JPG, PNG, GIF), Audio (MP3, WAV, M4A), Video (MP4, AVI, MOV)"
        />

        <button
          type="submit"
          className="p-2 bg-blue-500 text-white rounded-full"
          disabled={isLoading}
        >
          <ArrowRight />
        </button>
      </form>
    </div>
  );
};

export default ChatInterface;
