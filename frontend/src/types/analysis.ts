export interface RoleSummary {
  role_id: number;
  role: string;
  impact: string;
  skill_gaps: string[];
  recommendations: string[];
}

export interface SkillGap {
  role_id: number;
  role: string;
  current_skills: string[];
  required_future_skills: string[];
  skill_gaps: string[];
}

export interface AnalysisSummary {
  process_id: number;
  process_name: string;
  executive_summary: string;
  automation: {
    overall_level: string;
    activities_analyzed: number;
  };
  workforce_impact: {
    roles_affected: number;
    high_impact_roles: number;
    medium_impact_roles: number;
    low_impact_roles: number;
  };
  skill_gaps: {
    total_gaps: number;
    high_priority_gaps: number;
  };
  reskilling: {
    recommendations: number;
  };
  roles: RoleSummary[];
  skill_gap_analysis?: SkillGap[];
}

export interface ActivityOpportunity {
  activity_id: number;
  activity: string;
  ai_capability: string;
  automation_potential: string;
  human_involvement: string;
  business_benefit: string;
  risk: string;
  role_impact: string;
  skill_impact: string[];
}

export interface ActivityAnalysisResponse {
  process_id: number;
  process_name: string;
  summary: string;
  opportunities: ActivityOpportunity[];
}

export interface Recommendation {
  role_id: number;
  role: string;
  skill: string;
  priority: string;
  recommendation: string;
  reason: string;
}
