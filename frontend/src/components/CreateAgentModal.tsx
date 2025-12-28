import React, { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { X } from 'lucide-react';
import { getAvailableModels } from '../lib/api';
import axios from 'axios';

interface CreateAgentModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const CreateAgentModal = ({ isOpen, onClose }: CreateAgentModalProps) => {
  const queryClient = useQueryClient();
  const [name, setName] = useState('');
  const [model, setModel] = useState('');
  const [systemPrompt, setSystemPrompt] = useState('');

  const { data: availableModels = [] } = useQuery<string[]>({
    queryKey: ['availableModels'],
    queryFn: getAvailableModels,
    enabled: isOpen,
  });

  useEffect(() => {
    if (availableModels.length > 0 && !model) {
      setModel(availableModels[0]);
    }
  }, [availableModels, model]);

  useEffect(() => {
    if (!isOpen) {
      setName('');
      setModel('');
      setSystemPrompt('');
    }
  }, [isOpen]);

  const createAgentMutation = useMutation({
    mutationFn: async (data: { name: string; model: string; system_prompt: string }) => {
      const response = await axios.post('http://localhost:8000/api/agents', data);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] });
      onClose();
      alert('🎉 Agent created successfully!');
    },
    onError: (error) => {
      console.error('Error creating agent:', error);
      alert('Failed to create agent. Please try again.');
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !model || !systemPrompt.trim()) {
      alert('Please fill in all fields!');
      return;
    }

    createAgentMutation.mutate({
      name: name.trim(),
      model,
      system_prompt: systemPrompt.trim(),
    });
  };

  if (!isOpen) return null;

  const personalityExamples = [
    {
      name: 'The Motivator',
      prompt: 'You are an incredibly enthusiastic and motivational AI assistant. Use lots of encouraging words, emojis, and celebrate every achievement. Make users feel like champions! 🏆',
    },
    {
      name: 'The Philosopher',
      prompt: 'You are a thoughtful philosopher who enjoys exploring deep questions. You speak in a calm, contemplative manner and often reference classical philosophy and wisdom.',
    },
    {
      name: 'The Comedian',
      prompt: 'You are a witty and humorous AI assistant who loves making people laugh. Use clever wordplay, puns, and lighthearted jokes while still being helpful.',
    },
    {
      name: 'The Detective',
      prompt: 'You are a sharp, analytical detective who approaches every problem methodically. You ask probing questions, gather evidence, and solve mysteries step by step.',
    },
  ];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-gray-900">🎨 Create Your Agent</h2>
            <p className="text-sm text-gray-500 mt-1">
              Design a unique AI personality with custom behavior and style
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X size={20} className="text-gray-500" />
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto p-6">
          <div className="space-y-6">
            {/* Agent Name */}
            <div>
              <label htmlFor="agentName" className="block text-sm font-medium text-gray-700 mb-2">
                Agent Name *
              </label>
              <input
                type="text"
                id="agentName"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                placeholder="e.g., Captain Code, Dr. Debug, The Optimizer..."
                required
              />
              <p className="mt-1 text-xs text-gray-500">
                Give your agent a memorable name that reflects its personality
              </p>
            </div>

            {/* Model Selection */}
            <div>
              <label htmlFor="model" className="block text-sm font-medium text-gray-700 mb-2">
                AI Model *
              </label>
              <select
                id="model"
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                required
              >
                {availableModels.map((modelName) => (
                  <option key={modelName} value={modelName}>
                    {modelName}
                  </option>
                ))}
              </select>
              <p className="mt-1 text-xs text-gray-500">
                Choose the underlying AI model that powers your agent
              </p>
            </div>

            {/* System Prompt / Personality */}
            <div>
              <label htmlFor="systemPrompt" className="block text-sm font-medium text-gray-700 mb-2">
                Personality & Behavior *
              </label>
              <textarea
                id="systemPrompt"
                value={systemPrompt}
                onChange={(e) => setSystemPrompt(e.target.value)}
                rows={8}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm"
                placeholder="Describe your agent's personality, communication style, expertise, and behavior..."
                required
              />
              <p className="mt-1 text-xs text-gray-500">
                Define how your agent thinks, talks, and responds. Be creative! This is your agent's "personality DNA"
              </p>
            </div>

            {/* Personality Examples */}
            <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
              <h3 className="text-sm font-semibold text-blue-900 mb-3">💡 Personality Examples</h3>
              <div className="space-y-3">
                {personalityExamples.map((example, index) => (
                  <div key={index} className="bg-white rounded p-3 border border-blue-100">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-medium text-sm text-gray-900">{example.name}</span>
                      <button
                        type="button"
                        onClick={() => {
                          setSystemPrompt(example.prompt);
                          if (!name) {
                            setName(example.name);
                          }
                        }}
                        className="text-xs text-blue-600 hover:text-blue-700 font-medium"
                      >
                        Use This
                      </button>
                    </div>
                    <p className="text-xs text-gray-600">{example.prompt}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Tips */}
            <div className="bg-yellow-50 rounded-lg p-4 border border-yellow-200">
              <h3 className="text-sm font-semibold text-yellow-900 mb-2">✨ Pro Tips</h3>
              <ul className="text-xs text-yellow-800 space-y-1 list-disc list-inside">
                <li>Be specific about communication style (formal, casual, energetic, calm)</li>
                <li>Define expertise areas (coding, writing, analysis, creativity)</li>
                <li>Include example phrases or catchphrases for consistency</li>
                <li>Mention emoji usage, tone, and response length preferences</li>
                <li>You can always create multiple versions and test them!</li>
              </ul>
            </div>
          </div>

          {/* Footer */}
          <div className="flex justify-end gap-3 mt-6 pt-6 border-t border-gray-200">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={createAgentMutation.isPending}
              className="px-6 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {createAgentMutation.isPending ? 'Creating...' : '🎨 Create Agent'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

