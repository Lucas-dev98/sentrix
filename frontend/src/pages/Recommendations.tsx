import React from 'react';
import { Header } from '../components/Header';
import { CreatorCard } from '../components/CreatorCard';
import { TrendingUp, AlertCircle, Star } from 'lucide-react';

export const Recommendations: React.FC = () => {
  const recommendedCreators = [
    {
      name: 'Sofia Dias',
      platform: 'TikTok',
      handle: 'sofia.dias',
      category: ['Lifestyle', 'Mulheres', 'Brasil'],
      score: 95,
    },
    {
      name: 'Bruno Costa',
      platform: 'YouTube',
      handle: 'bruno.costa',
      category: ['Culinária', 'Homens', 'SP'],
      score: 92,
    },
    {
      name: 'Marta Silva',
      platform: 'Instagram',
      handle: 'marta.silva',
      category: ['Família', 'Lifestyle', 'MG'],
      score: 88,
    },
  ];

  const risingStars = [
    {
      name: 'Pedro Oliveira',
      platform: 'TikTok',
      handle: 'pedro.oliveira',
      category: ['Gaming', 'Jovens', 'Brasil'],
      score: 78,
    },
    {
      name: 'Ana Paula',
      platform: 'Instagram',
      handle: 'ana.paula',
      category: ['Fitness', 'Mulheres', 'RJ'],
      score: 76,
    },
  ];

  return (
    <div>
      <Header 
        title="Recomendações"
        description="Descubra novos criadores recomendados pela IA que combinam com sua marca."
      />

      {/* Top Recommendations */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-6">
          <Star className="text-yellow-500" size={24} />
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Principais Recomendações</h2>
            <p className="text-gray-600">Criadores com alto fit com sua marca e sentimento positivo.</p>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-6">
          {recommendedCreators.map((creator, idx) => (
            <div key={idx} className="relative">
              <CreatorCard {...creator} />
              <div className="absolute top-4 right-4 bg-gradient-to-r from-green-400 to-green-600 text-white px-3 py-1 rounded-full text-xs font-semibold">
                ⭐ Top {idx + 1}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Rising Stars */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-6">
          <TrendingUp className="text-blue-500" size={24} />
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Estrelas em Ascensão</h2>
            <p className="text-gray-600">Criadores em crescimento com potencial alto.</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-6">
          {risingStars.map((creator, idx) => (
            <CreatorCard key={idx} {...creator} />
          ))}
        </div>
      </div>

      {/* Alerts */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center gap-3 mb-6">
          <AlertCircle className="text-orange-500" size={24} />
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Alertas de Risco</h2>
            <p className="text-gray-600">Criadores com sentimento negativo recente sobre sua marca.</p>
          </div>
        </div>

        <div className="space-y-4">
          <div className="p-4 border border-orange-200 rounded-lg bg-orange-50">
            <h3 className="font-bold text-orange-900 mb-2">⚠️ Lucas Vieira - Sentimento em queda</h3>
            <p className="text-orange-800 text-sm mb-3">
              Últimos 3 posts mostram sentimento negativo (15% positivo). Pode estar perdendo interesse na marca.
            </p>
            <button className="text-orange-600 hover:text-orange-700 font-semibold text-sm">
              Ver detalhes →
            </button>
          </div>

          <div className="p-4 border border-orange-200 rounded-lg bg-orange-50">
            <h3 className="font-bold text-orange-900 mb-2">⚠️ Mariana Costa - Controversa recente</h3>
            <p className="text-orange-800 text-sm mb-3">
              Criadora envolvida em polêmica que afeta sentimento geral. Recomenda-se pausar colaborações.
            </p>
            <button className="text-orange-600 hover:text-orange-700 font-semibold text-sm">
              Ver detalhes →
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
