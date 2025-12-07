import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner } from '../components/Loading';
import { Monitor, TrendingUp, TrendingDown, Activity } from 'lucide-react';

interface MonitoringData {
  creator_username: string;
  posts_analyzed: number;
  comments_analyzed: number;
  sentiment_summary: {
    positive: number;
    neutral: number;
    negative: number;
  };
  main_topics: string[];
  key_keywords: string[];
  trend: 'up' | 'down' | 'stable';
  status: 'active' | 'inactive' | 'issues';
  last_update: string;
}

interface MonitoringHistory {
  date: string;
  sentiment_score: number;
  engagement_rate: number;
  posts_count: number;
}

export const Monitoramento: React.FC = () => {
  const [monitoringData, setMonitoringData] = useState<MonitoringData[]>([]);
  const [selectedCreator, setSelectedCreator] = useState<MonitoringData | null>(null);
  const [historyData, setHistoryData] = useState<MonitoringHistory[]>([]);
  const [loading, setLoading] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    creator_username: '',
    company_id: '',
  });

  useEffect(() => {
    loadMonitoringData();
  }, []);

  const loadMonitoringData = async () => {
    setLoading(true);
    try {
      // TODO: Implement API call to get all monitored creators
      // const response = await apiService.get('/api/v1/campaigns/monitored-creators');
      // setMonitoringData(response.data);

      // Mock data
      setMonitoringData([
        {
          creator_username: 'avril.lavine',
          posts_analyzed: 45,
          comments_analyzed: 1234,
          sentiment_summary: { positive: 78, neutral: 15, negative: 7 },
          main_topics: ['música', 'lifestyle', 'moda'],
          key_keywords: ['pop', 'dança', 'beleza'],
          trend: 'up',
          status: 'active',
          last_update: '2024-01-15T10:30:00Z',
        },
        {
          creator_username: 'fitness_girl',
          posts_analyzed: 32,
          comments_analyzed: 890,
          sentiment_summary: { positive: 82, neutral: 12, negative: 6 },
          main_topics: ['fitness', 'saúde', 'motivação'],
          key_keywords: ['academia', 'nutrição', 'bem-estar'],
          trend: 'stable',
          status: 'active',
          last_update: '2024-01-14T15:20:00Z',
        }
      ]);
    } catch {
      setError('Erro ao carregar dados de monitoramento');
    } finally {
      setLoading(false);
    }
  };

  const handleMonitorCreator = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.post('/api/v1/campaigns/monitor-creator', formData);
      // setMonitoringData([...monitoringData, response.data]);

      // Mock success
      const newMonitoring: MonitoringData = {
        creator_username: formData.creator_username,
        posts_analyzed: 0,
        comments_analyzed: 0,
        sentiment_summary: { positive: 0, neutral: 0, negative: 0 },
        main_topics: [],
        key_keywords: [],
        trend: 'stable',
        status: 'active',
        last_update: new Date().toISOString(),
      };
      setMonitoringData([...monitoringData, newMonitoring]);
      setFormData({ creator_username: '', company_id: '' });
    } catch {
      setError('Erro ao iniciar monitoramento');
    } finally {
      setLoading(false);
    }
  };

  const loadCreatorHistory = async () => {
    try {
      // TODO: Implement API call
      // const response = await apiService.get(`/api/v1/campaigns/monitor-creator/${creatorUsername}/history`);
      // setHistoryData(response.data);

      // Mock data
      setHistoryData([
        { date: '2024-01-01', sentiment_score: 75, engagement_rate: 8.5, posts_count: 3 },
        { date: '2024-01-08', sentiment_score: 78, engagement_rate: 9.2, posts_count: 4 },
        { date: '2024-01-15', sentiment_score: 82, engagement_rate: 8.8, posts_count: 3 },
      ]);
    } catch (err) {
      console.error('Erro ao carregar histórico:', err);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'inactive': return 'bg-gray-100 text-gray-800';
      case 'issues': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up': return <TrendingUp className="w-4 h-4 text-green-600" />;
      case 'down': return <TrendingDown className="w-4 h-4 text-red-600" />;
      default: return <Activity className="w-4 h-4 text-gray-600" />;
    }
  };

  if (loading && monitoringData.length === 0) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-red-100">
      <Header title="Monitoramento de Criadores" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Header Actions */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Monitoramento Ativo</h2>
            <p className="text-gray-600">Acompanhe o desempenho dos criadores contratados em tempo real</p>
          </div>
          <button
            onClick={() => setShowHistory(!showHistory)}
            className="bg-gradient-to-r from-amber-600 to-orange-600 text-white px-6 py-3 rounded-xl hover:from-amber-700 hover:to-orange-700 shadow-lg transform hover:scale-105 transition-all duration-200"
          >
            {showHistory ? 'Ocultar Histórico' : 'Mostrar Histórico'}
          </button>
        </div>

        {/* Add Creator Form */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
            <Monitor className="w-6 h-6 text-amber-600" />
            Adicionar Criador para Monitoramento
          </h3>
          <form onSubmit={handleMonitorCreator} className="flex gap-4">
            <input
              type="text"
              placeholder="Username do criador (ex: avril.lavine)"
              value={formData.creator_username}
              onChange={(e) => setFormData({ ...formData, creator_username: e.target.value })}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent transition-all"
              required
            />
            <input
              type="text"
              placeholder="ID da empresa"
              value={formData.company_id}
              onChange={(e) => setFormData({ ...formData, company_id: e.target.value })}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent transition-all"
              required
            />
            <button
              type="submit"
              disabled={loading}
              className="bg-gradient-to-r from-amber-600 to-orange-600 text-white px-6 py-3 rounded-lg hover:from-amber-700 hover:to-orange-700 disabled:opacity-50 flex items-center gap-2 shadow-lg transform hover:scale-105 transition-all duration-200"
            >
              <Monitor className="w-4 h-4" />
              {loading ? 'Adicionando...' : 'Monitorar'}
            </button>
          </form>
        </div>

        {/* Monitoring Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {monitoringData.map((creator) => (
            <div
              key={creator.creator_username}
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
            >
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">@{creator.creator_username}</h3>
                  <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium mt-1 ${getStatusColor(creator.status)}`}>
                    {creator.status === 'active' ? 'Ativo' : creator.status === 'inactive' ? 'Inativo' : 'Com Problemas'}
                  </span>
                </div>
                {getTrendIcon(creator.trend)}
              </div>

              {/* Stats */}
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600">{creator.posts_analyzed}</div>
                  <div className="text-sm text-gray-600">Posts Analisados</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">{creator.comments_analyzed}</div>
                  <div className="text-sm text-gray-600">Comentários</div>
                </div>
              </div>

              {/* Sentiment Summary */}
              <div className="mb-4">
                <h4 className="text-sm font-medium text-gray-900 mb-2">Sentimento Geral</h4>
                <div className="flex gap-2">
                  <div className="flex-1 bg-green-100 rounded-full h-2">
                    <div
                      className="bg-green-600 h-2 rounded-full"
                      style={{ width: `${creator.sentiment_summary.positive}%` }}
                    ></div>
                  </div>
                  <span className="text-xs text-gray-600">{creator.sentiment_summary.positive}%</span>
                </div>
              </div>

              {/* Topics */}
              <div className="mb-4">
                <h4 className="text-sm font-medium text-gray-900 mb-2">Tópicos Principais</h4>
                <div className="flex flex-wrap gap-1">
                  {creator.main_topics.slice(0, 3).map((topic, index) => (
                    <span key={index} className="bg-purple-100 text-purple-800 text-xs px-2 py-1 rounded">
                      {topic}
                    </span>
                  ))}
                </div>
              </div>

              {/* Last Update */}
              <div className="text-xs text-gray-500">
                Última atualização: {new Date(creator.last_update).toLocaleString()}
              </div>

              {/* Actions */}
              <div className="mt-4 flex gap-2">
                <button
                  onClick={() => {
                    setSelectedCreator(creator);
                    loadCreatorHistory();
                  }}
                  className="flex-1 bg-purple-600 text-white text-sm py-2 px-3 rounded hover:bg-purple-700"
                >
                  Ver Detalhes
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Creator Detail Modal */}
        {selectedCreator && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <h3 className="text-xl font-bold text-gray-900">@{selectedCreator.creator_username}</h3>
                  <button
                    onClick={() => setSelectedCreator(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </div>

              <div className="p-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  {/* Sentiment Breakdown */}
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-4">Análise de Sentimento</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-green-700">Positivo</span>
                        <span className="font-medium">{selectedCreator.sentiment_summary.positive}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div className="bg-green-600 h-2 rounded-full" style={{ width: `${selectedCreator.sentiment_summary.positive}%` }}></div>
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-sm text-gray-700">Neutro</span>
                        <span className="font-medium">{selectedCreator.sentiment_summary.neutral}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div className="bg-gray-600 h-2 rounded-full" style={{ width: `${selectedCreator.sentiment_summary.neutral}%` }}></div>
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-sm text-red-700">Negativo</span>
                        <span className="font-medium">{selectedCreator.sentiment_summary.negative}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div className="bg-red-600 h-2 rounded-full" style={{ width: `${selectedCreator.sentiment_summary.negative}%` }}></div>
                      </div>
                    </div>
                  </div>

                  {/* Topics and Keywords */}
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-4">Tópicos e Palavras-chave</h4>
                    <div className="space-y-4">
                      <div>
                        <h5 className="text-sm font-medium text-gray-700 mb-2">Tópicos Principais</h5>
                        <div className="flex flex-wrap gap-2">
                          {selectedCreator.main_topics.map((topic, index) => (
                            <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                              {topic}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div>
                        <h5 className="text-sm font-medium text-gray-700 mb-2">Palavras-chave</h5>
                        <div className="flex flex-wrap gap-2">
                          {selectedCreator.key_keywords.map((keyword, index) => (
                            <span key={index} className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm">
                              {keyword}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* History Chart */}
                {showHistory && historyData.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-4">Histórico de Performance</h4>
                    <div className="bg-gray-50 rounded-lg p-4">
                      <div className="space-y-4">
                        {historyData.map((item, index) => (
                          <div key={index} className="flex justify-between items-center py-2 border-b border-gray-200 last:border-b-0">
                            <div className="text-sm text-gray-600">
                              {new Date(item.date).toLocaleDateString()}
                            </div>
                            <div className="flex gap-6 text-sm">
                              <span>Sentimento: <strong>{item.sentiment_score}%</strong></span>
                              <span>Engajamento: <strong>{item.engagement_rate}%</strong></span>
                              <span>Posts: <strong>{item.posts_count}</strong></span>
                            </div>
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