export interface ScoreBreakdown {
  score: number;
  max: number;
  detail: string;
}

export interface Company {
  id: number;
  name: string;
  full_name: string | null;
  data_found: boolean;

  // 公司画像
  description: string | null;
  industry: string | null;
  headquarters: string | null;
  established_date: string | null;
  employee_count: string | null;
  founders: string[] | null;
  parent_company: string | null;
  legal_form: string | null;
  official_website: string | null;
  wikipedia_url: string | null;
  baike_url: string | null;

  // 百度百科独有
  legal_person: string | null;
  business_scope: string | null;
  english_name: string | null;
  funding_round: string | null;

  // 数据来源
  source: string | null;

  // 资本层级
  is_listed: boolean;
  stock_exchange: string | null;
  stock_code: string | null;

  // 评分
  health_score: number | null;
  score_breakdown: Record<string, ScoreBreakdown> | null;
  score_label: string | null;
  score_color: string | null;
  scraped_at: string | null;
}

export interface HistoryItem {
  id: number;
  query: string;
  searched_at: string;
  company_id: number | null;
  full_name: string | null;
  industry: string | null;
  health_score: number | null;
  score_label: string | null;
  score_color: string | null;
}
