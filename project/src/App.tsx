import { useState } from 'react';
import axios from 'axios';
import Header from './components/Header';
import SearchInterface from './components/SearchInterface';
import ChatInterface from './components/ChatInterface';
import SettingsModal from './components/SettingsModal';
import { Message } from './types';

// API base URL - change this to match your FastAPI server
const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');
  const [selectedModel, setSelectedModel] = useState<'gemini' | 'groq'>('groq');

  const handleSearch = async (question: string) => {
    if (!question.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: question,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Call the FastAPI backend
      const response = await axios.post(`${API_BASE_URL}/api/query`, {
        question,
        llm_provider: selectedModel
      });

      // Convert the response to a Message object
      const aiMessage: Message = {
        id: response.data.id,
        type: 'assistant',
        content: response.data.content,
        timestamp: new Date(response.data.timestamp),
        sources: response.data.sources,
        relatedQuestions: response.data.relatedQuestions
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error querying RAG system:', error);
      
      // Add error message
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: 'Sorry, there was an error processing your request. Please try again later.',
        timestamp: new Date(),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  const handleOpenSettings = () => {
    setShowSettings(true);
  };

  const handleCloseSettings = () => {
    setShowSettings(false);
  };

  return (
    <div className={`min-h-screen transition-colors ${
      theme === 'dark' 
        ? 'bg-slate-950 text-white' 
        : 'bg-white text-slate-900'
    }`}>
      <Header 
        onClearChat={clearChat} 
        onOpenSettings={handleOpenSettings}
        theme={theme}
      />
      
      <main className="container mx-auto px-4 py-8 max-w-4xl">
        {messages.length === 0 ? (
          <SearchInterface 
            onSearch={handleSearch} 
            isLoading={isLoading} 
            theme={theme}
          />
        ) : (
          <ChatInterface 
            messages={messages} 
            onSearch={handleSearch} 
            isLoading={isLoading}
            setIsLoading={setIsLoading}
            setMessages={setMessages}
            theme={theme}
          />
        )}
      </main>

      <SettingsModal
        isOpen={showSettings}
        onClose={handleCloseSettings}
        theme={theme}
        onThemeChange={setTheme}
        model={selectedModel}
        onModelChange={setSelectedModel}
      />
    </div>
  );
}

export default App;