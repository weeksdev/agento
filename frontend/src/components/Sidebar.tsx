import { useState } from 'react';
import type { Agent, User } from '../types';

interface SidebarProps {
  agents: Agent[];
  currentUser: User | null;
  selectedAgent: Agent | null;
  onSelectAgent: (agent: Agent) => void;
  onCreateConversation: () => void;
  onCreateTeamChat?: () => void;
  onCreateAgent?: () => void;
}

export const Sidebar = ({
  agents,
  currentUser,
  selectedAgent,
  onSelectAgent,
  onCreateConversation,
  onCreateTeamChat,
  onCreateAgent,
}: SidebarProps) => {
  const [isExpanded, setIsExpanded] = useState(true);

  return (
    <div
      className={`bg-gray-800 text-white transition-all duration-300 ${
        isExpanded ? 'w-64' : 'w-16'
      }`}
    >
      <div className="h-full flex flex-col">
        {/* Header */}
        <div className="p-4 border-b border-gray-700">
          <div className="flex items-center justify-between">
            {isExpanded && (
              <h1 className="text-lg font-bold">Multi-Agent Chat</h1>
            )}
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="p-2 hover:bg-gray-700 rounded"
            >
              {isExpanded ? '←' : '→'}
            </button>
          </div>
        </div>

        {/* User Info */}
        {isExpanded && currentUser && (
          <div className="p-4 border-b border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-primary-500 flex items-center justify-center">
                <span className="text-lg font-semibold">
                  {currentUser.username[0].toUpperCase()}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-medium truncate">{currentUser.username}</p>
                <p className="text-xs text-gray-400 truncate">{currentUser.email}</p>
              </div>
            </div>
          </div>
        )}

        {/* New Chat Buttons */}
        <div className="p-4 space-y-2">
          <button
            onClick={onCreateConversation}
            disabled={!selectedAgent}
            className="w-full py-2 px-4 bg-primary-500 hover:bg-primary-600 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg font-medium transition-colors"
            title={!selectedAgent ? 'Select an agent first' : 'New 1-on-1 chat'}
          >
            {isExpanded ? '+ New 1-on-1 Chat' : '+'}
          </button>
          {onCreateTeamChat && (
            <button
              onClick={onCreateTeamChat}
              className="w-full py-2 px-4 bg-green-600 hover:bg-green-700 rounded-lg font-medium transition-colors"
              title="Create team chat with multiple agents"
            >
              {isExpanded ? '👥 New Team Chat' : '👥'}
            </button>
          )}
        </div>

        {/* Agents List */}
        <div className="flex-1 overflow-y-auto scrollbar-thin">
          {isExpanded && (
            <div className="p-4">
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-sm font-semibold text-gray-400">
                  AVAILABLE AGENTS
                </h3>
                {onCreateAgent && (
                  <button
                    onClick={onCreateAgent}
                    className="text-xs px-2 py-1 bg-purple-600 hover:bg-purple-700 rounded text-white font-medium transition-colors"
                    title="Create your own agent"
                  >
                    + Create
                  </button>
                )}
              </div>
              <div className="space-y-2">
                {agents.map((agent) => (
                  <button
                    key={agent.id}
                    onClick={() => onSelectAgent(agent)}
                    className={`w-full p-3 rounded-lg text-left transition-colors ${
                      selectedAgent?.id === agent.id
                        ? 'bg-primary-500'
                        : 'bg-gray-700 hover:bg-gray-600'
                    }`}
                  >
                    <div className="font-medium mb-1">{agent.name}</div>
                    <div className="text-xs text-gray-300">{agent.model}</div>
                  </button>
                ))}
                {agents.length === 0 && (
                  <p className="text-sm text-gray-400">No agents available</p>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        {isExpanded && (
          <div className="p-4 border-t border-gray-700 text-xs text-gray-400">
            <p>Multi-Agent Chat v1.0.0</p>
          </div>
        )}
      </div>
    </div>
  );
};

