import { useState } from 'react';

interface InputPanelProps {
  onStart: (description: string) => void;
  loading: boolean;
}

const EXAMPLES = [
  'A Roman sweet made with honey, spelt flour, and fresh cheese, fried in lard',
  'A medieval English spiced gingerbread with honey and saffron',
  'A Renaissance Italian almond confection shaped like fruit',
  'An ancient barley broth with lentils, chickpeas and aromatic herbs',
];

export function InputPanel({ onStart, loading }: InputPanelProps) {
  const [description, setDescription] = useState('');

  const handleSubmit = () => {
    if (description.trim().length >= 10) {
      onStart(description.trim());
    }
  };

  return (
    <div className="input-panel">
      <div className="panel-header">
        <div className="era-badge">Multi-Agent AI · Historical Cookbooks</div>
        <h1 className="main-title">Recipe Archaeologist</h1>
        <p className="subtitle">
          Describe a vague historical food. Three specialized agents will excavate ancient cookbooks,
          reconstruct a modern recipe, and flag any dangerous historical ingredients.
        </p>
      </div>

      <div className="input-card">
        <label className="input-label">Describe a historical dish</label>
        <textarea
          className="description-input"
          rows={4}
          placeholder="e.g., 'A Roman sweet made with honey and spelt, fried in animal fat...'"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          disabled={loading}
        />
        <div className="char-count">{description.length} / 500</div>

        <div className="examples-label">Try an example:</div>
        <div className="examples-grid">
          {EXAMPLES.map((ex, i) => (
            <button
              key={i}
              className="example-chip"
              onClick={() => setDescription(ex)}
              disabled={loading}
            >
              {ex}
            </button>
          ))}
        </div>

        <button
          className="submit-btn"
          onClick={handleSubmit}
          disabled={loading || description.trim().length < 10}
        >
          {loading ? (
            <span className="btn-loading">
              <span className="spinner" />
              Consulting the archives…
            </span>
          ) : (
            '⟡ Reconstruct Recipe'
          )}
        </button>
      </div>

      <div className="agent-preview">
        <div className="agent-preview-item">
          <div className="agent-dot research" />
          <span>Research Agent scours ancient cookbooks</span>
        </div>
        <div className="agent-preview-item">
          <div className="agent-dot reasoning" />
          <span>Reasoning Agent converts to modern measurements</span>
        </div>
        <div className="agent-preview-item">
          <div className="agent-dot safety" />
          <span>Safety Agent flags toxic historical ingredients</span>
        </div>
      </div>
    </div>
  );
}
