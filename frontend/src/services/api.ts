import type { AgentStep, FinalRecipe, HitlFeedback, SessionState, DraftRecipe } from '../types';

const BASE = '/api';

export async function startRecipe(description: string): Promise<{ sessionId: string; step: AgentStep }> {
  const res = await fetch(`${BASE}/recipe/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ description }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to start recipe reconstruction');
  }
  const step: AgentStep = await res.json();
  // session_id is encoded in output_summary as "SESSION:<id>"
  const sessionId = step.output_summary.replace('SESSION:', '').trim();
  return { sessionId, step };
}

export async function getStatus(sessionId: string): Promise<SessionState> {
  const res = await fetch(`${BASE}/recipe/status/${sessionId}`);
  if (!res.ok) throw new Error('Session not found');
  return res.json();
}

export async function getDraft(sessionId: string): Promise<DraftRecipe> {
  const res = await fetch(`${BASE}/recipe/draft/${sessionId}`);
  if (res.status === 202) throw new Error('Draft not ready');
  if (!res.ok) throw new Error('Failed to fetch draft');
  return res.json();
}

export async function submitHitl(sessionId: string, feedback: HitlFeedback): Promise<AgentStep> {
  const res = await fetch(`${BASE}/recipe/hitl/${sessionId}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(feedback),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to submit feedback');
  }
  return res.json();
}

export async function getFinalRecipe(sessionId: string): Promise<FinalRecipe> {
  const res = await fetch(`${BASE}/recipe/final/${sessionId}`);
  if (res.status === 202) throw new Error('Recipe not ready');
  if (!res.ok) throw new Error('Failed to fetch final recipe');
  return res.json();
}

export async function getChain(sessionId: string): Promise<AgentStep[]> {
  const res = await fetch(`${BASE}/recipe/chain/${sessionId}`);
  if (!res.ok) return [];
  return res.json();
}
