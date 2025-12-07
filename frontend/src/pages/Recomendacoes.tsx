import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { ChevronDown, Star, Users } from 'lucide-react';
import { LoadingSpinner, SkeletonGrid, ErrorBoundary } from '../components/Loading';

interface Recommendation {
  id: string;
  name: string;
  handle: string;
  avatar: string;
  platform: string;
  platforms: string[];
  followers: number;
  engagement: number;
  score: number;
  compatibilityScore: number;
  status: 'available' | 'pending' | 'contacted';
  tags: string[];
  metrics: {
    alcance: number;
    sentimento: string;
    cpm: number;
  };
}

export const Recomendacoes: React.FC = () => {
  const [selectedRecommendation, setSelectedRecommendation] = useState<Recommendation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Simula carregamento de dados da API
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 2000);

    return () => clearTimeout(timer);
  }, []);

  if (error) {
    return (
      <div>
        <Header 
          title="Recomendações"
          description="Criadores recomendados para suas campanhas"
        />
        <ErrorBoundary error={error} onRetry={() => { setError(null); setLoading(true); }} />
      </div>
    );
  }

  if (loading) {
    return (
      <div>
        <Header 
          title="Recomendações"
          description="Criadores recomendados para suas campanhas"
        />
        <div className="mb-6 bg-white rounded-lg shadow-md p-6">
          <div className="space-y-3">
            {/* Filter skeletons */}
          </div>
        </div>
        <SkeletonGrid count={6} columns={3} />
      </div>
    );
  }

  const recommendations: Recommendation[] = [
    {
      id: '1',
      name: 'Gelado da Ana',
      handle: '@geladodaana',
      avatar: '👩‍🍳',
      platform: 'Instagram',
      platforms: ['Instagram', 'TikTok'],
      followers: 450000,
      engagement: 12.5,
      score: 92,
      compatibilityScore: 96,
      status: 'available',
      tags: ['Vida saudável com a marca', 'Audiência 18-24'],
      metrics: { alcance: 428, sentimento: 92, cpm: 88.10 },
    },
    {
      id: '2',
      name: 'Doces de Verão',
      handle: '@docesdeVerao',
      avatar: '🍰',
      platform: 'TikTok',
      platforms: ['TikTok'],
      followers: 320000,
engagement: 18.3,
      score: 85,
      compatibilityScore: 88,
      status: 'pending',
      tags: ['Comunidade sobre sorvetes', 'Audiência família'],
      metrics: { alcance: 428, sentimento: 85, cpm: 88.27 },
    },
    {
      id: '3',
      name: 'Lanche da Tarde',
      handle: '@lancheDatearde',
      avatar: '🍴',
      platform: 'Instagram',
      platforms: ['Instagram'],
      followers: 580000,
      engagement: 14.2,
      score: 88,
      compatibilityScore: 91,
      status: 'available',
      tags: ['Conteúdo compatibilidade é notório', 'Criadores'],
      metrics: { alcance: 428, sentimento: 88, cpm: 88.27 },
    },
    {
      id: '4',
      name: 'Família Gelada',
      handle: '@familiagelanda',
      avatar: '👨‍👩‍👧‍👦',
      platform: 'YouTube',
      platforms: ['YouTube', 'Instagram'],
      followers: 720000,
      engagement: 9.8,
      score: 82,
      compatibilityScore: 85,
      status: 'contacted',
      tags: ['Conteúdo compatibilidade é notório', 'Audiência famílias'],
      metrics: { alcance: 320, sentimento: 86, cpm: 88.24 },
    },
    {
      id: '5',
      name: 'Fit com Sorvete',
      handle: '@fitcomsorvete',
      avatar: '💪',
      platform: 'Instagram',
      platforms: ['Instagram', 'TikTok'],
      followers: 280000,
      engagement: 16.7,
      score: 79,
      compatibilityScore: 92,
      status: 'available',
      tags: ['Nutrição e bem-estar', 'Audiência 25-35'],
      metrics: { alcance: 280, sentimento: 79, cpm: 88.35 },
    },
    {
      id: '6',
      name: 'Família Gelada',
      handle: '@familiagelanda',
      avatar: '🍨',
      platform: 'TikTok',
      platforms: ['TikTok', 'Instagram'],
      followers: 310000,
      engagement: 11.2,
      score: 81,
      compatibilityScore: 87,
      status: 'pending',
      tags: ['Conteúdo compatibilidade é notório', 'Audiência'],
      metrics: { alcance: 310, sentimento: 81, cpm: 88.27 },
    },
  ];

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'available':
        return 'bg-blue-100 text-blue-800';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'contacted':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'available':
        return 'Não possui contrato';
      case 'pending':
        return 'Contato pendente de resposta';
      case 'contacted':
        return 'Contratado para esta campanha';
      default:
        return status;
    }
  };

  return (
    <div>
      <Header 
        title="Recomendações de criadores"
        description="Novos criadores alinhados à marca de sorvetes, com público e temas compatíveis."
      />

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-6">
        {/* Filters */}
        <div className="col-span-1 bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-bold mb-4 text-gray-900">Filtros avançados</h3>
          <p className="text-xs text-gray-600 mb-4">Refine a busca para sua marca de sorvetes.</p>

          <div className="space-y-4">
            <div>
              <label className="text-xs font-semibold text-gray-700">Nicho</label>
              <select className="w-full border rounded-lg px-3 py-2 mt-1 text-sm">
                <option>Comida 5</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-semibold text-gray-700">Localidade</label>
              <select className="w-full border rounded-lg px-3 py-2 mt-1 text-sm">
                <option>Brasil</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-semibold text-gray-700">Faixa etária de público</label>
              <select className="w-full border rounded-lg px-3 py-2 mt-1 text-sm">
                <option>18-24 anos</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-semibold text-gray-700">Plataforma</label>
              <select className="w-full border rounded-lg px-3 py-2 mt-1 text-sm">
                <option>Instagram • TikTok</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-semibold text-gray-700">Faixa de Followers (CPM utilizado)</label>
              <select className="w-full border rounded-lg px-3 py-2 mt-1 text-sm">
                <option>05.10 - 85.35</option>
              </select>
            </div>
          </div>

          <button className="w-full mt-6 px-4 py-2 border-2 border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-semibold text-sm">
            Limpar filtros
          </button>
        </div>

        {/* Recommendations Grid */}
        <div className="col-span-3">
          <div className="mb-4 flex justify-between items-center">
            <div>
              <h3 className="text-lg font-bold text-gray-900">Criadores recomendados</h3>
              <p className="text-xs text-gray-600">Que melhor combinam com a campanha atual</p>
            </div>
            <button className="bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-full font-semibold text-sm">
              0 criadores selecionados
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {recommendations.map((rec) => (
              <div
                key={rec.id}
                className="bg-white rounded-lg shadow-md p-4 border-l-4 border-purple-600 hover:shadow-lg transition"
              >
                {/* Header */}
                <div className="flex justify-between items-start mb-3">
                  <div className="flex items-center gap-2">
                    <div className="text-3xl">{rec.avatar}</div>
                    <div>
                      <h4 className="font-bold text-gray-900">{rec.name}</h4>
                      <p className="text-xs text-gray-600">{rec.handle}</p>
                    </div>
                  </div>
                </div>

                {/* Status Badge */}
                <div className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold mb-3 ${getStatusBadge(rec.status)}`}>
                  {getStatusLabel(rec.status)}
                </div>

                {/* Platforms */}
                <div className="flex gap-1 mb-3">
                  {rec.platforms.map((platform) => (
                    <span key={platform} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded">
                      {platform}
                    </span>
                  ))}
                </div>

                {/* Metrics */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 mb-3 text-xs">
                  <div className="bg-gray-50 p-2 rounded text-center">
                    <p className="font-semibold text-gray-900">{rec.followers.toLocaleString()}</p>
                    <p className="text-gray-600">Seguidores</p>
                  </div>
                  <div className="bg-gray-50 p-2 rounded text-center">
                    <p className="font-semibold text-gray-900">{rec.engagement}%</p>
                    <p className="text-gray-600">ER</p>
                  </div>
                  <div className="bg-gray-50 p-2 rounded text-center">
                    <p className="font-semibold text-gray-900">{rec.score}</p>
                    <p className="text-gray-600">Score</p>
                  </div>
                </div>

                {/* Compatibility */}
                <div className="mb-3 p-2 bg-purple-50 rounded-lg">
                  <p className="text-xs font-semibold text-purple-900 mb-1">Score de compatibilidade</p>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-2 bg-purple-200 rounded-full overflow-hidden">
                      <div className="h-full bg-purple-600" style={{ width: `${rec.compatibilityScore}%` }} />
                    </div>
                    <span className="text-xs font-bold text-purple-600">{rec.compatibilityScore}%</span>
                  </div>
                </div>

                {/* Tags */}
                <div className="mb-3 space-y-1">
                  {rec.tags.map((tag) => (
                    <p key={tag} className="text-xs text-purple-600 bg-purple-50 px-2 py-1 rounded">
                      • {tag}
                    </p>
                  ))}
                </div>

                {/* Metrics Table */}
                <div className="mb-3 text-xs">
                  <table className="w-full">
                    <tbody>
                      <tr className="border-b">
                        <td className="text-gray-600">Alcance</td>
                        <td className="text-right font-semibold">{rec.metrics.alcance}k</td>
                      </tr>
                      <tr className="border-b">
                        <td className="text-gray-600">Sentimento</td>
                        <td className="text-right font-semibold text-green-600">{rec.metrics.sentimento}%</td>
                      </tr>
                      <tr>
                        <td className="text-gray-600">CPM</td>
                        <td className="text-right font-semibold">R$ {rec.metrics.cpm}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>

                {/* Buttons */}
                <div className="flex gap-2">
                  <button className="flex-1 bg-purple-600 hover:bg-purple-700 text-white px-3 py-2 rounded-lg font-semibold text-xs">
                    Selecionar interesse
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Selected Section */}
          <div className="mt-6 bg-white rounded-lg shadow-md p-6">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-bold text-gray-900">Criadores selecionados</h3>
              <button className="text-purple-600 hover:text-purple-700 font-semibold text-sm">
                Exportar lista de criadores
              </button>
            </div>

            <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <p className="text-sm text-blue-900">
                <span className="font-semibold">+ 2.3M pessoas</span> de alcance estimado <br />
                <span className="font-semibold">+87% positivo</span> de sentimento médio estimado
              </p>
            </div>

            <button className="w-full bg-purple-600 hover:bg-purple-700 text-white px-4 py-3 rounded-lg font-semibold">
              Adicionar ó campanha Versão 2025
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
