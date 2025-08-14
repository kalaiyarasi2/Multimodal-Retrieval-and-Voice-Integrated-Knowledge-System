import React, { useState, useEffect } from 'react';
import SpeechRecognition, { useSpeechRecognition } from 'react-speech-recognition';
import { Search, Mic, Paperclip, Upload } from 'lucide-react';

interface SearchInterfaceProps {
  onSearch: (question: string) => void;
  isLoading: boolean;
  theme: 'dark' | 'light';
}

const SearchInterface: React.FC<SearchInterfaceProps> = ({
  onSearch,
  isLoading,
  theme,
}) => {
  const { transcript, listening, resetTranscript } = useSpeechRecognition();
  const [query, setQuery] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string>('');

  useEffect(() => {
    if (listening && !isUploading) {
      setQuery(transcript);
    }
  }, [transcript, listening, isUploading]);

  const handleMicClick = () => {
    if (isUploading) return; // Disable mic during upload
    
    if (listening) {
      SpeechRecognition.stopListening();
    } else {
      resetTranscript();
      SpeechRecognition.startListening({ continuous: true, language: 'en-US' });
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() !== '' && !isUploading) {
      onSearch(query.trim());
      resetTranscript();
      setQuery('');
    }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setUploadStatus(`Uploading ${file.name}...`);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      });

      if (res.ok) {
        setUploadStatus('Processing file...');
        console.log('File uploaded successfully');
        
        // Reload the knowledge base
        const reloadRes = await fetch('/api/reload', { method: 'POST' });
        if (reloadRes.ok) {
          setUploadStatus('File processed successfully!');
          setTimeout(() => setUploadStatus(''), 3000); // Clear status after 3 seconds
        } else {
          setUploadStatus('Error processing file');
          setTimeout(() => setUploadStatus(''), 3000);
        }
      } else {
        setUploadStatus('Upload failed');
        setTimeout(() => setUploadStatus(''), 3000);
        console.error('Upload failed');
      }
    } catch (err) {
      setUploadStatus('Error uploading file');
      setTimeout(() => setUploadStatus(''), 3000);
      console.error('Error uploading file', err);
    } finally {
      setIsUploading(false);
      // Reset input to allow same file upload again
      e.target.value = '';
    }
  };

  const inputBgClass = theme === 'dark' ? 'bg-gray-700 text-white' : 'bg-white text-black';
  const inputBorderClass = theme === 'dark' ? 'border-gray-600' : 'border-gray-300';
  const iconColorClass = theme === 'dark' ? 'text-gray-300 hover:text-white' : 'text-gray-600 hover:text-black';
  const disabledIconColorClass = theme === 'dark' ? 'text-gray-500' : 'text-gray-400';

  // Disable interface during upload or loading
  const isInterfaceDisabled = isLoading || isUploading;

  return (
    <div className="w-full max-w-3xl mx-auto p-4">
      <h1 className="text-2xl font-semibold mb-2 text-center">
        Where knowledge meets intelligence
      </h1>
      <p className="text-center mb-6 text-gray-500">
        Ask AI questions about your documents, images, audio, and videos.
      </p>

      {/* Upload Status Message */}
      {uploadStatus && (
        <div className={`mb-4 p-3 rounded-md text-center text-sm ${
          uploadStatus.includes('Error') || uploadStatus.includes('failed') 
            ? 'bg-red-100 text-red-700 border border-red-200' 
            : uploadStatus.includes('successfully')
            ? 'bg-green-100 text-green-700 border border-green-200'
            : 'bg-blue-100 text-blue-700 border border-blue-200'
        }`}>
          {uploadStatus}
        </div>
      )}

      <form onSubmit={handleSearchSubmit} className="relative flex items-center">
        <button
          type="button"
          onClick={() => document.getElementById('fileInput')?.click()}
          className={`absolute left-3 top-1/2 transform -translate-y-1/2 ${
            isInterfaceDisabled ? disabledIconColorClass : iconColorClass
          } focus:outline-none`}
          aria-label="Attach file"
          disabled={isInterfaceDisabled}
        >
          {isUploading ? (
            <Upload className="w-5 h-5 animate-pulse" />
          ) : (
            <Paperclip className="w-5 h-5" />
          )}
        </button>
        <input
          id="fileInput"
          type="file"
          className="hidden"
          onChange={handleFileChange}
          disabled={isInterfaceDisabled}
        />

        <input
          type="text"
          value={query}
          onChange={(e) => !isInterfaceDisabled && setQuery(e.target.value)}
          disabled={isInterfaceDisabled}
          placeholder={isUploading ? "Uploading file..." : "Ask a question..."}
          className={`w-full pl-10 pr-24 py-3 rounded-md border ${inputBgClass} ${inputBorderClass} focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
            isInterfaceDisabled ? 'opacity-50 cursor-not-allowed' : ''
          }`}
          aria-label="Search query input"
        />

        <button
          type="button"
          onClick={handleMicClick}
          disabled={isInterfaceDisabled}
          className={`absolute right-12 top-1/2 transform -translate-y-1/2 ${
            isInterfaceDisabled ? disabledIconColorClass : iconColorClass
          } focus:outline-none`}
          aria-label={listening ? 'Stop recording' : 'Start recording'}
          title={listening ? 'Stop recording' : 'Start recording'}
        >
          <Mic className={`w-5 h-5 ${listening ? 'text-red-500 animate-pulse' : ''}`} />
        </button>

        <button
          type="submit"
          disabled={isInterfaceDisabled}
          className="absolute right-3 top-1/2 transform -translate-y-1/2 text-white py-1 px-2 rounded-md focus:outline-none disabled:opacity-50"
          aria-label="Submit search"
        >
          {isLoading || isUploading ? (
            <svg
              className="animate-spin h-5 w-5 mx-auto text-white"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8v8z"
              ></path>
            </svg>
          ) : (
            <Search className="w-5 h-5" />
          )}
        </button>
      </form>
    </div>
  );
};

export default SearchInterface;
