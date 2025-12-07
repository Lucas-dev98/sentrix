import React, { useState } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner, ErrorBoundary } from '../components/Loading';
import { Zap, TrendingUp, AlertTriangle, CheckCircle, MessageCircle, Download, RefreshCw } from 'lucide-react';
import type { AIAnalysisResult, CreatorMetrics, BrandProfile } from '../services/aiAnalysis';
import { aiAnalysisService } from '../services/aiAnalysis';

export const AICreatorAnalysis: React.FC = () => {
  const [analysis, setAnalysis] = useState<AIAnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingReport, setLoadingReport] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(true);
  const [report, setReport] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    // Creator data
    creator_username: 'avril.lavine',
    followers: 850000,
    engagement_rate: 12.5,
    sentiment_score: 82,
    positive: 82,
    neutral: 10,
    negative: 8,
    top_topics: 'música, lifestyle, moda',
    posting_frequency: 4,

    // Brand data
    brand_name: 'Inbazz Sorvetes',
    industry: 'Food & Beverage',
    target_audience: 'Jovens adultos 18-35',
    brand_values: 'qualidade, sustentabilidade, diversão',
  });

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const creator: CreatorMetrics = {
        creator_username: formData.creator_username,
        followers: Number(formData.followers),
        engagement_rate: Number(formData.engagement_rate),
        sentiment_score: Number(formData.sentiment_score),
        sentiment_breakdown: {
          positive: Number(formData.positive),
          neutral: Number(formData.neutral),
          negative: Number(formData.negative),
        },
        top_topics: formData.top_topics.split(',').map((t) => t.trim()),
        posting_frequency: Number(formData.posting_frequency),
      };

      const brand: BrandProfile = {
        brand_name: formData.brand_name,
        industry: formData.industry,
        target_audience: formData.target_audience,
        brand_values: formData.brand_values.split(',').map((v) => v.trim()),
      };

      const response = await aiAnalysisService.analyzeCreatorForBrand(creator, brand);
      setAnalysis(response.data);
      setShowForm(false);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao analisar criador';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateReport = async () => {
    if (!analysis) return;
    
    setLoadingReport(true);
    setError(null);

    try {
      const creator: CreatorMetrics = {
        creator_username: formData.creator_username,
        followers: Number(formData.followers),
        engagement_rate: Number(formData.engagement_rate),
        sentiment_score: Number(formData.sentiment_score),
        sentiment_breakdown: {
          positive: Number(formData.positive),
          neutral: Number(formData.neutral),
          negative: Number(formData.negative),
        },
        top_topics: formData.top_topics.split(',').map((t) => t.trim()),
        posting_frequency: Number(formData.posting_frequency),
      };

      const brand: BrandProfile = {
        brand_name: formData.brand_name,
        industry: formData.industry,
        target_audience: formData.target_audience,
        brand_values: formData.brand_values.split(',').map((v) => v.trim()),
      };

      const response = await aiAnalysisService.generateReport(creator, brand, {
        fit_score: analysis.fit_score,
        recommendation: analysis.recommendation,
      });
      
      setReport(response.data.report);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao gerar relatório';
      setError(errorMessage);
    } finally {
      setLoadingReport(false);
    }
  };

  const downloadReport = () => {
    if (!report) return;
    
    const element = document.createElement('a');
    const file = new Blob([report], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = `analise_${analysis?.creator_username}_${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const getRecommendationColor = (recommendation: string) => {
    switch (recommendation) {
      case 'PERFECT_FIT':
        return 'bg-green-100 border-green-300 text-green-800';
      case 'GOOD_FIT':
        return 'bg-blue-100 border-blue-300 text-blue-800';
      case 'CONSIDER':
        return 'bg-yellow-100 border-yellow-300 text-yellow-800';
      case 'NOT_SUITABLE':
        return 'bg-red-100 border-red-300 text-red-800';
      default:
        return 'bg-gray-100 border-gray-300 text-gray-800';
    }
  };

  const getRecommendationLabel = (recommendation: string) => {
    switch (recommendation) {
      case 'PERFECT_FIT':
        return '🌟 Match Perfeito';
      case 'GOOD_FIT':
        return '👍 Bom Match';
      case 'CONSIDER':
        return '🤔 Considerar';
      case 'NOT_SUITABLE':
        return '❌ Não Recomendado';
      default:
        return recommendation;
    }
  };

  if (loading) {
    return (
      <div>
        <Header
          title="Análise IA de Criadores"
          description="Análise inteligente de compatibilidade com IA"
        />
        <LoadingSpinner message="Analisando criador com IA..." />
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <Header
          title="Análise IA de Criadores"
          description="Análise inteligente de compatibilidade com IA"
        />
        <ErrorBoundary
          error={error}
          onRetry={() => {
            setError(null);
            setShowForm(true);
          }}
        />
      </div>
    );
  }

  if (analysis && !showForm) {
    return (
      <div className="space-y-6">
        <Header
          title={`Análise de @${analysis.creator_username}`}
          description="Resultado da análise com IA"
        />

        {/* Resultado Principal */}
        <div className={`border-2 rounded-lg p-8 ${getRecommendationColor(analysis.recommendation)}`}>
          <div className="flex items-start justify-between mb-4">
            <div>
              <h2 className="text-3xl font-bold mb-2">{getRecommendationLabel(analysis.recommendation)}</h2>
              <p className="text-lg opacity-90">{analysis.custom_message}</p>
            </div>
            <div className="text-right">
              <div className="text-5xl font-bold">{analysis.fit_score.toFixed(0)}</div>
              <p className="text-sm opacity-75">Fit Score</p>
            </div>
          </div>
        </div>

        {/* Grid de Informações */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Colaboração Sugerida */}
          {analysis.suggested_collaboration_type && (
            <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-600">
              <h3 className="font-bold text-gray-900 mb-2 flex items-center gap-2">
                <Zap className="w-5 h-5 text-purple-600" />
                Tipo de Colaboração
              </h3>
              <p className="text-2xl font-bold text-purple-600">{analysis.suggested_collaboration_type}</p>
            </div>
          )}

          {/* Insights */}
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-600">
            <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
              <MessageCircle className="w-5 h-5 text-blue-600" />
              Insights ({analysis.insights.length})
            </h3>
            <div className="space-y-2">
              {analysis.insights.slice(0, 3).map((insight, idx) => (
                <div key={idx} className="text-sm">
                  <p className="font-semibold text-gray-800">{insight.title}</p>
                  <p className="text-gray-600 text-xs">{(insight.confidence * 100).toFixed(0)}% confiança</p>
                </div>
              ))}
            </div>
          </div>

          {/* Riscos */}
          {analysis.risks.length > 0 && (
            <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-600">
              <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-red-600" />
                Riscos ({analysis.risks.length})
              </h3>
              <ul className="text-sm text-gray-600 space-y-1">
                {analysis.risks.map((risk, idx) => (
                  <li key={idx}>• {risk.replace(/^⚠️\s+/, '')}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Alinhamento com Marca */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="font-bold text-lg text-gray-900 mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-purple-600" />
            Alinhamento com Marca
          </h3>
          <div className="space-y-4">
            {Object.entries(analysis.brand_alignment).map(([category, score]) => (
              <div key={category}>
                <div className="flex justify-between mb-1">
                  <span className="text-sm font-medium text-gray-700 capitalize">{category}</span>
                  <span className="text-sm font-bold text-purple-600">{score.toFixed(0)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-gradient-to-r from-purple-600 to-cyan-500 h-2 rounded-full transition-all"
                    style={{ width: `${score}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Oportunidades */}
        {analysis.opportunities.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-bold text-lg text-gray-900 mb-4 flex items-center gap-2">
              <CheckCircle className="w-5 h-5 text-green-600" />
              Oportunidades
            </h3>
            <div className="space-y-2">
              {analysis.opportunities.map((opp, idx) => (
                <p key={idx} className="text-gray-700">
                  {opp}
                </p>
              ))}
            </div>
          </div>
        )}

        {/* Insights Detalhados */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="font-bold text-lg text-gray-900 mb-4">Insights Detalhados</h3>
          <div className="space-y-4">
            {analysis.insights.map((insight, idx) => (
              <div key={idx} className="border-l-4 border-cyan-500 pl-4 py-2">
                <h4 className="font-semibold text-gray-900">{insight.title}</h4>
                <p className="text-gray-600 text-sm mt-1">{insight.description}</p>
                <div className="flex justify-between items-center mt-2">
                  <span className="text-xs text-gray-500">Confiança: {(insight.confidence * 100).toFixed(0)}%</span>
                  <span className="text-xs bg-cyan-100 text-cyan-800 px-2 py-1 rounded">
                    {insight.recommendation}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Relatório */}
        {report && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-bold text-lg text-gray-900 mb-4">📄 Relatório Completo</h3>
            <div className="bg-gray-50 p-4 rounded-lg max-h-96 overflow-y-auto whitespace-pre-wrap font-mono text-sm text-gray-700">
              {report}
            </div>
            <button
              onClick={downloadReport}
              className="mt-4 flex items-center gap-2 bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-lg transition-colors"
            >
              <Download className="w-5 h-5" />
              Baixar Relatório
            </button>
          </div>
        )}

        {/* Botões de Ação */}
        <div className="flex gap-3">
          {!report && (
            <button
              onClick={handleGenerateReport}
              disabled={loadingReport}
              className="flex-1 flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-3 px-4 rounded-lg transition-colors"
            >
              {loadingReport ? (
                <>
                  <RefreshCw className="w-5 h-5 animate-spin" />
                  Gerando...
                </>
              ) : (
                <>
                  <Download className="w-5 h-5" />
                  Gerar Relatório PDF
                </>
              )}
            </button>
          )}
          <button
            onClick={() => {
              setShowForm(true);
              setAnalysis(null);
              setReport(null);
            }}
            className="flex-1 bg-purple-600 hover:bg-purple-700 text-white font-medium py-3 px-4 rounded-lg transition-colors"
          >
            ← Fazer Nova Análise
          </button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <Header
        title="Análise IA de Criadores"
        description="Análise inteligente de compatibilidade com IA"
      />

      <div className="bg-white rounded-lg shadow-md p-8 max-w-4xl">
        <form onSubmit={handleAnalyze} className="space-y-6">
          {/* Dados do Criador */}
          <div>
            <h3 className="text-lg font-bold text-gray-900 mb-4">📊 Dados do Criador</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
                <input
                  type="text"
                  value={formData.creator_username}
                  onChange={(e) => setFormData({ ...formData, creator_username: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Seguidores</label>
                <input
                  type="number"
                  value={formData.followers}
                  onChange={(e) => setFormData({ ...formData, followers: parseInt(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Engajamento (%)</label>
                <input
                  type="number"
                  step="0.1"
                  value={formData.engagement_rate}
                  onChange={(e) => setFormData({ ...formData, engagement_rate: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Sentimento Geral (0-100)</label>
                <input
                  type="number"
                  value={formData.sentiment_score}
                  onChange={(e) => setFormData({ ...formData, sentiment_score: parseInt(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>
            </div>

            <div className="mt-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">Análise de Sentimento</label>
              <div className="grid grid-cols-3 gap-2">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Positivo (%)</label>
                  <input
                    type="number"
                    value={formData.positive}
                    onChange={(e) => setFormData({ ...formData, positive: parseInt(e.target.value) })}
                    className="w-full px-2 py-2 border border-green-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Neutro (%)</label>
                  <input
                    type="number"
                    value={formData.neutral}
                    onChange={(e) => setFormData({ ...formData, neutral: parseInt(e.target.value) })}
                    className="w-full px-2 py-2 border border-yellow-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Negativo (%)</label>
                  <input
                    type="number"
                    value={formData.negative}
                    onChange={(e) => setFormData({ ...formData, negative: parseInt(e.target.value) })}
                    className="w-full px-2 py-2 border border-red-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-red-500"
                  />
                </div>
              </div>
            </div>

            <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tópicos (separados por vírgula)</label>
                <input
                  type="text"
                  value={formData.top_topics}
                  onChange={(e) => setFormData({ ...formData, top_topics: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Frequência de Posts (por semana)</label>
                <input
                  type="number"
                  step="0.5"
                  value={formData.posting_frequency}
                  onChange={(e) => setFormData({ ...formData, posting_frequency: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>
            </div>
          </div>

          {/* Dados da Marca */}
          <div className="border-t pt-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">🏢 Dados da Marca</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nome da Marca</label>
                <input
                  type="text"
                  value={formData.brand_name}
                  onChange={(e) => setFormData({ ...formData, brand_name: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Indústria</label>
                <input
                  type="text"
                  value={formData.industry}
                  onChange={(e) => setFormData({ ...formData, industry: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Público-Alvo</label>
                <input
                  type="text"
                  value={formData.target_audience}
                  onChange={(e) => setFormData({ ...formData, target_audience: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Valores da Marca (separados por vírgula)</label>
                <input
                  type="text"
                  value={formData.brand_values}
                  onChange={(e) => setFormData({ ...formData, brand_values: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>
            </div>
          </div>

          <button
            type="submit"
            className="w-full bg-gradient-to-r from-purple-600 to-cyan-500 hover:from-purple-700 hover:to-cyan-600 text-white font-bold py-3 px-4 rounded-lg transition-all text-lg"
          >
            🤖 Analisar com IA
          </button>
        </form>
      </div>
    </div>
  );
};
