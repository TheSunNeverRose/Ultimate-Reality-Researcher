export interface SessionState {
  cycle_count: number;
  current_stage: string;
  current_question: string;
  current_conclusion: string;
  confidence: string;
  strongest_evidence?: string;
  strongest_objection?: string;
  remaining_uncertainties?: string;
  updated_at?: number;
}

export interface ResearchCycle {
  cycle_num: number;
  stage: string;
  question: string;
  researcher_output: string;
  skeptic_output: string;
  alt_analyst_output: string;
  synthesizer_output: string;
  conclusion: string;
  confidence: string;
  what_changed?: string;
  strongest_evidence?: string;
  strongest_objection?: string;
  remaining_uncertainties?: string;
  next_question?: string;
  is_offline_fallback?: number;
  timestamp?: number;
}

export interface EvidenceItem {
  id: number;
  claim: string;
  source: string;
  source_url: string;
  source_type: string;
  is_primary: number;
  evidence_for: string;
  evidence_against: string;
  reliability_score: number;
  supports_hypothesis: string;
  challenges_hypothesis: string;
  confidence: string;
  cycle_num: number;
  timestamp: number;
}

export interface Proposition {
  code: string;
  statement: string;
  status: string;
  confidence: string;
  evidence_summary: string;
  key_objections: string;
}

export interface Worldview {
  name: string;
  score: number;
  status: string;
  explanatory_power: string;
  coherence: string;
  key_evidence: string;
  key_objections: string;
  plausibility?: number;
  coherence_score?: number;
  faith_sufficiency_score?: number;
  rank?: string;
  min_score?: number;
  max_score?: number;
  disconfirmation_criteria?: string;
  criteria_scores_json?: string;
}

export interface DebateTranscriptEntry {
  agent: "Agent A" | "Agent B" | "Adjudicator";
  role: string;
  round: number;
  content: string;
  citations?: string[];
  timestamp?: number;
}

export interface DebateSession {
  id: number;
  cycle_num: number;
  stage: string;
  question: string;
  rounds_count: number;
  transcript: DebateTranscriptEntry[] | string;
  agent_a_assessments?: any;
  agent_b_assessments?: any;
  concessions?: any;
  adjudication?: any;
  verdict: string;
  adjudicator_score: number;
  evidence_agreement_score: number;
  ai_agreement_score: number;
  final_confidence: string;
  agent_a_sources_count: number;
  agent_b_sources_count: number;
  total_sources_audited: number;
  created_at: number;
}

export interface DebateMetrics {
  total_debates: number;
  avg_rounds: number;
  avg_adjudicator_score: number;
  avg_evidence_agreement: number;
  avg_ai_agreement: number;
  total_sources_audited: number;
}

export interface QuestionItem {
  id: number;
  stage: string;
  question: string;
  status: "UNEXPLORED" | "ACTIVE" | "PARTIALLY_RESOLVED" | "RESOLVED" | "CONTESTED" | "INSUFFICIENT_EVIDENCE";
  times_investigated: number;
  last_investigated: number;
  confidence: string;
  supporting_evidence?: string;
  counterevidence?: string;
  open_questions?: string;
}

export interface QuestionsSummary {
  total_questions: number;
  explored_questions: number;
  unexplored_questions: number;
  resolved_questions: number;
  contested_questions: number;
}

