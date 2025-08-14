import React from 'react';
import { Search, Settings, Trash2 } from 'lucide-react';

interface HeaderProps {
  onClearChat: () => void;
  onOpenSettings: () => void;
  theme: 'dark' | 'light';
}

const Header: React.FC<HeaderProps> = ({ onClearChat, onOpenSettings, theme }) => {
  return (
    <header className={`border-b backdrop-blur-sm sticky top-0 z-50 ${
      theme === 'dark'
        ? 'border-slate-800 bg-slate-950/80'
        : 'border-slate-200 bg-white/80'
    }`}>
      <div className="container mx-auto px-4 py-3 max-w-6xl">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <Search size={20} className="text-white" />
            </div>
            <span className="text-xl font-semibold bg-gradient-to-r from-white to-slate-300 bg-clip-text text-transparent">
              Multi-Modal RAG Integrated with voice
            </span>
          </div>

          {/* Actions */}
          <div className="flex items-center space-x-3">
            <button 
              onClick={onClearChat}
              className={`p-2 transition-colors rounded-lg ${
                theme === 'dark'
                  ? 'text-slate-400 hover:text-white hover:bg-slate-800'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }`}
              title="Clear conversation"
            >
              <Trash2 size={20} />
            </button>
            <button 
              onClick={onOpenSettings}
              className={`p-2 transition-colors rounded-lg ${
                theme === 'dark'
                  ? 'text-slate-400 hover:text-white hover:bg-slate-800'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
              }`}
            >
              <Settings size={20} />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;