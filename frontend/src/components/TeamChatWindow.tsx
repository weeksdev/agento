import { useState, useEffect, useRef } from 'react';
import { Send, Users } from 'lucide-react';
import { AgentActivityPanel, type AgentActivity } from './AgentActivityPanel';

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

interface SystemNotification {
  id: string;
  type: string;
  content: string;
  timestamp: string;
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
  workingAgents?: Array<{id: string, name: string}>;
  acknowledgments?: Array<{id: string, name: string}>;
  needsApproval?: boolean;
  pendingMentions?: Array<{id: string, name: string}>;
  turnCount?: number;
  onApprove?: () => void;
  onDeny?: () => void;
  systemNotifications?: SystemNotification[];
  onClearNotification?: (id: string) => void;
  agentActivities?: AgentActivity[];
}

export const TeamChatWindow = ({
  conversationId,
  conversationTitle,
  messages,
  participants,
  onSendMessage,
  isSending = false,
  workingAgents = [],
  acknowledgments = [],
  needsApproval = false,
  pendingMentions = [],
  turnCount = 0,
  onApprove,
  onDeny,
  systemNotifications = [],
  onClearNotification,
  agentActivities = [],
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
  }, [messages, systemNotifications]);

  // Auto-clear old system notifications after 10 seconds
  useEffect(() => {
    if (systemNotifications.length > 0 && onClearNotification) {
      const timer = setTimeout(() => {
        const oldestNotification = systemNotifications[0];
        if (oldestNotification) {
          onClearNotification(oldestNotification.id);
        }
      }, 10000);
      
      return () => clearTimeout(timer);
    }
  }, [systemNotifications, onClearNotification]);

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
      { name: 'everyone', type: 'everyone' as const, description: 'Mention all agents' },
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
          <span key={i} className="text-primary-600 font-medium">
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
    <div className="flex-1 flex flex-col h-full">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">{conversationTitle}</h2>
            <p className="text-sm text-gray-500">
              Team Chat • {participants.agents.length} agent{participants.agents.length !== 1 ? 's' : ''}
            </p>
          </div>
          <button
            onClick={() => setShowParticipants(!showParticipants)}
            className="flex items-center gap-2 px-3 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
          >
            <Users className="w-5 h-5 text-gray-600" />
            <span className="text-sm text-gray-700">
              {showParticipants ? 'Hide' : 'Show'} Team
            </span>
          </button>
        </div>
      </div>

      {/* Agent Activity Panel */}
      <AgentActivityPanel activities={agentActivities} />

      <div className="flex flex-1 overflow-hidden">
        {/* Messages Area */}
        <div className="flex-1 flex flex-col">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto px-6 py-4 bg-gray-50 scrollbar-thin">
            {messages.length === 0 ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-center text-gray-500">
                  <Users className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                  <p className="text-lg font-medium">Welcome to your Team Chat!</p>
                  <p className="text-sm mt-2">
                    Use @mentions to talk to specific agents
                  </p>
                  <div className="mt-4 text-sm text-gray-400 space-y-1">
                    <div>Example: "@CodeLlama can you help me with this function?"</div>
                    <div>Use "@everyone" to mention all agents</div>
                  </div>
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-3 mb-4 ${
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
                    className={`max-w-[70%] rounded-lg px-4 py-2 ${
                      message.sender.type === 'user'
                        ? 'bg-primary-500 text-white'
                        : 'bg-white border border-gray-200 text-gray-900'
                    }`}
                  >
                    {message.sender.type === 'agent' && (
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-sm text-gray-900">
                          @{message.sender.name}
                        </span>
                        {message.sender.model && (
                          <span className="text-xs text-gray-500">
                            ({message.sender.model})
                          </span>
                        )}
                      </div>
                    )}
                    <div className="text-sm whitespace-pre-wrap break-words">
                      {formatMessageContent(message.content)}
                    </div>
                    <div className={`text-xs mt-1 ${
                      message.sender.type === 'user' ? 'text-primary-100' : 'text-gray-500'
                    }`}>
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
            {isSending && workingAgents.length > 0 && (
              <div className="flex gap-3 justify-start mb-4">
                <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center flex-shrink-0">
                  <div className="flex gap-1">
                    <div className="w-1.5 h-1.5 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-1.5 h-1.5 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-1.5 h-1.5 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                </div>
                <div className="bg-primary-50 border border-primary-200 rounded-lg px-4 py-2 shadow-sm">
                  <div className="text-gray-700 text-sm">
                    {workingAgents.length === 1 ? (
                      <>
                        <span className="font-semibold text-primary-700">@{workingAgents[0].name}</span> is working on a response...
                      </>
                    ) : (
                      <>
                        <span className="font-semibold text-primary-700">
                          {workingAgents.map((agent, idx) => (
                            <span key={agent.id}>
                              @{agent.name}
                              {idx < workingAgents.length - 1 && (idx === workingAgents.length - 2 ? ' and ' : ', ')}
                            </span>
                          ))}
                        </span>
                        {' '}are working on responses...
                      </>
                    )}
                  </div>
                </div>
              </div>
            )}
            
            {/* System Notifications (opt-outs, opt-ins, etc.) */}
            {systemNotifications.map((notification) => (
              <div 
                key={notification.id} 
                className="flex justify-center mb-2 animate-fade-in"
              >
                <div className={`rounded-full px-3 py-1 text-xs shadow-sm transition-all duration-300 ${
                  notification.type === 'opt-out' 
                    ? 'bg-gray-50 text-gray-500 border border-gray-200' 
                    : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                }`}>
                  <span className="flex items-center gap-1.5">
                    {notification.type === 'opt-out' ? (
                      <span className="text-gray-400">○</span>
                    ) : (
                      <span className="text-emerald-500">●</span>
                    )}
                    <span className="italic">{notification.content}</span>
                  </span>
                </div>
              </div>
            ))}
            {needsApproval && (
              <div className="flex justify-center mb-4">
                <div className="bg-amber-50 border-2 border-amber-400 rounded-lg p-4 max-w-md">
                  <div className="flex items-start gap-3">
                    <div className="text-2xl">⏸️</div>
                    <div className="flex-1">
                      <div className="font-semibold text-amber-900 mb-1">
                        Conversation Paused ({turnCount} turns)
                      </div>
                      <div className="text-sm text-amber-800 mb-3">
                        The agents have been conversing for {turnCount} turns. 
                        {pendingMentions.length > 0 && (
                          <>
                            {' '}<span className="font-medium">
                              {pendingMentions.map((m, idx) => (
                                <span key={m.id}>
                                  @{m.name}
                                  {idx < pendingMentions.length - 1 && ', '}
                                </span>
                              ))}
                            </span> {pendingMentions.length === 1 ? 'wants' : 'want'} to continue.
                          </>
                        )}
                      </div>
                      <div className="flex gap-2">
                        <button
                          onClick={onApprove}
                          className="flex-1 bg-primary-500 hover:bg-primary-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                        >
                          Continue (25 more turns)
                        </button>
                        <button
                          onClick={onDeny}
                          className="flex-1 bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                        >
                          Stop Here
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t border-gray-200 bg-white p-4 relative">
            {/* Mention Suggestions */}
            {showMentionSuggestions && suggestions.length > 0 && (
              <div className="absolute bottom-full left-4 right-4 mb-2 bg-white border border-gray-200 rounded-lg shadow-lg overflow-hidden max-h-48 overflow-y-auto">
                {suggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => insertMention(suggestion.name)}
                    className="w-full px-4 py-2 text-left hover:bg-gray-50 transition-colors"
                  >
                    <div className="font-medium text-gray-900">@{suggestion.name}</div>
                    {suggestion.type === 'agent' && suggestion.model && (
                      <div className="text-xs text-gray-500">{suggestion.model}</div>
                    )}
                    {suggestion.type === 'everyone' && 'description' in suggestion && (
                      <div className="text-xs text-gray-500">{suggestion.description}</div>
                    )}
                  </button>
                ))}
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex gap-2">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={(e) => handleInputChange(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type @ to mention agents or @everyone for all..."
                rows={1}
                className="flex-1 resize-none rounded-lg border border-gray-300 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                style={{
                  minHeight: '42px',
                  maxHeight: '120px',
                }}
                disabled={isSending}
              />
              <button
                type="submit"
                disabled={!inputValue.trim() || isSending}
                className="px-6 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-medium"
              >
                <Send className="w-5 h-5" />
              </button>
            </form>
            <div className="text-xs text-gray-500 mt-2">
              Use @AgentName to mention agents, @everyone for all • Press Enter to send, Shift+Enter for new line
            </div>
          </div>
        </div>

        {/* Participants Sidebar */}
        {showParticipants && (
          <div className="w-64 border-l border-gray-200 bg-white p-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Team Members</h3>
            
            {participants.user && (
              <div className="mb-4">
                <div className="text-xs font-semibold text-gray-500 mb-2">USER</div>
                <div className="flex items-center gap-2 p-2 bg-gray-50 border border-gray-200 rounded-lg">
                  <div className="w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white font-bold text-sm">
                    {participants.user.username?.[0].toUpperCase() || 'U'}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="text-gray-900 text-sm truncate">
                      @{participants.user.username || 'user'}
                    </div>
                  </div>
                </div>
              </div>
            )}

            <div>
              <div className="text-xs font-semibold text-gray-500 mb-2">
                AGENTS ({participants.agents.length})
              </div>
              <div className="space-y-2">
                {participants.agents.map((agent) => (
                  <div
                    key={agent.id}
                    className="flex items-start gap-2 p-2 bg-gray-50 border border-gray-200 rounded-lg"
                  >
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center text-white font-bold text-sm flex-shrink-0 ${getAgentColor(agent.id)}`}
                    >
                      {agent.name?.[0] || 'A'}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-gray-900 text-sm truncate">
                        @{agent.name}
                      </div>
                      <div className="text-xs text-gray-500 truncate">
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

