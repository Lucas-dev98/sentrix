import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner } from '../components/Loading';
import { User, Heart, MessageCircle, MapPin, Star, ExternalLink } from 'lucide-react';

interface Influencer {
  id: string;
  username: string;
  full_name: string;
  biography?: string;
  followers_count: number;
  following_count: number;
  posts_count: number;
  is_verified: boolean;
  is_business_account: boolean;
  external_url?: string;
  profile_pic_url?: string;
  location?: string;
  joined_date?: string;
  last_updated: string;
  engagement_rate?: number;
  avg_likes?: number;
  avg_comments?: number;
  top_categories?: string[];
  language: string;
  is_active: boolean;
}

interface InfluencerDetail extends Influencer {
  recent_posts: Array<{
    id: string;
    media_type: 'IMAGE' | 'VIDEO' | 'CAROUSEL_ALBUM';
    media_url: string;
    caption: string;
    likes: number;
    comments_count: number;
    timestamp: string;
    engagement_rate: number;
  }>;
  insights: {
    best_posting_times?: string[];
    audience_demographics?: Record<string, number>;
    content_performance?: {
      images: number;
      videos: number;
      carousels: number;
    };
  };
}

export const Influenciadores: React.FC = () => {
  const [influencers, setInfluencers] = useState<Influencer[]>([]);
  const [selectedInfluencer, setSelectedInfluencer] = useState<InfluencerDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [filter, setFilter] = useState<'all' | 'verified' | 'business' | 'active'>('all');

  type FilterType = 'all' | 'verified' | 'business' | 'active';

  useEffect(() => {
    loadInfluencers();
  }, []);

  const loadInfluencers = async () => {
    setLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.get('/api/v1/analysis/influencers');
      // setInfluencers(response.data);

      // Mock data
      setInfluencers([
        {
          id: '1',
          username: 'avril.lavine',
          full_name: 'Avril Lavigne',
          biography: 'Cantora, compositora e atriz canadense. Nova música em breve! 🎵',
          followers_count: 850000,
          following_count: 1200,
          posts_count: 1250,
          is_verified: true,
          is_business_account: true,
          external_url: 'https://avril.lavigne.com',
          profile_pic_url: 'https://example.com/avatar.jpg',
          location: 'Los Angeles, CA',
          joined_date: '2010-01-01',
          last_updated: '2024-01-15T10:30:00Z',
          engagement_rate: 12.5,
          avg_likes: 45000,
          avg_comments: 850,
          top_categories: ['Music', 'Lifestyle', 'Fashion'],
          language: 'en',
          is_active: true,
        },
        {
          id: '2',
          username: 'fitness_girl',
          full_name: 'Ana Silva',
          biography: 'Personal trainer | Nutricionista | Inspirando vidas saudáveis 💪🥗',
          followers_count: 125000,
          following_count: 450,
          posts_count: 890,
          is_verified: false,
          is_business_account: true,
          external_url: 'https://fitnessgirl.com',
          location: 'São Paulo, Brasil',
          joined_date: '2018-03-15',
          last_updated: '2024-01-14T15:20:00Z',
          engagement_rate: 8.2,
          avg_likes: 3200,
          avg_comments: 95,
          top_categories: ['Fitness', 'Nutrition', 'Lifestyle'],
          language: 'pt',
          is_active: true,
        }
      ]);
    } catch {
      setError('Erro ao carregar influenciadores');
    } finally {
      setLoading(false);
    }
  };

  const loadInfluencerDetail = async (influencerId: string) => {
    setDetailLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.get(`/api/v1/analysis/influencers/${influencerId}`);
      // setSelectedInfluencer(response.data);

      // Mock detailed data
      const influencer = influencers.find(i => i.id === influencerId);
      if (influencer) {
        const detailedInfluencer: InfluencerDetail = {
          ...influencer,
          recent_posts: [
            {
              id: '1',
              media_type: 'IMAGE',
              media_url: 'https://example.com/post1.jpg',
              caption: 'Novo single chegando em breve! 🎵✨ #NewMusic',
              likes: 125000,
              comments_count: 2340,
              timestamp: '2024-01-10T14:30:00Z',
              engagement_rate: 15.2,
            },
            {
              id: '2',
              media_type: 'VIDEO',
              media_url: 'https://example.com/post2.mp4',
              caption: 'Behind the scenes do videoclipe! 🎬',
              likes: 98000,
              comments_count: 1850,
              timestamp: '2024-01-08T12:15:00Z',
              engagement_rate: 12.8,
            }
          ],
          insights: {
            best_posting_times: ['14:00', '19:00', '21:00'],
            audience_demographics: {
              '18-24': 35,
              '25-34': 45,
              '35-44': 15,
              '45+': 5,
            },
            content_performance: {
              images: 65,
              videos: 25,
              carousels: 10,
            }
          }
        };
        setSelectedInfluencer(detailedInfluencer);
      }
    } catch (err) {
      console.error('Erro ao carregar detalhes:', err);
    } finally {
      setDetailLoading(false);
    }
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const filteredInfluencers = influencers.filter(influencer => {
    const matchesSearch = influencer.username.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         influencer.full_name.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesFilter = filter === 'all' ||
                         (filter === 'verified' && influencer.is_verified) ||
                         (filter === 'business' && influencer.is_business_account) ||
                         (filter === 'active' && influencer.is_active);

    return matchesSearch && matchesFilter;
  });

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-violet-50 via-purple-50 to-fuchsia-100">
      <Header title="Gerenciamento de Influenciadores" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Search and Filters */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <div className="flex flex-col md:flex-row gap-4">
            <div className="flex-1">
              <input
                type="text"
                placeholder="Buscar por username ou nome..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent transition-all"
              />
            </div>
            <div className="flex gap-2">
              {[
                { key: 'all', label: 'Todos' },
                { key: 'verified', label: 'Verificados' },
                { key: 'business', label: 'Business' },
                { key: 'active', label: 'Ativos' }
              ].map(({ key, label }) => (
                <button
                  key={key}
                  onClick={() => setFilter(key as FilterType)}
                  className={`px-6 py-3 rounded-lg text-sm font-medium whitespace-nowrap transition-all duration-200 ${
                    filter === key
                      ? 'bg-gradient-to-r from-violet-600 to-purple-600 text-white shadow-lg transform scale-105'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200 hover:scale-105'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Influencers Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredInfluencers.map((influencer) => (
            <div
              key={influencer.id}
              className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer"
              onClick={() => loadInfluencerDetail(influencer.id)}
            >
              <div className="flex items-start gap-4 mb-4">
                <div className="w-16 h-16 bg-gray-200 rounded-full flex items-center justify-center">
                  {influencer.profile_pic_url ? (
                    <img
                      src={influencer.profile_pic_url}
                      alt={influencer.username}
                      className="w-16 h-16 rounded-full object-cover"
                    />
                  ) : (
                    <User className="w-8 h-8 text-gray-400" />
                  )}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="text-lg font-semibold text-gray-900">@{influencer.username}</h3>
                    {influencer.is_verified && <Star className="w-4 h-4 text-blue-500 fill-current" />}
                  </div>
                  <p className="text-gray-600 text-sm mb-2">{influencer.full_name}</p>
                  {influencer.location && (
                    <div className="flex items-center gap-1 text-xs text-gray-500">
                      <MapPin className="w-3 h-3" />
                      {influencer.location}
                    </div>
                  )}
                </div>
              </div>

              {/* Stats */}
              <div className="grid grid-cols-3 gap-4 mb-4">
                <div className="text-center">
                  <div className="text-lg font-bold text-purple-600">{formatNumber(influencer.followers_count)}</div>
                  <div className="text-xs text-gray-600">Seguidores</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-bold text-blue-600">{influencer.engagement_rate?.toFixed(1)}%</div>
                  <div className="text-xs text-gray-600">Engajamento</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-bold text-green-600">{influencer.posts_count}</div>
                  <div className="text-xs text-gray-600">Posts</div>
                </div>
              </div>

              {/* Categories */}
              {influencer.top_categories && (
                <div className="mb-4">
                  <div className="flex flex-wrap gap-1">
                    {influencer.top_categories.slice(0, 3).map((category, index) => (
                      <span key={index} className="bg-purple-100 text-purple-800 text-xs px-2 py-1 rounded">
                        {category}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Account Type */}
              <div className="flex items-center justify-between text-xs text-gray-500">
                <span className={`px-2 py-1 rounded ${
                  influencer.is_business_account ? 'bg-blue-100 text-blue-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {influencer.is_business_account ? 'Business' : 'Pessoal'}
                </span>
                <span className={`px-2 py-1 rounded ${
                  influencer.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {influencer.is_active ? 'Ativo' : 'Inativo'}
                </span>
              </div>

              {/* Last Updated */}
              <div className="mt-4 text-xs text-gray-400">
                Atualizado: {new Date(influencer.last_updated).toLocaleString()}
              </div>
            </div>
          ))}
        </div>

        {filteredInfluencers.length === 0 && (
          <div className="text-center py-12">
            <User className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Nenhum influenciador encontrado</h3>
            <p className="text-gray-600">Tente ajustar os filtros ou termos de busca.</p>
          </div>
        )}

        {/* Influencer Detail Modal */}
        {selectedInfluencer && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-6xl w-full mx-4 max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <div className="flex items-center gap-4">
                    <div className="w-16 h-16 bg-gray-200 rounded-full flex items-center justify-center">
                      {selectedInfluencer.profile_pic_url ? (
                        <img
                          src={selectedInfluencer.profile_pic_url}
                          alt={selectedInfluencer.username}
                          className="w-16 h-16 rounded-full object-cover"
                        />
                      ) : (
                        <User className="w-8 h-8 text-gray-400" />
                      )}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="text-xl font-bold text-gray-900">@{selectedInfluencer.username}</h3>
                        {selectedInfluencer.is_verified && <Star className="w-5 h-5 text-blue-500 fill-current" />}
                      </div>
                      <p className="text-gray-600">{selectedInfluencer.full_name}</p>
                    </div>
                  </div>
                  <button
                    onClick={() => setSelectedInfluencer(null)}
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
                    {/* Profile Info */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">Informações do Perfil</h4>
                        <div className="space-y-3">
                          <div className="flex justify-between">
                            <span className="text-gray-600">Seguidores</span>
                            <span className="font-medium">{formatNumber(selectedInfluencer.followers_count)}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600">Seguindo</span>
                            <span className="font-medium">{formatNumber(selectedInfluencer.following_count)}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600">Posts</span>
                            <span className="font-medium">{selectedInfluencer.posts_count}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600">Engajamento</span>
                            <span className="font-medium">{selectedInfluencer.engagement_rate?.toFixed(1)}%</span>
                          </div>
                          {selectedInfluencer.joined_date && (
                            <div className="flex justify-between">
                              <span className="text-gray-600">Membro desde</span>
                              <span className="font-medium">{new Date(selectedInfluencer.joined_date).getFullYear()}</span>
                            </div>
                          )}
                        </div>
                      </div>

                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">Detalhes</h4>
                        <div className="space-y-3">
                          <div>
                            <span className="text-gray-600">Tipo de conta:</span>
                            <p className="font-medium">{selectedInfluencer.is_business_account ? 'Business' : 'Pessoal'}</p>
                          </div>
                          <div>
                            <span className="text-gray-600">Localização:</span>
                            <p className="font-medium">{selectedInfluencer.location || 'Não informado'}</p>
                          </div>
                          <div>
                            <span className="text-gray-600">Idioma:</span>
                            <p className="font-medium">{selectedInfluencer.language.toUpperCase()}</p>
                          </div>
                          {selectedInfluencer.external_url && (
                            <div>
                              <span className="text-gray-600">Website:</span>
                              <a
                                href={selectedInfluencer.external_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="font-medium text-purple-600 hover:underline flex items-center gap-1"
                              >
                                {selectedInfluencer.external_url}
                                <ExternalLink className="w-3 h-3" />
                              </a>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Biography */}
                    {selectedInfluencer.biography && (
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-2">Biografia</h4>
                        <p className="text-gray-700 bg-gray-50 p-3 rounded">{selectedInfluencer.biography}</p>
                      </div>
                    )}

                    {/* Categories */}
                    {selectedInfluencer.top_categories && (
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-2">Categorias Principais</h4>
                        <div className="flex flex-wrap gap-2">
                          {selectedInfluencer.top_categories.map((category, index) => (
                            <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                              {category}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Recent Posts */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-4">Posts Recentes</h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {selectedInfluencer.recent_posts.map((post) => (
                          <div key={post.id} className="border rounded-lg p-4">
                            <div className="flex items-start gap-3 mb-3">
                              <div className="w-12 h-12 bg-gray-200 rounded flex items-center justify-center text-xs">
                                {post.media_type === 'VIDEO' ? '🎥' : post.media_type === 'CAROUSEL_ALBUM' ? '📷' : '🖼️'}
                              </div>
                              <div className="flex-1">
                                <p className="text-gray-800 text-sm mb-2 line-clamp-3">{post.caption}</p>
                                <div className="flex gap-4 text-xs text-gray-600">
                                  <span className="flex items-center gap-1">
                                    <Heart className="w-3 h-3" />
                                    {formatNumber(post.likes)}
                                  </span>
                                  <span className="flex items-center gap-1">
                                    <MessageCircle className="w-3 h-3" />
                                    {formatNumber(post.comments_count)}
                                  </span>
                                  <span>{post.engagement_rate.toFixed(1)}% engajamento</span>
                                </div>
                                <div className="text-xs text-gray-500 mt-1">
                                  {new Date(post.timestamp).toLocaleString()}
                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Insights */}
                    {selectedInfluencer.insights && (
                      <div>
                        <h4 className="font-semibold text-gray-900 mb-4">Insights e Analytics</h4>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          {/* Demographics */}
                          <div className="bg-gray-50 rounded-lg p-4">
                            <h5 className="font-medium text-gray-800 mb-3">Demografia da Audiência</h5>
                            <div className="space-y-2">
                              {Object.entries(selectedInfluencer.insights.audience_demographics || {}).map(([age, percentage]) => (
                                <div key={age} className="flex justify-between text-sm">
                                  <span>{age} anos</span>
                                  <span>{percentage}%</span>
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Content Performance */}
                          <div className="bg-gray-50 rounded-lg p-4">
                            <h5 className="font-medium text-gray-800 mb-3">Performance por Tipo</h5>
                            <div className="space-y-2">
                              <div className="flex justify-between text-sm">
                                <span>Imagens</span>
                                <span>{selectedInfluencer.insights.content_performance?.images}%</span>
                              </div>
                              <div className="flex justify-between text-sm">
                                <span>Vídeos</span>
                                <span>{selectedInfluencer.insights.content_performance?.videos}%</span>
                              </div>
                              <div className="flex justify-between text-sm">
                                <span>Carrosséis</span>
                                <span>{selectedInfluencer.insights.content_performance?.carousels}%</span>
                              </div>
                            </div>
                          </div>

                          {/* Best Times */}
                          <div className="bg-gray-50 rounded-lg p-4">
                            <h5 className="font-medium text-gray-800 mb-3">Melhores Horários</h5>
                            <div className="space-y-2">
                              {selectedInfluencer.insights.best_posting_times?.map((time, index) => (
                                <div key={index} className="text-sm text-center bg-white px-2 py-1 rounded">
                                  {time}
                                </div>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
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