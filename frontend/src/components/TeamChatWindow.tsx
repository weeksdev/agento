import { useState, useEffect, useRef } from 'react';
import { Send, Users } from 'lucide-react';

interface TeamMessage {
  id: string;
  content: string;
  sender: {
    type: 'user' | 'agent';
    name: string;
    id: string;
    model?: string;
  };
  created_at: string;
}

interface Participant {
  id: string;
  name?: string;
  username?: string;
  model?: string;
  type: 'user' | 'agent';
}

interface TeamChatWindowProps {
  conversationId: string;
  conversationTitle: string;
  messages: TeamMessage[];
  participants: {
    user: Participant | null;
    agents: Participant[];
  };
  onSendMessage: (content: string) => void;
  isSending?: boolean;
}

export const TeamChatWindow = ({
  conversationId,
  conversationTitle,
  messages,
  participants,
  onSendMessage,
  isSending = false,
}: TeamChatWindowProps) => {
  const [inputValue, setInputValue] = useState('');
  const [showParticipants, setShowParticipants] = useState(false);
  const [showMentionSuggestions, setShowMentionSuggestions] = useState(false);
  const [mentionQuery, setMentionQuery] = useState('');
  const [mentionStartPos, setMentionStartPos] = useState(-1);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Handle @mention detection
  const handleInputChange = (value: string) => {
    setInputValue(value);

    // Detect @ mentions
    const cursorPos = inputRef.current?.selectionStart || 0;
    const textBeforeCursor = value.substring(0, cursorPos);
    const lastAtIndex = textBeforeCursor.lastIndexOf('@');

    if (lastAtIndex !== -1) {
      const textAfterAt = textBeforeCursor.substring(lastAtIndex + 1);
      
      // Check if we're still in the mention (no spaces)
      if (!textAfterAt.includes(' ')) {
        setMentionQuery(textAfterAt.toLowerCase());
        setMentionStartPos(lastAtIndex);
        setShowMentionSuggestions(true);
        return;
      }
    }

    setShowMentionSuggestions(false);
  };

  // Get filtered agent suggestions
  const getMentionSuggestions = () => {
    const allMentionable = [
      { name: participants.user?.username || 'user', type: 'user' as const },
      ...participants.agents.map(a => ({ name: a.name || '', type: 'agent' as const, model: a.model }))
    ];

    return allMentionable.filter(item => 
      item.name.toLowerCase().includes(mentionQuery)
    );
  };

  // Insert mention into text
  const insertMention = (name: string) => {
    const before = inputValue.substring(0, mentionStartPos);
    const after = inputValue.substring(inputRef.current?.selectionStart || 0);
    const newValue = `${before}@${name} ${after}`;
    
    setInputValue(newValue);
    setShowMentionSuggestions(false);
    
    // Focus input and move cursor
    setTimeout(() => {
      inputRef.current?.focus();
      const newCursorPos = before.length + name.length + 2;
      inputRef.current?.setSelectionRange(newCursorPos, newCursorPos);
    }, 0);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim() && !isSending) {
      onSendMessage(inputValue.trim());
      setInputValue('');
      setShowMentionSuggestions(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
    
    // Close suggestions on Escape
    if (e.key === 'Escape') {
      setShowMentionSuggestions(false);
    }
  };

  const formatMessageContent = (content: string) => {
    // Highlight @mentions
    const parts = content.split(/(@\w+)/g);
    return parts.map((part, i) => {
      if (part.startsWith('@')) {
        return (
          <span key={i} className="text-primary-400 font-medium">
            {part}
          </span>
        );
      }
      return <span key={i}>{part}</span>;
    });
  };

  const getAgentColor = (senderId: string) => {
    // Generate consistent color based on ID
    const colors = [
      'bg-blue-600',
      'bg-green-600',
      'bg-purple-600',
      'bg-pink-600',
      'bg-yellow-600',
      'bg-indigo-600',
    ];
    const hash = senderId.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    return colors[hash % colors.length];
  };

  const suggestions = showMentionSuggestions ? getMentionSuggestions() : [];

  return (
    <div className="flex flex-col h-full bg-gray-900">
      {/* Header */}
      <div className="border-b border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-white">{conversationTitle}</h2>
            <p className="text-sm text-gray-400 mt-1">
              Team Chat • {participants.agents.length} agent{participants.agents.length !== 1 ? 's' : ''}
            </p>
          </div>
          <button
            onClick={() => setShowParticipants(!showParticipants)}
            className="flex items-center gap-2 px-3 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
          >
            <Users className="w-5 h-5 text-gray-400" />
            <span className="text-sm text-gray-300">
              {showParticipants ? 'Hide' : 'Show'} Team
            </span>
          </button>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Messages Area */}
        <div className="flex-1 flex flex-col">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.length === 0 ? (
              <div className="text-center text-gray-400 mt-8">
                <Users className="w-16 h-16 mx-auto mb-4 text-gray-600" />
                <p className="text-lg font-medium">Welcome to your Team Chat!</p>
                <p className="text-sm mt-2">
                  Use @mentions to talk to specific agents
                </p>
                <div className="mt-4 text-sm text-gray-500">
                  Example: "@CodeLlama can you help me with this function?"
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-3 ${
                    message.sender.type === 'user' ? 'justify-end' : 'justify-start'
                  }`}
                >
                  {message.sender.type === 'agent' && (
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center text-white font-bold text-sm flex-shrink-0 ${getAgentColor(message.sender.id)}`}
                    >
                      {message.sender.name[0]}
                    </div>
                  )}
                  <div
                    className={`max-w-[70%] rounded-lg px-4 py-3 ${
                      message.sender.type === 'user'
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-800 text-gray-100'
                    }`}
                  >
                    {message.sender.type === 'agent' && (
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-sm">
                          @{message.sender.name}
                        </span>
                        {message.sender.model && (
                          <span className="text-xs text-gray-500">
                            ({message.sender.model})
                          </span>
                        )}
                      </div>
                    )}
                    <div className="whitespace-pre-wrap break-words">
                      {formatMessageContent(message.content)}
                    </div>
                    <div className="text-xs opacity-70 mt-2">
                      {new Date(message.created_at).toLocaleTimeString()}
                    </div>
                  </div>
                  {message.sender.type === 'user' && (
                    <div className="w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white font-bold text-sm flex-shrink-0">
                      {message.sender.name[0].toUpperCase()}
                    </div>
                  )}
                </div>
              ))
            )}
            {isSending && (
              <div className="flex gap-3 justify-start">
                <div className="w-8 h-8 rounded-full bg-gray-600 flex items-center justify-center">
                  <div className="animate-pulse text-white">...</div>
                </div>
                <div className="bg-gray-800 rounded-lg px-4 py-3">
                  <div className="text-gray-400 text-sm">Agent is thinking...</div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t border-gray-700 p-4 relative">
            {/* Mention Suggestions */}
            {showMentionSuggestions && suggestions.length > 0 && (
              <div className="absolute bottom-full left-4 right-4 mb-2 bg-gray-800 border border-gray-700 rounded-lg shadow-lg overflow-hidden max-h-48 overflow-y-auto">
                {suggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => insertMention(suggestion.name)}
                    className="w-full px-4 py-2 text-left hover:bg-gray-700 transition-colors"
                  >
                    <div className="font-medium text-white">@{suggestion.name}</div>
                    {suggestion.type === 'agent' && suggestion.model && (
                      <div className="text-xs text-gray-400">{suggestion.model}</div>
                    )}
                  </button>
                ))}
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex gap-3">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={(e) => handleInputChange(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type @ to mention an agent..."
                rows={1}
                className="flex-1 bg-gray-800 text-white rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none max-h-32 overflow-y-auto"
                disabled={isSending}
              />
              <button
                type="submit"
                disabled={!inputValue.trim() || isSending}
                className="bg-primary-600 hover:bg-primary-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white rounded-lg px-4 py-3 transition-colors"
              >
                <Send className="w-5 h-5" />
              </button>
            </form>
            <div className="text-xs text-gray-500 mt-2">
              Use @AgentName to mention agents • Shift+Enter for new line
            </div>
          </div>
        </div>

        {/* Participants Sidebar */}
        {showParticipants && (
          <div className="w-64 border-l border-gray-700 bg-gray-850 p-4">
            <h3 className="text-lg font-semibold text-white mb-4">Team Members</h3>
            
            {participants.user && (
              <div className="mb-4">
                <div className="text-xs font-semibold text-gray-400 mb-2">USER</div>
                <div className="flex items-center gap-2 p-2 bg-gray-800 rounded-lg">
                  <div className="w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white font-bold text-sm">
                    {participants.user.username?.[0].toUpperCase() || 'U'}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="text-white text-sm truncate">
                      @{participants.user.username || 'user'}
                    </div>
                  </div>
                </div>
              </div>
            )}

            <div>
              <div className="text-xs font-semibold text-gray-400 mb-2">
                AGENTS ({participants.agents.length})
              </div>
              <div className="space-y-2">
                {participants.agents.map((agent) => (
                  <div
                    key={agent.id}
                    className="flex items-start gap-2 p-2 bg-gray-800 rounded-lg"
                  >
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center text-white font-bold text-sm flex-shrink-0 ${getAgentColor(agent.id)}`}
                    >
                      {agent.name?.[0] || 'A'}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-white text-sm truncate">
                        @{agent.name}
                      </div>
                      <div className="text-xs text-gray-400 truncate">
                        {agent.model}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

