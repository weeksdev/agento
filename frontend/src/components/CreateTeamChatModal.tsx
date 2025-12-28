import { useState } from 'react';
import type { Agent } from '../types';

interface CreateTeamChatModalProps {
  isOpen: boolean;
  agents: Agent[];
  onConfirm: (title: string, selectedAgentIds: string[]) => void;
  onCancel: () => void;
}

export const CreateTeamChatModal = ({
  isOpen,
  agents,
  onConfirm,
  onCancel,
}: CreateTeamChatModalProps) => {
  const [teamName, setTeamName] = useState('');
  const [selectedAgents, setSelectedAgents] = useState<Set<string>>(new Set());

  if (!isOpen) return null;

  const handleAgentToggle = (agentId: string) => {
    const newSelected = new Set(selectedAgents);
    if (newSelected.has(agentId)) {
      newSelected.delete(agentId);
    } else {
      newSelected.add(agentId);
    }
    setSelectedAgents(newSelected);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (teamName.trim() && selectedAgents.size > 0) {
      onConfirm(teamName, Array.from(selectedAgents));
      // Reset form
      setTeamName('');
      setSelectedAgents(new Set());
    }
  };

  const handleCancel = () => {
    setTeamName('');
    setSelectedAgents(new Set());
    onCancel();
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-gray-800 rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-700">
          <h2 className="text-xl font-semibold text-white">
            Create Team Chat
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            Select agents to collaborate with. Use @mentions to talk to specific agents.
          </p>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto">
          <div className="p-6 space-y-6">
            {/* Team Name */}
            <div>
              <label htmlFor="teamName" className="block text-sm font-medium text-gray-300 mb-2">
                Team Name *
              </label>
              <input
                type="text"
                id="teamName"
                value={teamName}
                onChange={(e) => setTeamName(e.target.value)}
                placeholder="My Development Team"
                className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
            </div>

            {/* Agent Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Select Agents * ({selectedAgents.size} selected)
              </label>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {agents.map((agent) => (
                  <label
                    key={agent.id}
                    className={`flex items-center p-3 rounded-lg cursor-pointer transition-colors ${
                      selectedAgents.has(agent.id)
                        ? 'bg-primary-600 border-2 border-primary-400'
                        : 'bg-gray-700 border-2 border-transparent hover:bg-gray-600'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={selectedAgents.has(agent.id)}
                      onChange={() => handleAgentToggle(agent.id)}
                      className="w-4 h-4 text-primary-600 bg-gray-700 border-gray-600 rounded focus:ring-primary-500 focus:ring-2"
                    />
                    <div className="ml-3 flex-1">
                      <div className="font-medium text-white">{agent.name}</div>
                      <div className="text-xs text-gray-400">{agent.model}</div>
                    </div>
                    {selectedAgents.has(agent.id) && (
                      <div className="text-sm text-primary-300 font-medium">
                        ✓ Selected
                      </div>
                    )}
                  </label>
                ))}
              </div>
              {agents.length === 0 && (
                <p className="text-sm text-gray-400 text-center py-4">
                  No agents available. Create some agents first!
                </p>
              )}
            </div>

            {/* Info Box */}
            <div className="bg-gray-900 border border-gray-700 rounded-lg p-4">
              <h3 className="text-sm font-semibold text-gray-300 mb-2">
                💡 How Team Chat Works
              </h3>
              <ul className="text-sm text-gray-400 space-y-1">
                <li>• Use <code className="bg-gray-800 px-1 rounded">@AgentName</code> to mention specific agents</li>
                <li>• Only mentioned agents will respond to your message</li>
                <li>• Agents can see the full conversation for context</li>
                <li>• Example: "Hey <code className="bg-gray-800 px-1 rounded">@CodeLlama</code>, can you help with this?"</li>
              </ul>
            </div>
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-gray-700 flex justify-end gap-3">
            <button
              type="button"
              onClick={handleCancel}
              className="px-4 py-2 text-sm font-medium text-gray-300 bg-gray-700 rounded-lg hover:bg-gray-600 focus:outline-none focus:ring-2 focus:ring-gray-500"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!teamName.trim() || selectedAgents.size === 0}
              className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-lg hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 disabled:bg-gray-600 disabled:cursor-not-allowed"
            >
              Create Team Chat
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

