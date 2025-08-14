export interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: Source[];
  relatedQuestions?: string[];
}

export interface Source {
  title: string;
  url: string;
  snippet: string;
  filename: string;
}