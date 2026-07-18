import { useState, useEffect } from 'react';
import type { Agent } from '../types';

interface SystemPromptModalProps {
  isOpen: boolean;
  agent: Agent | null;
  onConfirm: (systemPrompt: string) => void;
  onCancel: () => void;
}

export const SystemPromptModal = ({
  isOpen,
  agent,
  onConfirm,
  onCancel,
}: SystemPromptModalProps) => {
  const [systemPrompt, setSystemPrompt] = useState('');

  useEffect(() => {
    if (agent && agent.system_prompt) {
      setSystemPrompt(agent.system_prompt);
    }
  }, [agent]);

  if (!isOpen || !agent) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onConfirm(systemPrompt);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="text-xl font-semibold text-gray-900">
            Customize System Prompt
          </h2>
          <p className="text-sm text-gray-500 mt-1">
            Creating new chat with {agent.name}
          </p>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 px-6 py-4 overflow-y-auto">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              System Prompt
            </label>
            <textarea
              value={systemPrompt}
              onChange={(e) => setSystemPrompt(e.target.value)}
              className="w-full h-64 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm resize-none"
              placeholder="Enter the system prompt that will guide the AI's behavior..."
            />
            <p className="mt-2 text-sm text-gray-500">
              This prompt defines how the AI will behave during the conversation. You can customize it for this specific chat.
            </p>
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-gray-200 flex justify-end gap-3">
            <button
              type="button"
              onClick={onCancel}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => setSystemPrompt(agent.system_prompt || '')}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Reset to Default
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Create Chat
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};



