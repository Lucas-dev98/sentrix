import React, { useState } from 'react';
import { Header } from '../components/Header';
import { Plus, Edit, Trash2, Eye } from 'lucide-react';

interface Campaign {
  id: string;
  name: string;
  segment: string;
  creators: number;
  posts: number;
  sentiment: number;
  sentimentType: 'positive' | 'neutral' | 'negative';
  startDate: string;
  endDate: string;
  status: 'active' | 'paused' | 'completed';
}

export const Campaigns: React.FC = () => {
  const [campaigns, setCampaigns] = useState<Campaign[]>([
    {
      id: '1',
      name: 'Versão de Sorvete',
      segment: 'Alimentos & bebidas',
      creators: 5,
      posts: 18,
      sentiment: 78,
      sentimentType: 'positive',
      startDate: '01 Nov 2025',
      endDate: '30 Nov 2025',
      status: 'active',
    },
    {
      id: '2',
      name: 'Lançamento Zero Açúcar',
      segment: 'Saúde & bem-estar',
      creators: 3,
      posts: 9,
      sentiment: 62,
      sentimentType: 'neutral',
      startDate: '15 Nov 2025',
      endDate: '15 Dez 2025',
      status: 'active',
    },
    {
      id: '3',
      name: 'Combo Família',
      segment: 'Promoções',
      creators: 4,
      posts: 12,
      sentiment: 83,
      sentimentType: 'positive',
      startDate: '01 Dez 2025',
      endDate: '31 Dez 2025',
      status: 'active',
    },
    {
      id: '4',
      name: 'Sorvete nas Férias',
      segment: 'Família & lifestyle',
      creators: 6,
      posts: 21,
      sentiment: 24,
      sentimentType: 'negative',
      startDate: '01 Nov 2025',
      endDate: '30 Nov 2025',
      status: 'completed',
    },
  ]);

  const [showModal, setShowModal] = useState(false);
  const [editingCampaign, setEditingCampaign] = useState<Campaign | null>(null);

  const handleEdit = (campaign: Campaign) => {
    setEditingCampaign(campaign);
    setShowModal(true);
  };

  const handleDelete = (id: string) => {
    setCampaigns(campaigns.filter((c) => c.id !== id));
  };

  const getBadgeColor = (type: string) => {
    if (type === 'positive') return 'bg-green-100 text-green-800';
    if (type === 'neutral') return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const getStatusBadge = (status: string) => {
    if (status === 'active') return 'bg-blue-100 text-blue-800';
    if (status === 'paused') return 'bg-gray-100 text-gray-800';
    return 'bg-purple-100 text-purple-800';
  };

  const getStatusLabel = (status: string) => {
    if (status === 'active') return 'Ativa';
    if (status === 'paused') return 'Pausada';
    return 'Concluída';
  };

  return (
    <div>
      <Header 
        title="Campanhas"
        description="Gerencie suas campanhas de influenciadores, acompanhe performance e sentimento."
      />

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex justify-between items-center mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Todas as campanhas</h2>
            <p className="text-gray-600 mt-2">Visualize, edite ou crie novas campanhas.</p>
          </div>
          <button
            onClick={() => {
              setEditingCampaign(null);
              setShowModal(true);
            }}
            className="flex items-center gap-2 bg-purple-600 hover:bg-purple-700 text-white px-6 py-3 rounded-lg font-semibold transition"
          >
            <Plus size={20} />
            Nova Campanha
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b-2 border-gray-200">
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Campanha</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Segmento</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Criadores</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Posts</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Período</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Status</th>
                <th className="px-6 py-3 text-center text-sm font-semibold text-gray-700">Sentimento</th>
                <th className="px-6 py-3 text-right text-sm font-semibold text-gray-700">Ações</th>
              </tr>
            </thead>
            <tbody>
              {campaigns.map((campaign) => (
                <tr key={campaign.id} className="border-b hover:bg-gray-50 transition">
                  <td className="px-6 py-4 font-semibold text-gray-900">{campaign.name}</td>
                  <td className="px-6 py-4 text-gray-600">{campaign.segment}</td>
                  <td className="px-6 py-4 text-center text-gray-600">{campaign.creators}</td>
                  <td className="px-6 py-4 text-center text-gray-600">{campaign.posts}</td>
                  <td className="px-6 py-4 text-center text-gray-600">
                    <div className="text-xs">
                      <p>{campaign.startDate}</p>
                      <p className="text-gray-500">{campaign.endDate}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold ${getStatusBadge(campaign.status)}`}>
                      {getStatusLabel(campaign.status)}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold ${getBadgeColor(campaign.sentimentType)}`}>
                      {campaign.sentiment}%
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <div className="flex justify-end gap-2">
                      <button
                        onClick={() => handleEdit(campaign)}
                        className="p-2 text-gray-600 hover:bg-gray-100 rounded transition"
                        title="Editar"
                      >
                        <Edit size={18} />
                      </button>
                      <button
                        className="p-2 text-gray-600 hover:bg-gray-100 rounded transition"
                        title="Visualizar"
                      >
                        <Eye size={18} />
                      </button>
                      <button
                        onClick={() => handleDelete(campaign.id)}
                        className="p-2 text-red-600 hover:bg-red-50 rounded transition"
                        title="Deletar"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal para criar/editar campanha */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-lg p-8 max-w-md w-full">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">
              {editingCampaign ? 'Editar Campanha' : 'Criar Nova Campanha'}
            </h2>

            <form className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Nome da Campanha</label>
                <input
                  type="text"
                  defaultValue={editingCampaign?.name || ''}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                  placeholder="Ex: Lançamento novo sabor"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Segmento</label>
                <input
                  type="text"
                  defaultValue={editingCampaign?.segment || ''}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                  placeholder="Ex: Alimentos & bebidas"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Data Início</label>
                  <input
                    type="date"
                    defaultValue={editingCampaign?.startDate || ''}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Data Fim</label>
                  <input
                    type="date"
                    defaultValue={editingCampaign?.endDate || ''}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                  />
                </div>
              </div>

              <div className="flex gap-3 pt-6">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg font-semibold text-gray-700 hover:bg-gray-50 transition"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="flex-1 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-lg font-semibold transition"
                >
                  {editingCampaign ? 'Atualizar' : 'Criar'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
