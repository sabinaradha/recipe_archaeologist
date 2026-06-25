import { useState } from 'react';
import type { DraftRecipe, HitlFeedback } from '../types';

interface HitlGateProps {
  sessionId: string;
  draft: DraftRecipe;
  onSubmit: (feedback: HitlFeedback) => void;
  submitting: boolean;
}

const RISK_COLORS: Record<string, string> = {
  safe: '#8FB89F',
  caution: '#E8C99A',
  dangerous: '#D4A5A5',
  toxic: '#C47A7A',
};

export function HitlGate({ sessionId, draft, onSubmit, submitting }: HitlGateProps) {
  const [mode, setMode] = useState<'review' | 'changes'>('review');
  const [feedbackText, setFeedbackText] = useState('');
  const [feedbackType, setFeedbackType] = useState<HitlFeedback['feedback_type']>('other');
  const [expandedSources, setExpandedSources] = useState(false);

  const handleApprove = () => {
    onSubmit({ session_id: sessionId, approve: true });
  };

  const handleRequestChanges = () => {
    onSubmit({
      session_id: sessionId,
      approve: false,
      feedback_type: feedbackType,
      feedback_text: feedbackText,
      suggested_changes: feedbackText,
    });
  };

  const dangerousFlags = draft.safety_flags.filter(
    (f) => f.risk_level === 'dangerous' || f.risk_level === 'toxic'
  );
  const cautionFlags = draft.safety_flags.filter((f) => f.risk_level === 'caution');

  return (
    <div className="hitl-overlay">
      <div className="hitl-modal">
        <div className="hitl-header">
          <div className="hitl-title-row">
            <span className="hitl-eye-icon">👁</span>
            <h2 className="hitl-title">Review Reconstructed Recipe</h2>
          </div>
          <p className="hitl-subtitle">
            {dangerousFlags.length > 0
              ? `⚠ ${dangerousFlags.length} dangerous ingredient(s) flagged — your review is required.`
              : draft.confidence_score < 0.7
              ? `Confidence score is ${(draft.confidence_score * 100).toFixed(0)}% — please verify this reconstruction.`
              : 'Please review the reconstructed recipe before finalizing.'}
          </p>
        </div>

        <div className="hitl-body">
          {/* Safety Flags */}
          {draft.safety_flags.length > 0 && (
            <div className="hitl-flags-section">
              <h3 className="hitl-section-title">Safety Flags</h3>
              <div className="flags-list">
                {draft.safety_flags.map((flag, i) => (
                  <div
                    key={i}
                    className="flag-card"
                    style={{ borderLeftColor: RISK_COLORS[flag.risk_level] }}
                  >
                    <div className="flag-header">
                      <span className="flag-ingredient">{flag.ingredient}</span>
                      <span
                        className="flag-risk-badge"
                        style={{ backgroundColor: RISK_COLORS[flag.risk_level] }}
                      >
                        {flag.risk_level.toUpperCase()}
                      </span>
                    </div>
                    <p className="flag-message">{flag.warning_message}</p>
                    {flag.modern_equivalent && (
                      <p className="flag-substitute">
                        → Safe substitute: <strong>{flag.modern_equivalent}</strong>
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recipe Preview */}
          <div className="hitl-recipe-preview">
            <div className="recipe-preview-header">
              <h3 className="hitl-section-title">{draft.title}</h3>
              <span className="hitl-era-badge">{draft.historical_period}</span>
              <span className="hitl-confidence">
                Confidence: {(draft.confidence_score * 100).toFixed(0)}%
              </span>
            </div>

            <div className="preview-two-col">
              <div className="preview-ingredients">
                <h4 className="preview-col-title">Ingredients</h4>
                <ul className="ingredients-list">
                  {draft.ingredients.map((ing, i) => (
                    <li key={i} className="ingredient-item">
                      <span className="ing-qty">{ing.quantity}</span>
                      <span className="ing-name">{ing.name}</span>
                      {ing.modern_substitute && (
                        <span className="ing-sub">({ing.modern_substitute})</span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="preview-instructions">
                <h4 className="preview-col-title">Instructions</h4>
                <ol className="instructions-list">
                  {draft.instructions.map((step, i) => (
                    <li key={i} className="instruction-item">{step}</li>
                  ))}
                </ol>
              </div>
            </div>

            {/* Sources */}
            <div className="hitl-sources">
              <button
                className="sources-toggle"
                onClick={() => setExpandedSources(!expandedSources)}
              >
                {expandedSources ? '▾' : '▸'} {draft.sources.length} historical source(s)
              </button>
              {expandedSources && (
                <div className="sources-list">
                  {draft.sources.map((src, i) => (
                    <div key={i} className="source-card">
                      <div className="source-meta">
                        {src.cookbook_name} · {src.era} · {src.page_reference}
                      </div>
                      <p className="source-text">{src.original_text}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Action area */}
          {mode === 'review' && (
            <div className="hitl-actions">
              <button
                className="btn-approve"
                onClick={handleApprove}
                disabled={submitting}
              >
                {submitting ? 'Finalizing…' : '✓ Approve & Finalize'}
              </button>
              <button
                className="btn-changes"
                onClick={() => setMode('changes')}
                disabled={submitting}
              >
                ✎ Request Changes
              </button>
            </div>
          )}

          {mode === 'changes' && (
            <div className="hitl-changes-form">
              <h3 className="hitl-section-title">Request Changes</h3>

              <label className="form-label">What needs to change?</label>
              <div className="feedback-type-row">
                {(['substitution', 'instruction', 'safety', 'other'] as const).map((t) => (
                  <button
                    key={t}
                    className={`type-chip ${feedbackType === t ? 'type-chip-active' : ''}`}
                    onClick={() => setFeedbackType(t)}
                  >
                    {t.charAt(0).toUpperCase() + t.slice(1)}
                  </button>
                ))}
              </div>

              <label className="form-label">Describe your changes</label>
              <textarea
                className="feedback-textarea"
                rows={4}
                placeholder="e.g., 'Replace spelt flour with whole wheat. The cooking time seems too short for the custard.'"
                value={feedbackText}
                onChange={(e) => setFeedbackText(e.target.value)}
              />

              <div className="hitl-actions">
                <button
                  className="btn-approve"
                  onClick={handleRequestChanges}
                  disabled={submitting || feedbackText.trim().length < 5}
                >
                  {submitting ? 'Revising…' : '↺ Revise Recipe'}
                </button>
                <button className="btn-changes" onClick={() => setMode('review')}>
                  ← Back
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
