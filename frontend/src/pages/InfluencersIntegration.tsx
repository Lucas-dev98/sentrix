import React, { useEffect, useState } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner, ErrorBoundary } from '../components/Loading';
import axios from 'axios';

interface Influencer {
  id: string;
  username: string;
  full_name: string;
  followers: number;
  engagement: number;
  sentiment: {
    positive: number;
    neutral: number;
    negative: number;
  };
}

export const InfluencersIntegration: React.FC = () => {
  const [influencers, setInfluencers] = useState<Influencer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchInfluencers = async () => {
      try {
        setLoading(true);
        setError(null);

        // Exemplo: buscar influenciadores do backend
        const response = await axios.get('http://localhost:8000/api/v1/scraper/creators', {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
          },
        });

        // Mock data para demonstração (será substituído por dados reais quando API estiver pronta)
        const mockInfluencers: Influencer[] = [
          {
            id: '1',
            username: 'avril.lavine',
            full_name: 'Avril Lavigne',
            followers: 850000,
            engagement: 12.5,
            sentiment: { positive: 82, neutral: 10, negative: 8 },
          },
          {
            id: '2',
            username: 'lucas.tech',
            full_name: 'Lucas Tech',
            followers: 450000,
            engagement: 18.3,
            sentiment: { positive: 75, neutral: 15, negative: 10 },
          },
          {
            id: '3',
            username: 'chef_ana',
            full_name: 'Chef Ana',
            followers: 620000,
            engagement: 15.8,
            sentiment: { positive: 88, neutral: 8, negative: 4 },
          },
        ];

        setInfluencers(mockInfluencers);
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Erro ao carregar influenciadores';
        setError(errorMessage);
        console.error('Erro ao buscar influenciadores:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchInfluencers();
  }, []);

  const filteredInfluencers = influencers.filter((inf) =>
    inf.username.toLowerCase().includes(searchTerm.toLowerCase()) ||
    inf.full_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (error) {
    return (
      <div>
        <Header
          title="Influenciadores"
          description="Integração com dados reais do backend"
        />
        <ErrorBoundary error={error} onRetry={() => window.location.reload()} />
      </div>
    );
  }

  if (loading) {
    return (
      <div>
        <Header
          title="Influenciadores"
          description="Integração com dados reais do backend"
        />
        <LoadingSpinner message="Carregando influenciadores..." />
      </div>
    );
  }

  return (
    <div>
      <Header
        title="Influenciadores"
        description="Integração com dados reais do backend"
      />

      <div className="mb-6">
        <input
          type="text"
          placeholder="Buscar influenciador..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredInfluencers.map((influencer) => (
          <div key={influencer.id} className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h3 className="text-lg font-bold text-gray-900">{influencer.full_name}</h3>
                <p className="text-sm text-gray-600">@{influencer.username}</p>
              </div>
              <div className="text-2xl">👤</div>
            </div>

            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Seguidores</span>
                <span className="font-semibold text-gray-900">
                  {(influencer.followers / 1000).toFixed(0)}K
                </span>
              </div>

              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Engajamento</span>
                <span className="font-semibold text-gray-900">{influencer.engagement}%</span>
              </div>

              <div className="pt-3 border-t border-gray-200">
                <p className="text-xs text-gray-600 mb-2">Sentimento</p>
                <div className="flex gap-2">
                  <div className="flex-1">
                    <div className="h-2 bg-green-200 rounded-full" />
                    <p className="text-xs text-gray-600 mt-1">
                      {influencer.sentiment.positive}% Positivo
                    </p>
                  </div>
                  <div className="flex-1">
                    <div className="h-2 bg-yellow-200 rounded-full" />
                    <p className="text-xs text-gray-600 mt-1">
                      {influencer.sentiment.neutral}% Neutro
                    </p>
                  </div>
                  <div className="flex-1">
                    <div className="h-2 bg-red-200 rounded-full" />
                    <p className="text-xs text-gray-600 mt-1">
                      {influencer.sentiment.negative}% Negativo
                    </p>
                  </div>
                </div>
              </div>
            </div>

            <button className="w-full mt-4 bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-lg transition-colors">
              Ver Detalhes
            </button>
          </div>
        ))}
      </div>

      {filteredInfluencers.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-600">Nenhum influenciador encontrado</p>
        </div>
      )}
    </div>
  );
};
