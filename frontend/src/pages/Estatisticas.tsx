import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner } from '../components/Loading';
import { BarChart3, PieChart, TrendingUp, Users, MessageCircle } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart as RechartsPieChart, Pie, Cell } from 'recharts';

interface SentimentStats {
  analysis_id: string;
  influencer_username: string;
  positive_percentage: number;
  neutral_percentage: number;
  negative_percentage: number;
  total_comments: number;
  avg_sentiment_score: number;
}

interface SemanticStats {
  analysis_id: string;
  influencer_username: string;
  main_topics: string[];
  topic_frequency: Record<string, number>;
  keywords: string[];
  content_clusters: string[];
}

interface OverallStats {
  total_analyses: number;
  total_influencers: number;
  total_posts_analyzed: number;
  total_comments_analyzed: number;
  avg_engagement_rate: number;
  top_categories: Array<{ category: string; count: number }>;
  sentiment_distribution: {
    positive: number;
    neutral: number;
    negative: number;
  };
  monthly_trend: Array<{
    month: string;
    analyses: number;
    avg_sentiment: number;
  }>;
}

export const Estatisticas: React.FC = () => {
  const [stats, setStats] = useState<OverallStats | null>(null);
  const [sentimentStats, setSentimentStats] = useState<SentimentStats[]>([]);
  const [semanticStats, setSemanticStats] = useState<SemanticStats[]>([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'sentiment' | 'semantic'>('overview');

  type TabType = 'overview' | 'sentiment' | 'semantic';
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    setLoading(true);
    try {
      // TODO: Implement API calls
      // const overallResponse = await apiService.get('/api/v1/analysis/statistics/overview');
      // const sentimentResponse = await apiService.get('/api/v1/analysis/statistics/sentiment');
      // const semanticResponse = await apiService.get('/api/v1/analysis/statistics/semantic');

      // Mock data
      setStats({
        total_analyses: 45,
        total_influencers: 32,
        total_posts_analyzed: 1250,
        total_comments_analyzed: 15600,
        avg_engagement_rate: 8.7,
        top_categories: [
          { category: 'Lifestyle', count: 12 },
          { category: 'Fitness', count: 8 },
          { category: 'Beauty', count: 7 },
          { category: 'Food', count: 6 },
          { category: 'Fashion', count: 5 }
        ],
        sentiment_distribution: {
          positive: 68,
          neutral: 22,
          negative: 10
        },
        monthly_trend: [
          { month: 'Jan', analyses: 12, avg_sentiment: 75 },
          { month: 'Feb', analyses: 15, avg_sentiment: 78 },
          { month: 'Mar', analyses: 18, avg_sentiment: 82 }
        ]
      });

      setSentimentStats([
        {
          analysis_id: '1',
          influencer_username: 'avril.lavine',
          positive_percentage: 75,
          neutral_percentage: 20,
          negative_percentage: 5,
          total_comments: 450,
          avg_sentiment_score: 82
        },
        {
          analysis_id: '2',
          influencer_username: 'fitness_girl',
          positive_percentage: 68,
          neutral_percentage: 25,
          negative_percentage: 7,
          total_comments: 320,
          avg_sentiment_score: 78
        }
      ]);

      setSemanticStats([
        {
          analysis_id: '1',
          influencer_username: 'avril.lavine',
          main_topics: ['música', 'lifestyle', 'moda'],
          topic_frequency: { música: 45, lifestyle: 32, moda: 28 },
          keywords: ['pop', 'dança', 'beleza', 'estilo'],
          content_clusters: ['Entretenimento', 'Estilo de Vida', 'Beleza']
        }
      ]);
    } catch {
      setError('Erro ao carregar estatísticas');
    } finally {
      setLoading(false);
    }
  };

  const sentimentColors = ['#10b981', '#f59e0b', '#ef4444'];

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      <Header title="Estatísticas e Analytics" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Tab Navigation */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <div className="flex gap-2">
            {[
              { key: 'overview', label: 'Visão Geral', icon: BarChart3 },
              { key: 'sentiment', label: 'Análise de Sentimento', icon: PieChart },
              { key: 'semantic', label: 'Análise Semântica', icon: TrendingUp }
            ].map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                onClick={() => setActiveTab(key as TabType)}
                className={`flex items-center gap-3 px-6 py-3 rounded-lg font-medium text-sm transition-all duration-200 ${
                  activeTab === key
                    ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white shadow-lg transform scale-105'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                }`}
              >
                <Icon className="w-5 h-5" />
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Overview Tab */}
        {activeTab === 'overview' && stats && (
          <div className="space-y-8">
            {/* Key Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-lg p-6 text-white transform hover:scale-105 transition-all duration-200">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-white/20 rounded-lg">
                    <BarChart3 className="w-8 h-8" />
                  </div>
                  <div>
                    <div className="text-3xl font-bold">{formatNumber(stats.total_analyses)}</div>
                    <div className="text-purple-100 text-sm">Análises Realizadas</div>
                  </div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl shadow-lg p-6 text-white transform hover:scale-105 transition-all duration-200">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-white/20 rounded-lg">
                    <Users className="w-8 h-8" />
                  </div>
                  <div>
                    <div className="text-3xl font-bold">{formatNumber(stats.total_influencers)}</div>
                    <div className="text-blue-100 text-sm">Influenciadores</div>
                  </div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-lg p-6 text-white transform hover:scale-105 transition-all duration-200">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-white/20 rounded-lg">
                    <MessageCircle className="w-8 h-8" />
                  </div>
                  <div>
                    <div className="text-3xl font-bold">{formatNumber(stats.total_comments_analyzed)}</div>
                    <div className="text-green-100 text-sm">Comentários</div>
                  </div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-orange-500 to-orange-600 rounded-xl shadow-lg p-6 text-white transform hover:scale-105 transition-all duration-200">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-white/20 rounded-lg">
                    <TrendingUp className="w-8 h-8" />
                  </div>
                  <div>
                    <div className="text-3xl font-bold">{stats.avg_engagement_rate.toFixed(1)}%</div>
                    <div className="text-orange-100 text-sm">Engajamento Médio</div>
                  </div>
                </div>
              </div>
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Sentiment Distribution */}
              <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6">
                <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
                  <PieChart className="w-6 h-6 text-purple-600" />
                  Distribuição de Sentimento
                </h3>
                <ResponsiveContainer width="100%" height={300}>
                  <RechartsPieChart>
                    <Pie
                      data={[
                        { name: 'Positivo', value: stats.sentiment_distribution.positive },
                        { name: 'Neutro', value: stats.sentiment_distribution.neutral },
                        { name: 'Negativo', value: stats.sentiment_distribution.negative }
                      ]}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {sentimentColors.map((color, index) => (
                        <Cell key={`cell-${index}`} fill={color} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(value) => [`${value}%`, '']} />
                  </RechartsPieChart>
                </ResponsiveContainer>
                <div className="flex justify-center gap-6 mt-4">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                    <span className="text-sm font-medium text-gray-700">Positivo ({stats.sentiment_distribution.positive}%)</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
                    <span className="text-sm font-medium text-gray-700">Neutro ({stats.sentiment_distribution.neutral}%)</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                    <span className="text-sm font-medium text-gray-700">Negativo ({stats.sentiment_distribution.negative}%)</span>
                  </div>
                </div>
              </div>

              {/* Monthly Trend */}
              <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6">
                <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
                  <TrendingUp className="w-6 h-6 text-blue-600" />
                  Tendência Mensal
                </h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={stats.monthly_trend}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Line
                      type="monotone"
                      dataKey="avg_sentiment"
                      stroke="#8b5cf6"
                      strokeWidth={2}
                      name="Sentimento Médio (%)"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Top Categories */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Categorias</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={stats.top_categories}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="category" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#8b5cf6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Sentiment Tab */}
        {activeTab === 'sentiment' && (
          <div className="space-y-6">
            {sentimentStats.map((stat) => (
              <div key={stat.analysis_id} className="bg-white rounded-lg shadow-md p-6">
                <div className="flex justify-between items-center mb-6">
                  <h3 className="text-lg font-semibold text-gray-900">@{stat.influencer_username}</h3>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-purple-600">{stat.avg_sentiment_score}%</div>
                    <div className="text-sm text-gray-600">Score Médio</div>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-green-600">{stat.positive_percentage}%</div>
                    <div className="text-sm text-gray-600">Positivo</div>
                    <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                      <div className="bg-green-600 h-2 rounded-full" style={{ width: `${stat.positive_percentage}%` }}></div>
                    </div>
                  </div>

                  <div className="text-center">
                    <div className="text-3xl font-bold text-yellow-600">{stat.neutral_percentage}%</div>
                    <div className="text-sm text-gray-600">Neutro</div>
                    <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                      <div className="bg-yellow-600 h-2 rounded-full" style={{ width: `${stat.neutral_percentage}%` }}></div>
                    </div>
                  </div>

                  <div className="text-center">
                    <div className="text-3xl font-bold text-red-600">{stat.negative_percentage}%</div>
                    <div className="text-sm text-gray-600">Negativo</div>
                    <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                      <div className="bg-red-600 h-2 rounded-full" style={{ width: `${stat.negative_percentage}%` }}></div>
                    </div>
                  </div>
                </div>

                <div className="text-sm text-gray-600">
                  Total de comentários analisados: {stat.total_comments}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Semantic Tab */}
        {activeTab === 'semantic' && (
          <div className="space-y-6">
            {semanticStats.map((stat) => (
              <div key={stat.analysis_id} className="bg-white rounded-lg shadow-md p-6">
                <div className="flex justify-between items-center mb-6">
                  <h3 className="text-lg font-semibold text-gray-900">@{stat.influencer_username}</h3>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Main Topics */}
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Tópicos Principais</h4>
                    <div className="flex flex-wrap gap-2">
                      {stat.main_topics.map((topic, index) => (
                        <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                          {topic}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Keywords */}
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Palavras-chave</h4>
                    <div className="flex flex-wrap gap-2">
                      {stat.keywords.map((keyword, index) => (
                        <span key={index} className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm">
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Topic Frequency */}
                <div className="mt-6">
                  <h4 className="font-medium text-gray-900 mb-3">Frequência de Tópicos</h4>
                  <div className="space-y-2">
                    {Object.entries(stat.topic_frequency).map(([topic, frequency]) => (
                      <div key={topic} className="flex justify-between items-center">
                        <span className="text-sm text-gray-700">{topic}</span>
                        <div className="flex items-center gap-2">
                          <div className="w-24 bg-gray-200 rounded-full h-2">
                            <div
                              className="bg-purple-600 h-2 rounded-full"
                              style={{ width: `${(frequency / Math.max(...Object.values(stat.topic_frequency))) * 100}%` }}
                            ></div>
                          </div>
                          <span className="text-sm font-medium w-8">{frequency}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Content Clusters */}
                <div className="mt-6">
                  <h4 className="font-medium text-gray-900 mb-3">Clusters de Conteúdo</h4>
                  <div className="flex flex-wrap gap-2">
                    {stat.content_clusters.map((cluster, index) => (
                      <span key={index} className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm">
                        {cluster}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Helper function
const formatNumber = (num: number) => {
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
  if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
  return num.toString();
};