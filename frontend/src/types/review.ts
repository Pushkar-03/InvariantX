export type FindingPriority = "High" | "Medium" | "Low" | "Informational";

export type VerificationStatus =
  | "Observed"
  | "Needs clarification"
  | "Recommendation proposed"
  | "Independently verified"
  | "Inconclusive";

export type StageState = "Pending" | "Running" | "Completed" | "Failed" | "Skipped";

export type ReviewStatus =
  | "pending"
  | "running"
  | "completed"
  | "partially_completed"
  | "failed";

export interface LLMStatus {
  provider: string;
  base_url: string;
  model: string;
  available: boolean;
  model_installed: boolean;
  message: string;
}

export interface CodeStatistics {
  total_lines: number;
  non_empty_lines: number;
  import_count: number;
  class_count: number;
  function_count: number;
  method_count: number;
  conditional_count: number;
  loop_count: number;
  call_count: number;
  assignment_count: number;
  exception_block_count: number;
  type_annotated_functions: number;
}

export interface ImportInfo {
  module: string;
  names: string[];
  alias?: string | null;
  is_from_import: boolean;
  line: number;
}

export interface ParameterInfo {
  name: string;
  annotation?: string | null;
  has_default: boolean;
  kind: string;
}

export interface FunctionInfo {
  name: string;
  parameters: ParameterInfo[];
  return_annotation?: string | null;
  return_statements_count: number;
  is_async: boolean;
  is_method: boolean;
  parent_class?: string | null;
  decorators: string[];
  start_line: number;
  end_line: number;
}

export interface ClassInfo {
  name: string;
  bases: string[];
  methods: FunctionInfo[];
  start_line: number;
  end_line: number;
}

export interface ExceptionHandlingInfo {
  handled_exceptions: string[];
  has_bare_except: boolean;
  has_finally: boolean;
  has_else: boolean;
  start_line: number;
  end_line: number;
}

export interface CodeContext {
  module_name: string;
  filename: string;
  syntax_valid: boolean;
  syntax_error?: string | null;
  imports: ImportInfo[];
  classes: ClassInfo[];
  functions: FunctionInfo[];
  conditionals: { kind: string; test_expression: string; line: number }[];
  loops: { kind: string; target?: string | null; line: number }[];
  calls: { callee: string; arg_count: number; keyword_names: string[]; line: number }[];
  assignments: { targets: string[]; kind: string; annotation?: string | null; line: number }[];
  exception_handlers: ExceptionHandlingInfo[];
  statistics: CodeStatistics;
  numbered_excerpt: string;
}

export interface RecommendationDetail {
  engineering_issue: string;
  defensive_improvement: string;
  refactoring_suggestion: string;
  corrective_example?: string | null;
  unit_test_scenarios: string[];
  expected_benefit: string;
  verification_label: string;
}

export interface Finding {
  finding_id: string;
  title: string;
  category: string;
  priority: FindingPriority;
  description: string;
  filename: string;
  start_line?: number | null;
  end_line?: number | null;
  supporting_evidence: string;
  relevant_business_requirement?: string | null;
  recommendation?: RecommendationDetail | null;
  verification_status: VerificationStatus;
  source_agent: string;
}

export interface AgentExecutionStatus {
  agent_name: string;
  status: StageState;
  started_at?: string | null;
  completed_at?: string | null;
  execution_duration?: number | null;
  error_message?: string | null;
  summary?: string | null;
}

export interface ReviewProgressResponse {
  review_id: string;
  review_status: ReviewStatus;
  current_stage: string;
  stages: AgentExecutionStatus[];
  errors: string[];
}

export interface ReviewSummary {
  overview: string;
  total_observations: number;
  observations_by_priority: Record<string, number>;
  observations_by_category: Record<string, number>;
  ai_analysis_available: boolean;
  analysis_limitations: string[];
}

export interface ReviewDetailResponse {
  id: string;
  filename: string;
  language: string;
  status: ReviewStatus;
  created_at: string;
  completed_at?: string | null;
  processing_duration?: number | null;
  business_requirements?: string | null;
  code_statistics?: CodeStatistics | null;
  code_context?: CodeContext | null;
  review_summary?: ReviewSummary | null;
  findings: Finding[];
  agent_executions: AgentExecutionStatus[];
}

export interface ReviewListItem {
  id: string;
  filename: string;
  language: string;
  status: ReviewStatus;
  created_at: string;
  completed_at?: string | null;
  processing_duration?: number | null;
  total_observations: number;
  high_priority_count: number;
}

export interface DashboardStatsResponse {
  total_reviews: number;
  completed_reviews: number;
  total_observations: number;
  reviews_requiring_attention: number;
  priority_distribution: Record<string, number>;
  category_distribution: Record<string, number>;
  recent_reviews: ReviewListItem[];
}

export interface ExampleItem {
  id: string;
  title: string;
  filename: string;
  description: string;
  business_requirements: string;
  source_code: string;
}
