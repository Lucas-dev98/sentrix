import React, { useState } from 'react';
import { Header } from '../components/Header';
import { Search, Star, Users, Heart, MessageCircle, TrendingUp, Zap } from 'lucide-react';

interface DiscoveryResult {
  username: string;
  full_name: string;
  followers_count: number;
  engagement_rate: number;
  avg_likes: number;
  avg_comments: number;
  top_posts: Array<{
    id: string;
    likes: number;
    comments: number;
    caption: string;
  }>;
  categories: string[];
  location?: string;
  language: string;
  is_verified: boolean;
  compatibility_score?: number;
}

interface DiscoveryFilters {
  company_id: string;
  min_followers: number;
  max_followers: number;
  min_engagement_rate: number;
  categories: string[];
  location?: string;
  language: string;
}

export const Descoberta: React.FC = () => {
  const [creators, setCreators] = useState<DiscoveryResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedCreator, setSelectedCreator] = useState<DiscoveryResult | null>(null);

  const [filters, setFilters] = useState<DiscoveryFilters>({
    company_id: '',
    min_followers: 1000,
    max_followers: 500000,
    min_engagement_rate: 1.0,
    categories: [],
    language: 'pt',
  });

  const [searchQuery, setSearchQuery] = useState('');

  const categories = [
    'Lifestyle', 'Fitness', 'Beauty', 'Fashion', 'Food', 'Travel',
    'Technology', 'Gaming', 'Music', 'Art', 'Sports', 'Business'
  ];

  const handleDiscover = async () => {
    if (!filters.company_id.trim()) {
      setError('ID da empresa é obrigatório');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      // TODO: Implement API call
      // const response = await apiService.post('/api/v1/campaigns/discover-creators', filters);
      // setCreators(response.data);

      // Mock data
      setCreators([
        {
          username: 'fitness_lifestyle',
          full_name: 'Ana Silva',
          followers_count: 125000,
          engagement_rate: 4.2,
          avg_likes: 8500,
          avg_comments: 120,
          top_posts: [
            { id: '1', likes: 12000, comments: 180, caption: 'Treino matinal! 💪' },
            { id: '2', likes: 9500, comments: 95, caption: 'Alimentação saudável' }
          ],
          categories: ['Fitness', 'Lifestyle', 'Food'],
          location: 'São Paulo, Brasil',
          language: 'pt',
          is_verified: false,
          compatibility_score: 85,
        },
        {
          username: 'beauty_tips_br',
          full_name: 'Carla Santos',
          followers_count: 89000,
          engagement_rate: 3.8,
          avg_likes: 6200,
          avg_comments: 95,
          top_posts: [
            { id: '1', likes: 8500, comments: 120, caption: 'Skincare routine completa' },
            { id: '2', likes: 7200, comments: 85, caption: 'Maquiagem natural' }
          ],
          categories: ['Beauty', 'Lifestyle'],
          location: 'Rio de Janeiro, Brasil',
          language: 'pt',
          is_verified: true,
          compatibility_score: 78,
        }
      ]);
    } catch {
      setError('Erro ao descobrir criadores');
    } finally {
      setLoading(false);
    }
  };

  const handleSearchMultiple = async () => {
    if (!searchQuery.trim()) {
      setError('Digite usernames para pesquisar');
      return;
    }

    setSearching(true);
    setError(null);
    try {
      const usernames = searchQuery.split(',').map(u => u.trim()).filter(u => u);
      // TODO: Implement API call
      // const response = await apiService.post('/api/v1/instagram-public/search-multiple', { usernames });
      // setCreators(response.data);

      // Mock search results
      setCreators(creators.filter(c => usernames.includes(c.username)));
    } catch {
      setError('Erro na pesquisa');
    } finally {
      setSearching(false);
    }
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const toggleCategory = (category: string) => {
    setFilters(prev => ({
      ...prev,
      categories: prev.categories.includes(category)
        ? prev.categories.filter(c => c !== category)
        : [...prev.categories, category]
    }));
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-rose-50 via-pink-50 to-purple-100">
      <Header title="Descoberta de Criadores" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Search Section */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
            <Search className="w-6 h-6 text-rose-600" />
            Pesquisa Rápida
          </h3>
          <div className="flex gap-4">
            <input
              type="text"
              placeholder="Digite usernames separados por vírgula (ex: user1, user2, user3)"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-rose-500 focus:border-transparent transition-all"
            />
            <button
              onClick={handleSearchMultiple}
              disabled={searching}
              className="bg-gradient-to-r from-rose-600 to-pink-600 text-white px-6 py-3 rounded-lg hover:from-rose-700 hover:to-pink-700 disabled:opacity-50 flex items-center gap-2 shadow-lg transform hover:scale-105 transition-all duration-200"
            >
              <Search className="w-5 h-5" />
              {searching ? 'Pesquisando...' : 'Pesquisar'}
            </button>
          </div>
        </div>

        {/* Discovery Filters */}
        <div className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 mb-8">
          <h3 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
            <Zap className="w-6 h-6 text-purple-600" />
            Descoberta Inteligente
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">ID da Empresa</label>
              <input
                type="text"
                value={filters.company_id}
                onChange={(e) => setFilters({ ...filters, company_id: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all"
                placeholder="company-123"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Seguidores Mínimos</label>
              <input
                type="number"
                value={filters.min_followers}
                onChange={(e) => setFilters({ ...filters, min_followers: Number(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                min="100"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Seguidores Máximos</label>
              <input
                type="number"
                value={filters.max_followers}
                onChange={(e) => setFilters({ ...filters, max_followers: Number(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                min="1000"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Engajamento Mínimo (%)</label>
              <input
                type="number"
                step="0.1"
                value={filters.min_engagement_rate}
                onChange={(e) => setFilters({ ...filters, min_engagement_rate: Number(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                min="0.1"
              />
            </div>
          </div>

          {/* Categories */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">Categorias</label>
            <div className="flex flex-wrap gap-2">
              {categories.map((category) => (
                <button
                  key={category}
                  onClick={() => toggleCategory(category)}
                  className={`px-3 py-1 rounded-full text-sm border ${
                    filters.categories.includes(category)
                      ? 'bg-purple-600 text-white border-purple-600'
                      : 'bg-white text-gray-700 border-gray-300 hover:border-purple-400'
                  }`}
                >
                  {category}
                </button>
              ))}
            </div>
          </div>

          <button
            onClick={handleDiscover}
            disabled={loading}
            className="bg-purple-600 text-white px-6 py-2 rounded-md hover:bg-purple-700 disabled:opacity-50 flex items-center gap-2"
          >
            <Zap className="w-4 h-4" />
            {loading ? 'Descobrindo...' : 'Descobrir Criadores'}
          </button>
        </div>

        {/* Results */}
        {creators.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {creators.map((creator) => (
              <div
                key={creator.username}
                className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow cursor-pointer"
                onClick={() => setSelectedCreator(creator)}
              >
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="text-lg font-semibold text-gray-900">@{creator.username}</h3>
                      {creator.is_verified && <Star className="w-4 h-4 text-blue-500 fill-current" />}
                    </div>
                    <p className="text-gray-600">{creator.full_name}</p>
                  </div>
                  {creator.compatibility_score && (
                    <div className="text-right">
                      <div className="text-sm text-gray-600">Compatibilidade</div>
                      <div className="text-lg font-bold text-purple-600">{creator.compatibility_score}%</div>
                    </div>
                  )}
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="flex items-center gap-2">
                    <Users className="w-4 h-4 text-gray-400" />
                    <span className="text-sm">{formatNumber(creator.followers_count)}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-gray-400" />
                    <span className="text-sm">{creator.engagement_rate}%</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Heart className="w-4 h-4 text-gray-400" />
                    <span className="text-sm">{formatNumber(creator.avg_likes)}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <MessageCircle className="w-4 h-4 text-gray-400" />
                    <span className="text-sm">{formatNumber(creator.avg_comments)}</span>
                  </div>
                </div>

                {/* Categories */}
                <div className="mb-4">
                  <div className="flex flex-wrap gap-1">
                    {creator.categories.slice(0, 3).map((category, index) => (
                      <span key={index} className="bg-purple-100 text-purple-800 text-xs px-2 py-1 rounded">
                        {category}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Location */}
                {creator.location && (
                  <div className="text-xs text-gray-500">
                    📍 {creator.location}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Creator Detail Modal */}
        {selectedCreator && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <div className="flex items-center gap-3">
                    <div>
                      <h3 className="text-xl font-bold text-gray-900">@{selectedCreator.username}</h3>
                      <p className="text-gray-600">{selectedCreator.full_name}</p>
                    </div>
                    {selectedCreator.is_verified && <Star className="w-5 h-5 text-blue-500 fill-current" />}
                  </div>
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
                  {/* Stats */}
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-4">Estatísticas</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Seguidores</span>
                        <span className="font-medium">{formatNumber(selectedCreator.followers_count)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Taxa de Engajamento</span>
                        <span className="font-medium">{selectedCreator.engagement_rate}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Likes Médios</span>
                        <span className="font-medium">{formatNumber(selectedCreator.avg_likes)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Comentários Médios</span>
                        <span className="font-medium">{formatNumber(selectedCreator.avg_comments)}</span>
                      </div>
                      {selectedCreator.compatibility_score && (
                        <div className="flex justify-between">
                          <span className="text-gray-600">Compatibilidade</span>
                          <span className="font-medium text-purple-600">{selectedCreator.compatibility_score}%</span>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Categories and Location */}
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-4">Informações</h4>
                    <div className="space-y-3">
                      <div>
                        <span className="text-gray-600">Categorias:</span>
                        <div className="flex flex-wrap gap-2 mt-1">
                          {selectedCreator.categories.map((category, index) => (
                            <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                              {category}
                            </span>
                          ))}
                        </div>
                      </div>
                      {selectedCreator.location && (
                        <div>
                          <span className="text-gray-600">Localização:</span>
                          <p className="font-medium">{selectedCreator.location}</p>
                        </div>
                      )}
                      <div>
                        <span className="text-gray-600">Idioma:</span>
                        <p className="font-medium">{selectedCreator.language.toUpperCase()}</p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Top Posts */}
                <div>
                  <h4 className="font-semibold text-gray-900 mb-4">Posts em Destaque</h4>
                  <div className="space-y-4">
                    {selectedCreator.top_posts.map((post) => (
                      <div key={post.id} className="border rounded-lg p-4">
                        <p className="text-gray-800 mb-2">{post.caption}</p>
                        <div className="flex gap-4 text-sm text-gray-600">
                          <span className="flex items-center gap-1">
                            <Heart className="w-4 h-4" />
                            {formatNumber(post.likes)}
                          </span>
                          <span className="flex items-center gap-1">
                            <MessageCircle className="w-4 h-4" />
                            {formatNumber(post.comments)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};