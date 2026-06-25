import type { AgentStep } from '../types';

interface AgentChainVisualizerProps {
  steps: AgentStep[];
  currentStep: string;
}

const AGENT_DEFS = [
  {
    name: 'Research Agent',
    number: 1,
    description: 'RAG search across historical cookbooks',
    colorClass: 'agent-research',
  },
  {
    name: 'Reasoning Agent',
    number: 2,
    description: 'Converts archaic recipes to modern format',
    colorClass: 'agent-reasoning',
  },
  {
    name: 'Safety Agent',
    number: 3,
    description: 'Flags toxic or dangerous historical ingredients',
    colorClass: 'agent-safety',
  },
];

function StatusBadge({ status }: { status: AgentStep['status'] | 'pending' }) {
  const map: Record<string, { label: string; cls: string }> = {
    pending: { label: 'Pending', cls: 'badge-pending' },
    running: { label: 'Running…', cls: 'badge-running' },
    completed: { label: 'Complete', cls: 'badge-completed' },
    failed: { label: 'Failed', cls: 'badge-failed' },
    waiting_hitl: { label: 'Awaiting Review', cls: 'badge-hitl' },
  };
  const { label, cls } = map[status] ?? map['pending'];
  return <span className={`status-badge ${cls}`}>{label}</span>;
}

export function AgentChainVisualizer({ steps, currentStep }: AgentChainVisualizerProps) {
  const getStepForAgent = (agentNumber: number) =>
    steps.find((s) => s.step_number === agentNumber);

  const inferStatus = (agentNumber: number): AgentStep['status'] | 'pending' => {
    const step = getStepForAgent(agentNumber);
    if (step) return step.status;
    // Infer from current_step
    const stepOrder = ['research', 'reasoning', 'safety', 'hitl', 'finalize', 'complete'];
    const currentIdx = stepOrder.indexOf(currentStep);
    if (agentNumber <= currentIdx) return 'running';
    return 'pending';
  };

  return (
    <div className="chain-visualizer">
      <div className="chain-header">
        <h2 className="chain-title">Agent Pipeline</h2>
        <p className="chain-subtitle">Three specialized agents working in sequence</p>
      </div>

      <div className="chain-timeline">
        {AGENT_DEFS.map((agent, idx) => {
          const step = getStepForAgent(agent.number);
          const status = inferStatus(agent.number);

          return (
            <div key={agent.number} className="chain-item">
              <div className="chain-connector-wrap">
                <div className={`chain-node ${agent.colorClass} status-${status}`}>
                  <div className="chain-node-header">
                    <span className="chain-node-name">{agent.name}</span>
                    <StatusBadge status={status} />
                  </div>
                  <p className="chain-node-desc">{agent.description}</p>
                  {step && step.output_summary && status !== 'pending' && (
                    <div className="chain-node-output">
                      <span className="output-icon">↳</span>
                      {step.output_summary}
                    </div>
                  )}
                  {status === 'running' && (
                    <div className="chain-pulse-bar">
                      <div className="chain-pulse-fill" />
                    </div>
                  )}
                </div>
                {idx < AGENT_DEFS.length - 1 && (
                  <div className={`chain-line ${status === 'completed' ? 'line-done' : ''}`} />
                )}
              </div>
            </div>
          );
        })}
      </div>

      {currentStep === 'hitl' && (
        <div className="chain-hitl-notice">
          <span className="hitl-icon">👁</span>
          Human review required before finalizing
        </div>
      )}

      {currentStep === 'complete' && (
        <div className="chain-complete-notice">
          <span className="complete-icon">✓</span>
          All agents completed successfully
        </div>
      )}
    </div>
  );
}
