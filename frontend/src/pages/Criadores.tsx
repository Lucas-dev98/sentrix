import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { BarChart, Bar, PieChart, Pie, Cell, ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';
import { ChevronDown, Star } from 'lucide-react';
import { LoadingSpinner, SkeletonCard, SkeletonTable, ErrorBoundary } from '../components/Loading';

interface Creator {
  id: string;
  name: string;
  handle: string;
  platform: string;
  avatar: string;
  score: number;
  followers: number;
  engagement: number;
  sentiment: {
    positive: number;
    neutral: number;
    negative: number;
  };
}

export const Criadores: React.FC = () => {
  const [selectedCreator, setSelectedCreator] = useState<Creator | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Simula carregamento de dados da API
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 1500);

    return () => clearTimeout(timer);
  }, []);

  if (error) {
    return (
      <div>
        <Header 
          title="Criadores"
          description="Análise detalhada dos criadores"
        />
        <ErrorBoundary error={error} onRetry={() => { setError(null); setLoading(true); }} />
      </div>
    );
  }

  if (loading) {
    return (
      <div>
        <Header 
          title="Criadores"
          description="Análise detalhada dos criadores"
        />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonTable rows={4} columns={2} />
          <div className="space-y-4">
            <SkeletonCard />
            <SkeletonCard />
          </div>
        </div>
      </div>
    );
  }

  const creators: Creator[] = [
    {
      id: '1',
      name: 'Avril L.',
      handle: '@avril.lavine',
      platform: 'Instagram',
      avatar: '👩‍🦰',
      score: 92,
      followers: 850000,
      engagement: 12.5,
      sentiment: { positive: 82, neutral: 10, negative: 8 },
    },
    {
      id: '2',
      name: 'Lucas Tech',
      handle: '@lucas.tech',
      platform: 'TikTok',
      avatar: '👨‍💻',
      score: 78,
      followers: 450000,
      engagement: 18.3,
      sentiment: { positive: 75, neutral: 15, negative: 10 },
    },
    {
      id: '3',
      name: 'Chef Ana',
      handle: '@chef.ana',
      platform: 'Instagram',
      avatar: '👩‍🍳',
      score: 79,
      followers: 620000,
      engagement: 14.2,
      sentiment: { positive: 79, neutral: 12, negative: 9 },
    },
    {
      id: '4',
      name: 'Saúde em Casa',
      handle: '@saude.emcasa',
      platform: 'TikTok',
      avatar: '💪',
      score: 65,
      followers: 320000,
      engagement: 22.1,
      sentiment: { positive: 65, neutral: 18, negative: 17 },
    },
  ];

  const selectedCreatorData = selectedCreator || creators[0];

  const sentimentDistribution = [
    { name: 'Positivos', value: selectedCreatorData.sentiment.positive },
    { name: 'Neutros', value: selectedCreatorData.sentiment.neutral },
    { name: 'Negativos', value: selectedCreatorData.sentiment.negative },
  ];

  const postSentimentData = [
    {
      post: '"Rotina de verão com meu sorvete favorito"',
      sentiment: 92,
      type: 'positive',
      views: '150K',
      likes: '12.4k',
      comments: '1.2k',
    },
    {
      post: '"Meu lanche da tarde rápido"',
      sentiment: 87,
      type: 'positive',
      views: '89K',
      likes: '5.3k',
      comments: '700',
    },
    {
      post: '"Vale a pena esse novo sabor?"',
      sentiment: 61,
      type: 'positive',
      views: '64K',
      likes: '3.1k',
      comments: '340',
    },
  ];

  const sentimentTrendData = [
    { week: 'Semana 1', positive: 75, neutral: 18, negative: 7 },
    { week: 'Semana 2', positive: 78, neutral: 15, negative: 7 },
    { week: 'Semana 3', positive: 82, neutral: 12, negative: 6 },
    { week: 'Semana 4', positive: 80, neutral: 14, negative: 6 },
  ];

  const colors = ['#10b981', '#f59e0b', '#ef4444'];

  return (
    <div>
      <Header 
        title="Criadores Sentimento"
        description="Veja o sentimento geral por criador e o sentimento dos posts em que ele menciona sua marca."
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Creator List */}
        <div className="col-span-1 bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold mb-4 text-gray-900">Visão geral de criadores</h2>
          <p className="text-sm text-gray-600 mb-4">Sentimento médio de criador (todos os posts) vs. posts que mencionam sua marca.</p>

          <div className="space-y-2 mb-6">
            {creators.map((creator) => (
              <button
                key={creator.id}
                onClick={() => setSelectedCreator(creator)}
                className={`w-full text-left p-4 rounded-lg border-2 transition ${
                  selectedCreatorData.id === creator.id
                    ? 'border-purple-600 bg-purple-50'
                    : 'border-transparent hover:border-gray-200'
                }`}
              >
                <div className="flex items-center gap-3">
                  <div className="text-3xl">{creator.avatar}</div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{creator.name}</h3>
                    <p className="text-xs text-gray-600">{creator.platform} • {creator.handle}</p>
                  </div>
                  <div className="ml-auto">
                    <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold ${
                      creator.sentiment.positive >= 75 
                        ? 'bg-green-100 text-green-800'
                        : creator.sentiment.positive >= 60
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {creator.sentiment.positive}% positivo
                    </div>
                  </div>
                </div>
              </button>
            ))}
          </div>

          {/* Filters */}
          <div className="space-y-2 border-t pt-4">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Filtros avançados</h3>
            <div className="space-y-2 text-sm">
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Nicho:</span>
                <select className="border rounded px-2 py-1 text-xs">
                  <option>Comida 5</option>
                </select>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Localidade:</span>
                <select className="border rounded px-2 py-1 text-xs">
                  <option>Brasil</option>
                </select>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Faixa etária de público:</span>
                <select className="border rounded px-2 py-1 text-xs">
                  <option>18-34 anos</option>
                </select>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Plataforma:</span>
                <select className="border rounded px-2 py-1 text-xs">
                  <option>Instagram • TikTok</option>
                </select>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Faixa de Followers (CPM utilizado):</span>
                <select className="border rounded px-2 py-1 text-xs">
                  <option>10 - 85.35</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Middle: Sentiment Analysis */}
        <div className="col-span-1 bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold mb-4 text-gray-900">Sentimento do criador selecionado</h2>
          <p className="text-sm text-gray-600 mb-4">Vejo geral de todos os posts vs. posts em que ele menciona sua marca.</p>

          {/* Selected Creator Info */}
          <div className="mb-6 p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center gap-3 mb-3">
              <div className="text-4xl">{selectedCreatorData.avatar}</div>
              <div>
                <h3 className="font-bold text-gray-900">{selectedCreatorData.name}</h3>
                <p className="text-xs text-gray-600">{selectedCreatorData.handle}</p>
              </div>
            </div>
          </div>

          {/* Sentiment Stats */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 mb-6">
            <div className="bg-green-50 p-3 rounded-lg text-center">
              <p className="text-sm font-semibold text-green-700">82% positivo</p>
              <p className="text-xs text-gray-600">Base: 850k comentários</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg text-center">
              <p className="text-sm font-semibold text-blue-700">89% positivo</p>
              <p className="text-xs text-gray-600">Base: 8 posts • 16k comentários</p>
            </div>
            <div className="bg-yellow-50 p-3 rounded-lg text-center">
              <p className="text-sm font-semibold text-yellow-700">7.8% ER</p>
              <p className="text-xs text-gray-600">Acima de 50% dos criadores</p>
            </div>
          </div>

          {/* Distribution Charts */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div>
              <p className="text-xs font-semibold text-gray-700 mb-2">Distribuição geral (todos os posts)</p>
              <ResponsiveContainer width="100%" height={150}>
                <PieChart>
                  <Pie
                    data={sentimentDistribution}
                    cx="50%"
                    cy="50%"
                    innerRadius={30}
                    outerRadius={50}
                    paddingAngle={2}
                    dataKey="value"
                  >
                    {sentimentDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={colors[index]} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-700 mb-2">Distribuição em posts com a marca</p>
              <ResponsiveContainer width="100%" height={150}>
                <PieChart>
                  <Pie
                    data={[
                      { name: 'Positivos', value: 89 },
                      { name: 'Neutros', value: 8 },
                      { name: 'Negativos', value: 3 },
                    ]}
                    cx="50%"
                    cy="50%"
                    innerRadius={30}
                    outerRadius={50}
                    paddingAngle={2}
                    dataKey="value"
                  >
                    {[0, 1, 2].map((index) => (
                      <Cell key={`cell-${index}`} fill={colors[index]} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Risk Analysis */}
          <div className="p-3 bg-red-50 rounded-lg border border-red-200">
            <p className="text-xs font-semibold text-red-700">Risco de crise</p>
            <p className="text-xs text-gray-600">Poucos termos negativos recorrentes</p>
          </div>
        </div>

        {/* Right: Posts Analysis */}
        <div className="col-span-1 bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold mb-4 text-gray-900">Sentimento por post com a marca</h2>
          <p className="text-sm text-gray-600 mb-4">Análise especifica dos posts em que o criador mencionou a marca.</p>

          <div className="space-y-3">
            {postSentimentData.map((post, idx) => (
              <div key={idx} className="border rounded-lg p-3 hover:bg-gray-50">
                <div className="flex items-start justify-between mb-2">
                  <p className="text-sm font-semibold text-gray-900">{post.post}</p>
                  <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-semibold ${
                    post.type === 'positive' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'
                  }`}>
                    Sentimento {post.sentiment}% positivo
                  </span>
                </div>
                <p className="text-xs text-gray-600 mb-2">Instagram feed • 12 dias atrás • Review/Resenha</p>
                <div className="flex justify-between text-xs text-gray-600">
                  <span>{post.views} views</span>
                  <span>{post.likes} likes</span>
                  <span>{post.comments} comentários</span>
                </div>

                {/* Sentiment bars */}
                <div className="mt-2 flex gap-1">
                  <div className="flex-1 h-2 bg-green-500 rounded" style={{ width: '92%' }} />
                  <div className="flex-1 h-2 bg-yellow-500 rounded" style={{ width: '5%' }} />
                  <div className="flex-1 h-2 bg-red-500 rounded" style={{ width: '3%' }} />
                </div>
              </div>
            ))}
          </div>

          {/* Trend Chart */}
          <div className="mt-6">
            <p className="text-xs font-semibold text-gray-700 mb-3">Evolução de sentimento</p>
            <ResponsiveContainer width="100%" height={150}>
              <LineChart data={sentimentTrendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="week" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="positive" stroke="#10b981" strokeWidth={2} name="Positivos" />
                <Line type="monotone" dataKey="neutral" stroke="#f59e0b" strokeWidth={2} name="Neutros" />
                <Line type="monotone" dataKey="negative" stroke="#ef4444" strokeWidth={2} name="Negativos" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
