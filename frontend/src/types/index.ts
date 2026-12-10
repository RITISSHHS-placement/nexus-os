export interface User {
  id: number;
  email: string;
  username: string;
  display_name: string | null;
  avatar_url: string | null;
  role: string;
  enabled: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Mission {
  id: number;
  mission_id: string;
  objective: string;
  status: 'DRAFT' | 'PLANNING' | 'WAITING_APPROVAL' | 'RUNNING' | 'BLOCKED' | 'FAILED' | 'COMPLETED' | 'CANCELLED';
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  requires_approval: boolean;
  plan: string | null;
  final_report: string | null;
  total_tasks: number;
  completed_tasks: number;
  failed_tasks: number;
  created_at: string;
  updated_at: string;
}

export interface Task {
  id: number;
  task_id: string;
  name: string;
  description: string | null;
  status: 'PENDING' | 'ASSIGNED' | 'RUNNING' | 'WAITING_APPROVAL' | 'COMPLETED' | 'FAILED' | 'BLOCKED' | 'CANCELLED';
  assigned_agent_type: string | null;
  sequence_order: number;
  result: string | null;
  error: string | null;
  retry_count: number;
  started_at: string | null;
  completed_at: string | null;
}

export interface Agent {
  id: number;
  agent_id: string;
  name: string;
  type: string;
  description: string | null;
  enabled: boolean;
  max_risk_level: string;
  total_runs: number;
  successful_runs: number;
  failed_runs: number;
  avg_execution_time_ms: number;
  created_at: string;
}

export interface SecurityFinding {
  id: number;
  finding_id: string;
  severity: string;
  category: string;
  confidence: string | null;
  file_path: string | null;
  line_number: number | null;
  evidence: string | null;
  recommendation: string | null;
  status: string;
  scanner: string | null;
  created_at: string;
}

export interface Deployment {
  id: number;
  deployment_id: string;
  status: string;
  environment: string;
  image_tag: string | null;
  namespace: string | null;
  rollback_available: boolean;
  created_at: string;
}

export interface Incident {
  id: number;
  incident_id: string;
  severity: string;
  status: string;
  title: string;
  description: string | null;
  root_cause_analysis: string | null;
  remediation: string | null;
  detected_at: string;
  resolved_at: string | null;
}

export interface Approval {
  id: number;
  approval_id: string;
  status: string;
  risk_level: string;
  action_type: string;
  action_description: string;
  evidence: Record<string, unknown>;
  impact: Record<string, unknown>;
  requested_by: string | null;
  created_at: string;
}
