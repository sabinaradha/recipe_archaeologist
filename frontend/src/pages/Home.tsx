import { useState, useEffect, useRef, useCallback } from 'react';
import { InputPanel } from '../components/InputPanel';
import { AgentChainVisualizer } from '../components/AgentChainVisualizer';
import { HitlGate } from '../components/HitlGate';
import { RecipeResult } from '../components/RecipeResult';
import type { AgentStep, SessionState, DraftRecipe, FinalRecipe, HitlFeedback } from '../types';
import * as api from '../services/api';

type Phase = 'input' | 'running' | 'hitl' | 'result' | 'error';

export function Home() {
  const [phase, setPhase] = useState<Phase>('input');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [chainSteps, setChainSteps] = useState<AgentStep[]>([]);
  const [currentStep, setCurrentStep] = useState<string>('');
  const [draft, setDraft] = useState<DraftRecipe | null>(null);
  const [finalRecipe, setFinalRecipe] = useState<FinalRecipe | null>(null);
  const [errorMessage, setErrorMessage] = useState<string>('');
  const [hitlSubmitting, setHitlSubmitting] = useState(false);
  const [startLoading, setStartLoading] = useState(false);

  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = () => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  };

  const handleStatusUpdate = useCallback((state: SessionState) => {
    if (state.chain_log) setChainSteps(state.chain_log);
    if (state.current_step) setCurrentStep(state.current_step);

    // Error
    if (state.error_message || state.current_step === 'error') {
      stopPolling();
      setErrorMessage(state.error_message || 'An unknown error occurred');
      setPhase('error');
      return;
    }

    // HITL required
    if (state.hitl_required && state.draft_recipe) {
      stopPolling();
      setDraft(state.draft_recipe);
      setPhase('hitl');
      return;
    }

    // Complete
    if (state.current_step === 'complete' && state.final_recipe) {
      stopPolling();
      setFinalRecipe(state.final_recipe);
      setPhase('result');
      return;
    }

    // Check if final recipe available even if current_step lags
    if (state.final_recipe) {
      stopPolling();
      setFinalRecipe(state.final_recipe);
      setPhase('result');
    }
  }, []);

  const startPolling = useCallback((sid: string) => {
    stopPolling();
    pollRef.current = setInterval(async () => {
      try {
        const state = await api.getStatus(sid);
        handleStatusUpdate(state);
      } catch (err) {
        console.error('Poll error:', err);
      }
    }, 2000);
  }, [handleStatusUpdate]);

  const handleStart = async (description: string) => {
    setStartLoading(true);
    setPhase('running');
    setChainSteps([]);
    setCurrentStep('research');
    setDraft(null);
    setFinalRecipe(null);
    setErrorMessage('');

    try {
      const { sessionId: sid } = await api.startRecipe(description);
      setSessionId(sid);
      startPolling(sid);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to start');
      setPhase('error');
    } finally {
      setStartLoading(false);
    }
  };

  const handleHitlSubmit = async (feedback: HitlFeedback) => {
    if (!sessionId) return;
    setHitlSubmitting(true);
    try {
      await api.submitHitl(sessionId, feedback);
      setPhase('running');
      setDraft(null);
      startPolling(sessionId);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to submit feedback');
      setPhase('error');
    } finally {
      setHitlSubmitting(false);
    }
  };

  const handleReset = () => {
    stopPolling();
    setPhase('input');
    setSessionId(null);
    setChainSteps([]);
    setCurrentStep('');
    setDraft(null);
    setFinalRecipe(null);
    setErrorMessage('');
  };

  useEffect(() => () => stopPolling(), []);

  return (
    <div className="app-wrapper">
      <nav className="top-nav">
        <span className="nav-logo" onClick={handleReset} style={{ cursor: 'pointer' }}>
          ⟡ Recipe Archaeologist
        </span>
        <span className="nav-tagline">Ancient Cookbooks · Modern Kitchen</span>
      </nav>

      <main className="main-content">
        {phase === 'input' && (
          <InputPanel onStart={handleStart} loading={startLoading} />
        )}

        {phase === 'running' && (
          <div className="running-layout">
            <AgentChainVisualizer steps={chainSteps} currentStep={currentStep} />
            <div className="running-status">
              <div className="running-spinner" />
              <p className="running-label">
                {currentStep === 'research' && 'Searching historical cookbook archives…'}
                {currentStep === 'reasoning' && 'Reconstructing recipe from historical passages…'}
                {currentStep === 'safety' && 'Checking ingredient safety…'}
                {currentStep === 'finalize' && 'Assembling final recipe…'}
                {!['research', 'reasoning', 'safety', 'finalize'].includes(currentStep) &&
                  'Processing…'}
              </p>
            </div>
          </div>
        )}

        {phase === 'hitl' && draft && sessionId && (
          <div className="hitl-layout">
            <AgentChainVisualizer steps={chainSteps} currentStep="hitl" />
            <HitlGate
              sessionId={sessionId}
              draft={draft}
              onSubmit={handleHitlSubmit}
              submitting={hitlSubmitting}
            />
          </div>
        )}

        {phase === 'result' && finalRecipe && (
          <RecipeResult recipe={finalRecipe} onReset={handleReset} />
        )}

        {phase === 'error' && (
          <div className="error-state">
            <div className="error-icon">✕</div>
            <h2 className="error-title">Reconstruction Failed</h2>
            <p className="error-message">{errorMessage}</p>
            <button className="submit-btn" onClick={handleReset}>
              Try Again
            </button>
          </div>
        )}
      </main>
    </div>
  );
}
