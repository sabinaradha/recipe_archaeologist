import { useState } from 'react';
import type { FinalRecipe } from '../types';

interface RecipeResultProps {
  recipe: FinalRecipe;
  onReset: () => void;
}

export function RecipeResult({ recipe, onReset }: RecipeResultProps) {
  const [checkedIngredients, setCheckedIngredients] = useState<Set<number>>(new Set());
  const [expandedSources, setExpandedSources] = useState(false);

  const toggleIngredient = (i: number) => {
    setCheckedIngredients((prev) => {
      const next = new Set(prev);
      if (next.has(i)) next.delete(i);
      else next.add(i);
      return next;
    });
  };

  return (
    <div className="recipe-result">
      {/* Header */}
      <div className="result-header">
        <div className="result-header-meta">
          <span className="result-era-badge">{recipe.historical_period}</span>
          {recipe.status === 'modified' && (
            <span className="result-modified-badge">Modified</span>
          )}
        </div>
        <h1 className="result-title">{recipe.title}</h1>
        <p className="result-sources-count">
          Reconstructed from {recipe.sources.length} historical source
          {recipe.sources.length !== 1 ? 's' : ''}
        </p>
      </div>

      {/* Safety Notes */}
      {recipe.safety_notes.length > 0 && (
        <div className="safety-alert">
          <div className="safety-alert-title">⚠ Safety Notes</div>
          <ul className="safety-notes-list">
            {recipe.safety_notes.map((note, i) => (
              <li key={i}>{note}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="result-body">
        {/* Ingredients */}
        <section className="result-section">
          <h2 className="result-section-title">Ingredients</h2>
          <ul className="result-ingredients">
            {recipe.ingredients.map((ing, i) => (
              <li
                key={i}
                className={`result-ingredient-item ${checkedIngredients.has(i) ? 'checked' : ''}`}
                onClick={() => toggleIngredient(i)}
              >
                <span className="ing-checkbox">{checkedIngredients.has(i) ? '✓' : '○'}</span>
                <span className="ing-body">
                  <span className="result-ing-qty">{ing.quantity}</span>{' '}
                  <span className="result-ing-name">{ing.name}</span>
                  {ing.modern_substitute && (
                    <span className="result-ing-sub"> · or {ing.modern_substitute}</span>
                  )}
                  {ing.notes && <span className="result-ing-notes"> — {ing.notes}</span>}
                </span>
              </li>
            ))}
          </ul>
        </section>

        {/* Instructions */}
        <section className="result-section">
          <h2 className="result-section-title">Method</h2>
          <ol className="result-instructions">
            {recipe.instructions.map((step, i) => (
              <li key={i} className="result-step">
                <span className="step-number">{i + 1}</span>
                <span className="step-text">{step}</span>
              </li>
            ))}
          </ol>
        </section>

        {/* Historical Fun Fact */}
        <div className="fun-fact-card">
          <div className="fun-fact-label">Historical Context</div>
          <p className="fun-fact-text">{recipe.historical_fun_fact}</p>
        </div>

        {/* Sources */}
        <section className="result-section">
          <button
            className="sources-toggle-btn"
            onClick={() => setExpandedSources(!expandedSources)}
          >
            {expandedSources ? '▾' : '▸'} Historical Sources ({recipe.sources.length})
          </button>
          {expandedSources && (
            <div className="sources-expanded">
              {recipe.sources.map((src, i) => (
                <div key={i} className="result-source-card">
                  <div className="result-source-meta">
                    <strong>{src.cookbook_name}</strong>
                    <span className="source-era">{src.era}</span>
                    <span className="source-ref">{src.page_reference}</span>
                    <span className="source-score">
                      {(src.relevance_score * 100).toFixed(0)}% relevant
                    </span>
                  </div>
                  <blockquote className="source-quote">{src.original_text}</blockquote>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      {/* Reset */}
      <div className="result-footer">
        <button className="new-recipe-btn" onClick={onReset}>
          ⟡ Reconstruct Another Recipe
        </button>
      </div>
    </div>
  );
}
