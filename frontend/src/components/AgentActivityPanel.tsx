import { Activity, Wrench, Loader2 } from 'lucide-react';

export interface AgentActivity {
  id: string;
  name: string;
  status: 'thinking' | 'using_tool' | 'idle';
  toolName?: string;
  lastUpdate: number;
}

interface AgentActivityPanelProps {
  activities: AgentActivity[];
}

export const AgentActivityPanel = ({ activities }: AgentActivityPanelProps) => {
  const activeAgents = activities.filter(a => a.status !== 'idle');
  
  if (activeAgents.length === 0) {
    return null;
  }

  return (
    <div className="sticky top-0 z-10 bg-gradient-to-r from-blue-50 to-indigo-50 border-b border-blue-200 px-4 py-2 shadow-sm">
      <div className="flex items-center gap-3">
        <Activity className="w-4 h-4 text-blue-600" />
        <span className="text-sm font-medium text-gray-700">Agent Activity:</span>
        <div className="flex flex-wrap gap-2">
          {activeAgents.map((agent) => (
            <div
              key={agent.id}
              className="flex items-center gap-2 bg-white px-3 py-1 rounded-full border border-blue-200 shadow-sm"
            >
              {agent.status === 'using_tool' ? (
                <>
                  <Wrench className="w-3 h-3 text-orange-500 animate-pulse" />
                  <span className="text-xs font-medium text-gray-800">
                    @{agent.name}
                  </span>
                  <span className="text-xs text-gray-600">
                    using <span className="font-mono text-orange-600">{agent.toolName}</span>
                  </span>
                </>
              ) : (
                <>
                  <Loader2 className="w-3 h-3 text-blue-500 animate-spin" />
                  <span className="text-xs font-medium text-gray-800">
                    @{agent.name}
                  </span>
                  <span className="text-xs text-gray-600">thinking...</span>
                </>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

