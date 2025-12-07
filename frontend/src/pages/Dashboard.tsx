import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { CampaignCard } from '../components/CampaignCard';
import { CreatorCard } from '../components/CreatorCard';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { LoadingSpinner, SkeletonCard, SkeletonTable, SkeletonGrid, ErrorBoundary } from '../components/Loading';
import { useSearchCreators } from '../hooks/useApi';

interface Campaign {
  name: string;
  segment: string;
  creators: number;
  posts: number;
  sentiment: number;
  sentimentType: 'positive' | 'neutral' | 'negative';
}

interface Creator {
  name: string;
  platform: string;
  handle: string;
  category: string[];
  score: number;
}

export const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  // Exemplo de hook para buscar dados de criadores da API
  // const { loading: searchLoading, error: searchError, search } = useSearchCreators();

  // Simula carregamento de dados da API
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 1200);

    return () => clearTimeout(timer);

    // Para usar dados reais da API, descomente e ajuste:
    // const fetchData = async () => {
    //   try {
    //     const result = await search(['avril.lavine', 'lucas.tech', 'chef.ana']);
    //     console.log('Criadores encontrados:', result);
    //   } catch (err) {
    //     setError('Erro ao buscar criadores');
    //   }
    // };
    // fetchData();
  }, []);

  if (error) {
    return (
      <div>
        <Header 
          title="Dashboard"
          description="Resumo de campanhas e criadores"
        />
        <ErrorBoundary error={error} onRetry={() => { setError(null); setLoading(true); }} />
      </div>
    );
  }

  if (loading) {
    return (
      <div>
        <Header 
          title="Dashboard"
          description="Resumo de campanhas e criadores"
        />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <SkeletonCard />
          <SkeletonCard />
        </div>
        <SkeletonGrid count={3} columns={3} />
        <div className="mt-8">
          <SkeletonTable rows={4} columns={3} />
        </div>
      </div>
    );
  }

  const campaigns: Campaign[] = [
    {
      name: 'Versão de Sorvete',
      segment: 'Alimentos & bebidas',
      creators: 5,
      posts: 18,
      sentiment: 78,
      sentimentType: 'positive',
    },
    {
      name: 'Lançamento Zero Açúcar',
      segment: 'Saúde & bem-estar',
      creators: 3,
      posts: 9,
      sentiment: 62,
      sentimentType: 'neutral',
    },
    {
      name: 'Combo Família',
      segment: 'Promoções',
      creators: 4,
      posts: 12,
      sentiment: 83,
      sentimentType: 'positive',
    },
    {
      name: 'Sorvete nas Férias',
      segment: 'Família & lifestyle',
      creators: 6,
      posts: 21,
      sentiment: 24,
      sentimentType: 'negative',
    },
  ];

  const creators: Creator[] = [
    {
      name: 'Avril Lavine',
      platform: 'Instagram',
      handle: 'avril.lavine',
      category: ['Lifestyle', 'Gen Z'],
      score: 92,
    },
    {
      name: 'Lucas Tech',
      platform: 'TikTok',
      handle: 'lucas.tech',
      category: ['Tecnologia', 'Brasil'],
      score: 86,
    },
    {
      name: 'Chef Ana',
      platform: 'YouTube',
      handle: 'chef.ana',
      category: ['Culinária', 'Famílias'],
      score: 88,
    },
  ];

  const sentimentData = [
    { name: 'Positivos', value: 68 },
    { name: 'Neutros', value: 20 },
    { name: 'Negativos', value: 12 },
  ];

  const colors = ['#10b981', '#f59e0b', '#ef4444'];

  return (
    <div>
      <Header 
        title="Visão geral das campanhas"
        description="Acompanhe performance, sentimento e oportunidades com criadores."
      />

      {/* Recent Campaigns */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-900">Campanhas recentes</h2>
          <button className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg font-semibold">
            4 campanhas ativas
          </button>
        </div>

        <p className="text-gray-600 mb-4">
          Compare resultados, sentimento médio e colabore com criadores em destaque.
        </p>

        <table className="w-full">
          <thead>
            <tr className="border-b-2 border-gray-200">
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Campanha</th>
              <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Segmento</th>
              <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Criadores</th>
              <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Posts</th>
              <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Sentimento médio</th>
              <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Ações</th>
            </tr>
          </thead>
          <tbody>
            {campaigns.map((campaign, idx) => (
              <CampaignCard key={idx} {...campaign} />
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Creators */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Criadores em destaque</h2>
            <a href="#" className="text-purple-600 hover:text-purple-700 font-semibold">
              Ver ranking →
            </a>
          </div>

          <p className="text-gray-600 mb-6">
            Fit alto com a marca e sentimento positivo recente.
          </p>

          <div className="space-y-4">
            {creators.map((creator, idx) => (
              <CreatorCard key={idx} {...creator} />
            ))}
          </div>
        </div>

        {/* Sentiment Summary */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Resumo de sentimento</h2>
            <button className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-full text-sm font-semibold">
              Baseado em 12.450 comentários
            </button>
          </div>

          <p className="text-gray-600 mb-6">
            Distribuição dos comentários e principais palavras-chave.
          </p>

          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={sentimentData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={80}
                paddingAngle={2}
                dataKey="value"
              >
                {sentimentData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={colors[index]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>

          <div className="mt-6 space-y-2">
            <div className="flex justify-between">
              <span className="text-green-600 font-semibold">● Positivos 68%</span>
              <span className="text-green-600">Ótimo!</span>
            </div>
            <div className="flex justify-between">
              <span className="text-yellow-600 font-semibold">● Neutros 20%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-red-600 font-semibold">● Negativos 12%</span>
              <span className="text-red-600">Atenção</span>
            </div>
          </div>

          <div className="mt-6 p-4 bg-gray-50 rounded-lg">
            <h3 className="font-semibold text-gray-900 mb-3">Nuvem de palavras-chave</h3>
            <div className="flex flex-wrap gap-2">
              {['sabor incrível', 'cremoso', 'promoção', 'refrescante', 'caro', 'entrega', 'textura perfeita', 'muito doce', 'favorito da família'].map((word) => (
                <span key={word} className="text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded">
                  {word}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
