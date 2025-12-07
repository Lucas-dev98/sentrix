import React, { useState } from 'react';
import { Header } from '../components/Header';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { ChevronRight } from 'lucide-react';

interface Post {
  id: string;
  quote: string;
  platform: string;
  date: string;
  views: number;
  likes: number;
  comments: number;
  sentiment: number;
  sentimentType: 'positive' | 'neutral' | 'negative';
}

interface Creator {
  id: string;
  name: string;
  handle: string;
  platform: string;
  platforms: string[];
  audience: string;
  region: string;
  sentimentGeneral: number;
  sentimentWithBrand: number;
  sentimentOtherBrand: number;
  overallSentiment: number;
  negativeTrend: string;
  posts: Post[];
}

export const Creators: React.FC = () => {
  const [selectedCreator, setSelectedCreator] = useState<Creator | null>(null);

  const creators: Creator[] = [
    {
      id: '1',
      name: 'Avril L.',
      handle: '@avril.lavine',
      platform: 'Instagram',
      platforms: ['Instagram', 'TikTok'],
      audience: 'Jovens adultos',
      region: 'Brasil',
      sentimentGeneral: 82,
      sentimentWithBrand: 89,
      sentimentOtherBrand: 78,
      overallSentiment: 82,
      negativeTrend: 'Baixo',
      posts: [
        {
          id: '1',
          quote: '"Rotina de verão com meu sorvete favorito"',
          platform: 'Instagram Reels',
          date: '12 dias atrás',
          views: 150,
          likes: 8.6,
          comments: 1.2,
          sentiment: 92,
          sentimentType: 'positive',
        },
        {
          id: '2',
          quote: '"Meu lanche da tarde rápido"',
          platform: 'TikTok',
          date: '3 semanas atrás',
          views: 89,
          likes: 6.3,
          comments: 700,
          sentiment: 87,
          sentimentType: 'positive',
        },
        {
          id: '3',
          quote: '"Vale a pena esse novo sabor?"',
          platform: 'Instagram Reels',
          date: '1 mês atrás',
          views: 64,
          likes: 3.1,
          comments: 340,
          sentiment: 61,
          sentimentType: 'positive',
        },
      ],
    },
  ];

  const sentimentData = [
    { name: 'Positivo', value: 70 },
    { name: 'Neutro', value: 20 },
    { name: 'Negativo', value: 10 },
  ];

  const brandSentimentData = [
    { name: 'Com marca', value: 89 },
    { name: 'Sem marca', value: 78 },
  ];

  const sentimentByPostData = [
    { post: 'Post 1', sentiment: 92 },
    { post: 'Post 2', sentiment: 87 },
    { post: 'Post 3', sentiment: 61 },
  ];

  const colors = ['#10b981', '#f59e0b', '#ef4444'];

  if (selectedCreator) {
    return (
      <div>
        <button
          onClick={() => setSelectedCreator(null)}
          className="mb-6 flex items-center gap-2 text-purple-600 hover:text-purple-700 font-semibold"
        >
          ← Voltar para criadores
        </button>

        <Header 
          title="Criadores Sentimento"
          description={`Veja o sentimento geral por criador e o sentimento dos posts em que ele menciona sua marca.`}
        />

        <div className="grid grid-cols-3 gap-6 mb-6">
          {/* Creator Info */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-start gap-4">
              <div className="w-16 h-16 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex-shrink-0" />
              <div className="flex-1">
                <h2 className="text-2xl font-bold text-gray-900">{selectedCreator.name}</h2>
                <p className="text-gray-600">{selectedCreator.handle}</p>
                <p className="text-sm text-gray-500">{selectedCreator.platform}</p>
                <div className="flex gap-2 mt-3">
                  {selectedCreator.platforms.map((p) => (
                    <span key={p} className="text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded">
                      {p}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* General Sentiment */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Visão geral de criadores</h3>
            <p className="text-gray-600 text-sm mb-4">
              Sentimento médio do criador (todos os posts) vs. posts que mencionam sua marca.
            </p>
            <div className="space-y-3">
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-sm font-semibold text-gray-700">Geral</span>
                  <span className="text-sm font-bold text-green-600">{selectedCreator.sentimentGeneral}% positivo</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-green-500 h-2 rounded-full"
                    style={{ width: `${selectedCreator.sentimentGeneral}%` }}
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-sm font-semibold text-gray-700">Marca: Inbazz Sorvetes</span>
                  <span className="text-sm font-bold text-green-600">{selectedCreator.sentimentWithBrand}% positivo</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-green-500 h-2 rounded-full"
                    style={{ width: `${selectedCreator.sentimentWithBrand}%` }}
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-sm font-semibold text-gray-700">Marca: 89% (Segui-la)</span>
                  <span className="text-sm font-bold text-green-600">{selectedCreator.sentimentOtherBrand}% positivo</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-green-500 h-2 rounded-full"
                    style={{ width: `${selectedCreator.sentimentOtherBrand}%` }}
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Risk */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Risco de crise</h3>
            <p className="text-gray-600 text-sm mb-4">
              Possíveis termos negativos recentes.
            </p>
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-sm font-semibold text-gray-700">Baixo</span>
                <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">
                  Positivos termos negativos recentes
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-2 gap-6 mb-6">
          {/* Distribution */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Distribuição geral (todos os posts)</h3>
            <ResponsiveContainer width="100%" height={250}>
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
              </PieChart>
            </ResponsiveContainer>
            <div className="mt-4 space-y-2">
              <div className="flex justify-between">
                <span className="text-sm">● 70% positivo</span>
                <span className="text-sm font-semibold">20 comentários</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">● 20% neutro</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">● 10% negativo</span>
              </div>
            </div>
          </div>

          {/* Brand Sentiment */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Distribuição em posts com a marca</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={brandSentimentData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#7C3AED" />
              </BarChart>
            </ResponsiveContainer>
            <div className="mt-4 space-y-2">
              <div className="flex justify-between">
                <span className="text-sm font-semibold">78% positivo</span>
                <span className="text-sm">Ótimo engajamento com a marca</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm font-semibold">18% neutro</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm font-semibold">4% negativo</span>
              </div>
            </div>
          </div>
        </div>

        {/* Posts with Sentiment */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Sentimento por post com a marca</h3>
          <p className="text-gray-600 text-sm mb-6">
            Análises específicas dos posts em que o criador mencionou a marca.
          </p>

          <div className="space-y-4">
            {selectedCreator.posts.map((post) => (
              <div key={post.id} className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <p className="font-semibold text-gray-900">{post.quote}</p>
                    <p className="text-sm text-gray-600">{post.platform} • {post.date}</p>
                  </div>
                  <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold ${
                    post.sentimentType === 'positive'
                      ? 'bg-green-100 text-green-800'
                      : post.sentimentType === 'neutral'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    Sentimento {post.sentiment}% positivo
                  </span>
                </div>

                <div className="flex gap-6 text-sm">
                  <div>
                    <span className="text-gray-600">{post.views} views</span>
                  </div>
                  <div>
                    <span className="text-gray-600">{post.likes}k likes</span>
                  </div>
                  <div>
                    <span className="text-gray-600">{post.comments} comentários</span>
                  </div>
                </div>

                <div className="mt-3 flex gap-3">
                  <div className="flex-1 h-2 bg-green-500 rounded" style={{ width: `${post.sentiment}%` }} />
                  <div className="flex-1 h-2 bg-yellow-400 rounded" style={{ width: `${100 - post.sentiment}%` }} />
                </div>
              </div>
            ))}
          </div>

          <button className="mt-6 w-full border border-gray-300 rounded-lg py-2 font-semibold text-gray-700 hover:bg-gray-50 transition">
            Ordenar por: data ↓
          </button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <Header 
        title="Criadores"
        description="Veja o sentimento geral por criador e o sentimento dos posts em que ele menciona sua marca."
      />

      <div className="grid grid-cols-2 gap-6">
        {/* Creators List */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Visão geral de criadores</h2>
          <p className="text-gray-600 mb-6">
            Sentimento médio do criador (todos os posts) vs. posts que mencionam sua marca.
          </p>

          <div className="space-y-4">
            {creators.map((creator) => (
              <div
                key={creator.id}
                onClick={() => setSelectedCreator(creator)}
                className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-purple-50 cursor-pointer transition"
              >
                <div className="flex items-center gap-4 flex-1">
                  <div className="w-12 h-12 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex-shrink-0" />
                  <div>
                    <h3 className="font-bold text-gray-900">{creator.name}</h3>
                    <p className="text-sm text-gray-600">{creator.handle}</p>
                    <p className="text-xs text-gray-500">{creator.platform}</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-green-100 text-green-800">
                    Geral: {creator.sentimentGeneral}% positivo
                  </div>
                  <div className="inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold bg-green-100 text-green-800 mt-2 ml-2">
                    Marca: {creator.sentimentWithBrand}% positivo
                  </div>
                </div>
                <ChevronRight className="ml-4 text-gray-400" />
              </div>
            ))}
          </div>
        </div>

        {/* Selected Creator Details */}
        {selectedCreator && (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Sentimento do criador selecionado</h2>
            {/* Details will be shown in the selected creator view */}
          </div>
        )}
      </div>
    </div>
  );
};
