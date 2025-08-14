import React, { useState } from 'react';
import { User, Bot, Copy, ThumbsUp, ThumbsDown, ExternalLink, Volume2 } from 'lucide-react';
import { Message } from '../types';

interface MessageComponentProps {
  message: Message;
  theme: 'dark' | 'light';
}

const MessageComponent: React.FC<MessageComponentProps> = ({ message, theme }) => {
  const isUser = message.type === 'user';
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [downloadingFiles, setDownloadingFiles] = useState<Set<string>>(new Set());

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
  };

  const handleRelatedQuestion = (question: string) => {
    // This would trigger a new search with the related question
    console.log('Related question clicked:', question);
  };

  const handleSourceClick = async (filename: string) => {
    // Prevent multiple downloads of the same file
    if (downloadingFiles.has(filename)) return;
    
    setDownloadingFiles(prev => new Set(prev).add(filename));
    
    try {
      // Create a download link for the source file
      const response = await fetch(`/api/source/${encodeURIComponent(filename)}`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch file: ${response.statusText}`);
      }
      
      // Get the file blob
      const blob = await response.blob();
      
      // Create a download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      
      // Trigger download
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error downloading source file:', error);
      alert(`Failed to download ${filename}. Please try again.`);
    } finally {
      setDownloadingFiles(prev => {
        const newSet = new Set(prev);
        newSet.delete(filename);
        return newSet;
      });
    }
  };

  const handleSpeak = async () => {
    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    setIsSpeaking(true);

    try {
      // Use the Web Speech API for client-side TTS
      const utterance = new SpeechSynthesisUtterance(message.content);
      
      utterance.onend = () => {
        setIsSpeaking(false);
      };
      
      utterance.onerror = () => {
        setIsSpeaking(false);
      };
      
      window.speechSynthesis.speak(utterance);
    } catch (error) {
      console.error('Error with speech synthesis:', error);
      setIsSpeaking(false);
    }
  };

  return (
    <div className="flex items-start space-x-4">
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser 
          ? theme === 'dark' ? 'bg-slate-700' : 'bg-slate-300'
          : 'bg-gradient-to-br from-blue-500 to-purple-600'
      }`}>
        {isUser ? (
          <User size={16} className={theme === 'dark' ? 'text-slate-300' : 'text-slate-600'} />
        ) : (
          <Bot size={16} className="text-white" />
        )}
      </div>

      {/* Message content */}
      <div className="flex-1">
        <div className="flex items-center space-x-2 mb-2">
          <span className={`font-medium ${
            theme === 'dark' ? 'text-slate-300' : 'text-slate-700'
          }`}>
            {isUser ? 'You' : 'AI Assistant'}
          </span>
          <span className={`text-xs ${
            theme === 'dark' ? 'text-slate-500' : 'text-slate-400'
          }`}>
            {message.timestamp.toLocaleTimeString()}
          </span>
        </div>

        <div className={`rounded-2xl p-4 ${
          isUser 
            ? theme === 'dark' 
              ? 'bg-slate-800 border border-slate-700' 
              : 'bg-slate-100 border border-slate-200'
            : theme === 'dark'
              ? 'bg-slate-900/50 border border-slate-800'
              : 'bg-slate-50 border border-slate-200'
        }`}>
          <p className={`leading-relaxed whitespace-pre-wrap ${
            theme === 'dark' ? 'text-slate-200' : 'text-slate-800'
          }`}>
            {message.content}
          </p>

          {/* Sources */}
          {!isUser && message.sources && (
            <div className={`mt-4 border-t pt-4 ${
              theme === 'dark' ? 'border-slate-700' : 'border-slate-300'
            }`}>
              {message.sources.length > 0 ? (
                <>
                  <h4 className={`text-sm font-medium mb-2 ${
                    theme === 'dark' ? 'text-slate-400' : 'text-slate-600'
                  }`}>
                    Sources ({message.sources.length})
                  </h4>
                  <div className="space-y-2">
                    {message.sources.map((source, index) => (
                      <div key={index} className={`rounded-lg p-3 border hover:border-blue-400 transition-colors ${
                        downloadingFiles.has(source.filename) 
                          ? 'cursor-not-allowed opacity-50' 
                          : 'cursor-pointer'
                      } ${
                        theme === 'dark'
                          ? 'bg-slate-800/50 border-slate-700 hover:bg-slate-800'
                          : 'bg-slate-100 border-slate-200 hover:bg-slate-50'
                      }`} onClick={() => !downloadingFiles.has(source.filename) && handleSourceClick(source.filename)}>
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex flex-col">
                            <span className="text-sm font-medium text-blue-400">{source.title}</span>
                            <span className={`text-xs ${
                              theme === 'dark' ? 'text-slate-500' : 'text-slate-600'
                            }`} title={`Source file: ${source.filename}`}>
                              📄 {source.filename}
                            </span>
                          </div>
                          <button 
                            onClick={(e) => {
                              e.stopPropagation();
                              handleSourceClick(source.filename);
                            }}
                            disabled={downloadingFiles.has(source.filename)}
                            className={`transition-colors ${
                              downloadingFiles.has(source.filename)
                                ? 'text-blue-500 animate-pulse'
                                : theme === 'dark'
                                  ? 'text-slate-400 hover:text-white'
                                  : 'text-slate-500 hover:text-slate-700'
                              }`}
                            title={downloadingFiles.has(source.filename) ? "Downloading..." : "Download source file"}
                          >
                            {downloadingFiles.has(source.filename) ? (
                              <svg className="animate-spin h-3.5 w-3.5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
                              </svg>
                            ) : (
                              <ExternalLink size={14} />
                            )}
                          </button>
                        </div>
                        <p className={`text-xs line-clamp-2 ${
                          theme === 'dark' ? 'text-slate-500' : 'text-slate-600'
                        }`}>{source.snippet}</p>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <h4 className={`text-sm font-medium mb-2 ${
                  theme === 'dark' ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  No sources found
                </h4>
              )}
            </div>
          )}

          {/* Related questions */}
          {!isUser && message.relatedQuestions && message.relatedQuestions.length > 0 && (
            <div className={`mt-4 border-t pt-4 ${
              theme === 'dark' ? 'border-slate-700' : 'border-slate-300'
            }`}>
              <h4 className={`text-sm font-medium mb-2 ${
                theme === 'dark' ? 'text-slate-400' : 'text-slate-600'
              }`}>Related</h4>
              <div className="space-y-2">
                {message.relatedQuestions.map((question, index) => (
                  <button
                    key={index}
                    onClick={() => handleRelatedQuestion(question)}
                    className={`block text-left text-sm hover:text-blue-400 transition-colors border rounded-lg p-2 w-full ${
                      theme === 'dark'
                        ? 'text-slate-300 border-slate-700 hover:border-slate-600'
                        : 'text-slate-700 border-slate-300 hover:border-slate-400'
                    }`}
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Actions */}
        {!isUser && (
          <div className="flex items-center space-x-2 mt-2">
            <button
              onClick={handleCopy}
              className={`p-1.5 transition-colors rounded ${
                theme === 'dark'
                  ? 'text-slate-400 hover:text-white'
                  : 'text-slate-500 hover:text-slate-700'
              }`}
              title="Copy response"
            >
              <Copy size={14} />
            </button>
            <button 
              onClick={handleSpeak}
              className={`p-1.5 transition-colors rounded ${
                isSpeaking
                  ? 'text-blue-500'
                  : theme === 'dark'
                    ? 'text-slate-400 hover:text-white'
                    : 'text-slate-500 hover:text-slate-700'
              }`}
              title={isSpeaking ? "Stop speaking" : "Listen to response"}
            >
              <Volume2 size={14} />
            </button>
            <button className={`p-1.5 hover:text-green-400 transition-colors rounded ${
              theme === 'dark' ? 'text-slate-400' : 'text-slate-500'
            }`}>
              <ThumbsUp size={14} />
            </button>
            <button className={`p-1.5 hover:text-red-400 transition-colors rounded ${
              theme === 'dark' ? 'text-slate-400' : 'text-slate-500'
            }`}>
              <ThumbsDown size={14} />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default MessageComponent;