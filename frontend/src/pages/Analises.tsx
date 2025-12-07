import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner } from '../components/Loading';
import { FileText, Calendar, User, TrendingUp, BarChart3, Download, Eye } from 'lucide-react';

type FilterType = 'all' | 'completed' | 'processing' | 'failed';

interface Analysis {
  id: string;
  influencer_username: string;
  analysis_type: 'sentiment' | 'semantic' | 'comprehensive';
  status: 'completed' | 'processing' | 'failed';
  created_at: string;
  completed_at?: string;
  results?: {
    sentiment_score?: number;
    engagement_rate?: number;
    top_topics?: string[];
    sentiment_breakdown?: {
      positive: number;
      neutral: number;
      negative: number;
    };
    recommendations?: string[];
  };
  posts_analyzed?: number;
  comments_analyzed?: number;
}

interface AnalysisDetail {
  analysis: Analysis;
  posts: Array<{
    id: string;
    content: string;
    likes: number;
    comments_count: number;
    sentiment_score: number;
    created_at: string;
  }>;
  comments: Array<{
    id: string;
    post_id: string;
    content: string;
    sentiment: 'positive' | 'neutral' | 'negative';
    created_at: string;
  }>;
}

export const Analises: React.FC = () => {
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<FilterType>('all');

  useEffect(() => {
    loadAnalyses();
  }, []);

  const loadAnalyses = async () => {
    setLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.get('/api/v1/analysis/analyses');
      // setAnalyses(response.data);

      // Mock data
      setAnalyses([
        {
          id: '1',
          influencer_username: 'avril.lavine',
          analysis_type: 'comprehensive',
          status: 'completed',
          created_at: '2024-01-15T10:30:00Z',
          completed_at: '2024-01-15T10:45:00Z',
          results: {
            sentiment_score: 82,
            engagement_rate: 12.5,
            top_topics: ['música', 'lifestyle', 'moda'],
            sentiment_breakdown: { positive: 82, neutral: 10, negative: 8 },
            recommendations: ['Aumentar frequência de posts', 'Focar em conteúdo musical']
          },
          posts_analyzed: 25,
          comments_analyzed: 450,
        },
        {
          id: '2',
          influencer_username: 'fitness_girl',
          analysis_type: 'sentiment',
          status: 'processing',
          created_at: '2024-01-15T11:00:00Z',
        },
        {
          id: '3',
          influencer_username: 'beauty_expert',
          analysis_type: 'semantic',
          status: 'failed',
          created_at: '2024-01-14T15:20:00Z',
        }
      ]);
    } catch {
      setError('Erro ao carregar análises');
    } finally {
      setLoading(false);
    }
  };

  const loadAnalysisDetail = async (analysisId: string) => {
    setDetailLoading(true);
    try {
      // TODO: Implement API calls
      // const analysisResponse = await apiService.get(`/api/v1/analysis/analyses/${analysisId}`);
      // const postsResponse = await apiService.get(`/api/v1/analysis/analyses/${analysisId}/posts`);
      // const commentsResponse = await apiService.get(`/api/v1/analysis/posts/${analysisId}/comments`);

      // Mock data
      const mockDetail: AnalysisDetail = {
        analysis: analyses.find(a => a.id === analysisId)!,
        posts: [
          {
            id: '1',
            content: 'Novo single chegando em breve! 🎵✨',
            likes: 12500,
            comments_count: 234,
            sentiment_score: 85,
            created_at: '2024-01-10T14:30:00Z',
          },
          {
            id: '2',
            content: 'Look de hoje: conforto e estilo 💅',
            likes: 8900,
            comments_count: 156,
            sentiment_score: 78,
            created_at: '2024-01-09T12:15:00Z',
          }
        ],
        comments: [
          {
            id: '1',
            post_id: '1',
            content: 'Mal posso esperar! Sua voz é incrível! 🎤',
            sentiment: 'positive',
            created_at: '2024-01-10T14:45:00Z',
          },
          {
            id: '2',
            post_id: '1',
            content: 'Que música linda, parabéns!',
            sentiment: 'positive',
            created_at: '2024-01-10T15:20:00Z',
          }
        ]
      };

      setSelectedAnalysis(mockDetail);
    } catch (err) {
      console.error('Erro ao carregar detalhes:', err);
    } finally {
      setDetailLoading(false);
    }
  };

  const exportAnalysis = (analysis: Analysis) => {
    // TODO: Implement export functionality
    const data = JSON.stringify(analysis, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `analise_${analysis.influencer_username}_${analysis.id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800';
      case 'processing': return 'bg-yellow-100 text-yellow-800';
      case 'failed': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed': return 'Concluída';
      case 'processing': return 'Processando';
      case 'failed': return 'Falhou';
      default: return status;
    }
  };

  const filteredAnalyses = analyses.filter(analysis => {
    if (filter === 'all') return true;
    return analysis.status === filter;
  });

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-blue-50 to-cyan-100">
      <Header title="Histórico de Análises" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Filters */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <div className="flex flex-wrap gap-4 items-center justify-between">
            <div>
              <h3 className="text-xl font-bold text-gray-900 mb-1">Filtros</h3>
              <p className="text-gray-600">Filtre as análises por status</p>
            </div>
            <div className="flex gap-2">
              {[
                { key: 'all', label: 'Todas' },
                { key: 'completed', label: 'Concluídas' },
                { key: 'processing', label: 'Processando' },
                { key: 'failed', label: 'Falharam' }
              ].map(({ key, label }) => (
                <button
                  key={key}
                  onClick={() => setFilter(key as FilterType)}
                  className={`px-6 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                    filter === key
                      ? 'bg-gradient-to-r from-indigo-600 to-blue-600 text-white shadow-lg transform scale-105'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200 hover:scale-105'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Analyses List */}
        <div className="space-y-6">
          {filteredAnalyses.map((analysis) => (
            <div
              key={analysis.id}
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
            >
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center gap-4">
                  <FileText className="w-8 h-8 text-purple-600" />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      Análise de @{analysis.influencer_username}
                    </h3>
                    <p className="text-gray-600 capitalize">{analysis.analysis_type}</p>
                  </div>
                </div>
                <div className="text-right">
                  <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium mb-2 ${getStatusColor(analysis.status)}`}>
                    {getStatusText(analysis.status)}
                  </span>
                  <div className="text-sm text-gray-500">
                    <Calendar className="w-4 h-4 inline mr-1" />
                    {new Date(analysis.created_at).toLocaleString()}
                  </div>
                </div>
              </div>

              {/* Analysis Summary */}
              {analysis.results && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <TrendingUp className="w-4 h-4 text-green-600" />
                      <span className="text-sm font-medium text-gray-700">Sentimento</span>
                    </div>
                    <div className="text-2xl font-bold text-green-600">
                      {analysis.results.sentiment_score}%
                    </div>
                  </div>

                  <div className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <BarChart3 className="w-4 h-4 text-blue-600" />
                      <span className="text-sm font-medium text-gray-700">Engajamento</span>
                    </div>
                    <div className="text-2xl font-bold text-blue-600">
                      {analysis.results.engagement_rate}%
                    </div>
                  </div>

                  <div className="bg-gray-50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <User className="w-4 h-4 text-purple-600" />
                      <span className="text-sm font-medium text-gray-700">Posts/Comentários</span>
                    </div>
                    <div className="text-lg font-bold text-purple-600">
                      {analysis.posts_analyzed}/{analysis.comments_analyzed}
                    </div>
                  </div>
                </div>
              )}

              {/* Topics */}
              {analysis.results?.top_topics && (
                <div className="mb-4">
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Tópicos Principais</h4>
                  <div className="flex flex-wrap gap-2">
                    {analysis.results.top_topics.map((topic, index) => (
                      <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Actions */}
              <div className="flex gap-3">
                <button
                  onClick={() => loadAnalysisDetail(analysis.id)}
                  disabled={analysis.status !== 'completed'}
                  className="bg-purple-600 text-white px-4 py-2 rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  <Eye className="w-4 h-4" />
                  Ver Detalhes
                </button>

                {analysis.status === 'completed' && (
                  <button
                    onClick={() => exportAnalysis(analysis)}
                    className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 flex items-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    Exportar
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>

        {filteredAnalyses.length === 0 && (
          <div className="text-center py-12">
            <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Nenhuma análise encontrada</h3>
            <p className="text-gray-600">As análises aparecerão aqui quando forem realizadas.</p>
          </div>
        )}

        {/* Analysis Detail Modal */}
        {selectedAnalysis && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-6xl w-full mx-4 max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <h3 className="text-xl font-bold text-gray-900">
                    Detalhes da Análise - @{selectedAnalysis.analysis.influencer_username}
                  </h3>
                  <button
                    onClick={() => setSelectedAnalysis(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </div>

              <div className="p-6">
                {detailLoading ? (
                  <LoadingSpinner />
                ) : (
                  <div className="space-y-6">
                    {/* Analysis Summary */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="bg-green-50 rounded-lg p-4">
                        <h4 className="font-medium text-green-800 mb-2">Sentimento Geral</h4>
                        <div className="text-3xl font-bold text-green-600">
                          {selectedAnalysis.analysis.results?.sentiment_score}%
                        </div>
                      </div>

                      <div className="bg-blue-50 rounded-lg p-4">
                        <h4 className="font-medium text-blue-800 mb-2">Taxa de Engajamento</h4>
                        <div className="text-3xl font-bold text-blue-600">
                          {selectedAnalysis.analysis.results?.engagement_rate}%
                        </div>
                      </div>

                      <div className="bg-purple-50 rounded-lg p-4">
                        <h4 className="font-medium text-purple-800 mb-2">Conteúdo Analisado</h4>
                        <div className="text-2xl font-bold text-purple-600">
                          {selectedAnalysis.posts.length} posts
                        </div>
                        <div className="text-sm text-purple-600">
                          {selectedAnalysis.comments.length} comentários
                        </div>
                      </div>
                    </div>

                    {/* Sentiment Breakdown */}
                    {selectedAnalysis.analysis.results?.sentiment_breakdown && (
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">Distribuição de Sentimento</h4>
                        <div className="grid grid-cols-3 gap-4">
                          <div className="text-center">
                            <div className="text-2xl font-bold text-green-600">
                              {selectedAnalysis.analysis.results.sentiment_breakdown.positive}%
                            </div>
                            <div className="text-sm text-gray-600">Positivo</div>
                          </div>
                          <div className="text-center">
                            <div className="text-2xl font-bold text-gray-600">
                              {selectedAnalysis.analysis.results.sentiment_breakdown.neutral}%
                            </div>
                            <div className="text-sm text-gray-600">Neutro</div>
                          </div>
                          <div className="text-center">
                            <div className="text-2xl font-bold text-red-600">
                              {selectedAnalysis.analysis.results.sentiment_breakdown.negative}%
                            </div>
                            <div className="text-sm text-gray-600">Negativo</div>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Posts */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-4">Posts Analisados</h4>
                      <div className="space-y-4">
                        {selectedAnalysis.posts.map((post) => (
                          <div key={post.id} className="border rounded-lg p-4">
                            <p className="text-gray-800 mb-2">{post.content}</p>
                            <div className="flex justify-between items-center text-sm text-gray-600">
                              <div className="flex gap-4">
                                <span>❤️ {post.likes}</span>
                                <span>💬 {post.comments_count}</span>
                                <span>😊 {post.sentiment_score}%</span>
                              </div>
                              <span>{new Date(post.created_at).toLocaleString()}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Comments Sample */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-4">Amostra de Comentários</h4>
                      <div className="space-y-2">
                        {selectedAnalysis.comments.slice(0, 10).map((comment) => (
                          <div key={comment.id} className="flex gap-3 p-3 bg-gray-50 rounded">
                            <span className={`text-sm px-2 py-1 rounded ${
                              comment.sentiment === 'positive' ? 'bg-green-100 text-green-800' :
                              comment.sentiment === 'negative' ? 'bg-red-100 text-red-800' :
                              'bg-gray-100 text-gray-800'
                            }`}>
                              {comment.sentiment === 'positive' ? '😊' :
                               comment.sentiment === 'negative' ? '😞' : '😐'}
                            </span>
                            <p className="text-gray-800 flex-1">{comment.content}</p>
                            <span className="text-xs text-gray-500">
                              {new Date(comment.created_at).toLocaleString()}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};