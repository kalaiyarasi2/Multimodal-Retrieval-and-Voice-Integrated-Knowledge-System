import React from 'react';
import { X, Moon, Sun, Zap, Brain } from 'lucide-react';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  theme: 'dark' | 'light';
  onThemeChange: (theme: 'dark' | 'light') => void;
  model: 'gemini' | 'groq';
  onModelChange: (model: 'gemini' | 'groq') => void;
}

const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose,
  theme,
  onThemeChange,
  model,
  onModelChange,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-2xl w-full max-w-md shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-700">
          <h2 className="text-xl font-semibold text-white">Settings</h2>
          <button
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-slate-800"
          >
            <X size={20} />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Theme Selection */}
          <div>
            <h3 className="text-sm font-medium text-slate-300 mb-3">Appearance</h3>
            <div className="grid grid-cols-2 gap-3">
              <button
                onClick={() => onThemeChange('dark')}
                className={`flex items-center space-x-3 p-3 rounded-lg border transition-all ${
                  theme === 'dark'
                    ? 'border-blue-500 bg-blue-500/10 text-blue-400'
                    : 'border-slate-600 bg-slate-800/50 text-slate-300 hover:border-slate-500'
                }`}
              >
                <Moon size={20} />
                <span className="font-medium">Dark</span>
              </button>
              <button
                onClick={() => onThemeChange('light')}
                className={`flex items-center space-x-3 p-3 rounded-lg border transition-all ${
                  theme === 'light'
                    ? 'border-blue-500 bg-blue-500/10 text-blue-400'
                    : 'border-slate-600 bg-slate-800/50 text-slate-300 hover:border-slate-500'
                }`}
              >
                <Sun size={20} />
                <span className="font-medium">Light</span>
              </button>
            </div>
          </div>

          {/* Model Selection */}
          <div>
            <h3 className="text-sm font-medium text-slate-300 mb-3">AI Model</h3>
            <div className="space-y-3">
              <button
                onClick={() => onModelChange('gemini')}
                className={`w-full flex items-center justify-between p-4 rounded-lg border transition-all ${
                  model === 'gemini'
                    ? 'border-blue-500 bg-blue-500/10'
                    : 'border-slate-600 bg-slate-800/50 hover:border-slate-500'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg flex items-center justify-center">
                    <Brain size={16} className="text-white" />
                  </div>
                  <div className="text-left">
                    <div className={`font-medium ${model === 'gemini' ? 'text-blue-400' : 'text-white'}`}>
                      Gemini
                    </div>
                    <div className="text-xs text-slate-400">Google's advanced AI</div>
                  </div>
                </div>
                {model === 'gemini' && (
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                )}
              </button>

              <button
                onClick={() => onModelChange('groq')}
                className={`w-full flex items-center justify-between p-4 rounded-lg border transition-all ${
                  model === 'groq'
                    ? 'border-blue-500 bg-blue-500/10'
                    : 'border-slate-600 bg-slate-800/50 hover:border-slate-500'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-gradient-to-br from-orange-500 to-red-500 rounded-lg flex items-center justify-center">
                    <Zap size={16} className="text-white" />
                  </div>
                  <div className="text-left">
                    <div className={`font-medium ${model === 'groq' ? 'text-blue-400' : 'text-white'}`}>
                      Groq
                    </div>
                    <div className="text-xs text-slate-400">Lightning-fast inference</div>
                  </div>
                </div>
                {model === 'groq' && (
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-slate-700">
          <button
            onClick={onClose}
            className="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-3 px-4 rounded-lg transition-colors"
          >
            Save Changes
          </button>
        </div>
      </div>
    </div>
  );
};

export default SettingsModal;