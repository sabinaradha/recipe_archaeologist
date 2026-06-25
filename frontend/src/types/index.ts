export interface HistoricalSource {
  cookbook_name: string;
  era: string;
  original_text: string;
  page_reference: string;
  relevance_score: number;
}

export interface Ingredient {
  name: string;
  quantity: string;
  modern_substitute: string | null;
  notes: string | null;
}

export interface SafetyFlag {
  ingredient: string;
  risk_level: 'safe' | 'caution' | 'dangerous' | 'toxic';
  historical_context: string;
  modern_equivalent: string | null;
  warning_message: string;
}

export interface DraftRecipe {
  title: string;
  historical_period: string;
  sources: HistoricalSource[];
  ingredients: Ingredient[];
  instructions: string[];
  safety_flags: SafetyFlag[];
  confidence_score: number;
}

export interface HitlFeedback {
  session_id: string;
  approve: boolean;
  feedback_type?: 'substitution' | 'instruction' | 'safety' | 'other';
  feedback_text?: string;
  suggested_changes?: string;
}

export interface FinalRecipe {
  session_id: string;
  title: string;
  historical_period: string;
  sources: HistoricalSource[];
  ingredients: Ingredient[];
  instructions: string[];
  safety_notes: string[];
  historical_fun_fact: string;
  status: 'approved' | 'rejected' | 'modified';
}

export interface AgentStep {
  step_name: string;
  step_number: number;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'waiting_hitl';
  output_summary: string;
  timestamp: string;
}

export interface SessionState {
  session_id: string;
  user_description: string;
  sources: HistoricalSource[];
  draft_recipe: DraftRecipe | null;
  safety_flags: SafetyFlag[];
  hitl_required: boolean;
  hitl_feedback: HitlFeedback | null;
  final_recipe: FinalRecipe | null;
  current_step: string;
  error_message: string | null;
  chain_log: AgentStep[];
}
