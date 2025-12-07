import { apiService } from './api';

export interface CreatorMetrics {
  creator_username: string;
  followers: number;
  engagement_rate: number;
  sentiment_score: number;
  sentiment_breakdown: {
    positive: number;
    neutral: number;
    negative: number;
  };
  audience_demographics?: Record<string, unknown>;
  top_topics?: string[];
  posting_frequency?: number;
  average_likes?: number;
  average_comments?: number;
}

export interface BrandProfile {
  brand_name: string;
  industry: string;
  target_audience?: string;
  brand_values?: string[];
  previous_collaborations?: string[];
}

export interface AIInsight {
  title: string;
  description: string;
  confidence: number;
  recommendation: string;
}

export interface AIAnalysisResult {
  creator_username: string;
  insights: AIInsight[];
  fit_score: number;
  recommendation: 'PERFECT_FIT' | 'GOOD_FIT' | 'CONSIDER' | 'NOT_SUITABLE';
  brand_alignment: Record<string, number>;
  suggested_collaboration_type?: string;
  risks: string[];
  opportunities: string[];
  custom_message: string;
}

export const aiAnalysisService = {
  // Analisar um criador para uma marca
  analyzeCreatorForBrand: (creator: CreatorMetrics, brand: BrandProfile) => {
    const payload = {
      creator,
      brand,
    };
    console.log('Enviando análise:', payload);
    return apiService.post<AIAnalysisResult>('/api/ai/analyze-creator', payload);
  },

  // Analisar múltiplos criadores em batch
  batchAnalyzeCreators: (requests: Array<{ creator: CreatorMetrics; brand: BrandProfile }>) =>
    apiService.post<AIAnalysisResult[]>('/api/ai/batch-analyze', requests),

  // Gerar relatório detalhado
  generateReport: (creator: CreatorMetrics, brand: BrandProfile, analysis_results: { fit_score: number; recommendation: string }) =>
    apiService.post<{ report: string; fit_score: number; recommendation: string; creator_username: string }>(
      '/api/ai/generate-report',
      { creator, brand, analysis_results }
    ),
};
