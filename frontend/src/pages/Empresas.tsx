import React, { useState, useEffect } from 'react';
import { Header } from '../components/Header';
import { LoadingSpinner } from '../components/Loading';
import { Plus, Building, Users, Target, CheckCircle, XCircle } from 'lucide-react';

interface Company {
  id: string;
  name: string;
  industry: string;
  description?: string;
  website?: string;
  target_audience?: string;
  brand_values?: string[];
  created_at: string;
  updated_at: string;
}

interface Match {
  id: string;
  influencer_username: string;
  compatibility_score: number;
  status: 'pending' | 'approved' | 'rejected';
  analysis_data: Record<string, unknown>;
  created_at: string;
}

export const Empresas: React.FC = () => {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [selectedCompany, setSelectedCompany] = useState<Company | null>(null);
  const [matches, setMatches] = useState<Match[]>([]);
  const [loading, setLoading] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    name: '',
    industry: '',
    description: '',
    website: '',
    target_audience: '',
    brand_values: '',
  });

  useEffect(() => {
    loadCompanies();
  }, []);

  const loadCompanies = async () => {
    setLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.get('/api/v1/companies');
      // setCompanies(response.data);

      // Mock data for now
      setCompanies([
        {
          id: '1',
          name: 'Inbazz Sorvetes',
          industry: 'Food & Beverage',
          description: 'Empresa de sorvetes artesanais',
          website: 'https://inbazz.com',
          target_audience: 'Jovens adultos 18-35',
          brand_values: ['qualidade', 'sustentabilidade', 'diversão'],
          created_at: '2024-01-01',
          updated_at: '2024-01-01',
        }
      ]);
    } catch {
      setError('Erro ao carregar empresas');
    } finally {
      setLoading(false);
    }
  };

  const loadMatches = async () => {
    try {
      // TODO: Implement API call
      // const response = await apiService.get(`/api/v1/companies/${companyId}/matches`);
      // setMatches(response.data);

      // Mock data
      setMatches([
        {
          id: '1',
          influencer_username: 'avril.lavine',
          compatibility_score: 85,
          status: 'pending',
          analysis_data: {},
          created_at: '2024-01-01',
        }
      ]);
    } catch (err) {
      console.error('Erro ao carregar matches:', err);
    }
  };

  const handleCreateCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      // TODO: Implement API call
      // const response = await apiService.post('/api/v1/companies', formData);
      // setCompanies([...companies, response.data]);

      // Mock success
      const newCompany: Company = {
        id: Date.now().toString(),
        ...formData,
        brand_values: formData.brand_values.split(',').map(v => v.trim()),
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };
      setCompanies([...companies, newCompany]);
      setShowForm(false);
      setFormData({ name: '', industry: '', description: '', website: '', target_audience: '', brand_values: '' });
    } catch {
      setError('Erro ao criar empresa');
    } finally {
      setLoading(false);
    }
  };

  const handleApproveMatch = async (_companyId: string, matchId: string) => {
    try {
      // TODO: Implement API call
      // await apiService.put(`/api/v1/companies/${companyId}/matches/${matchId}/approve`);
      setMatches(matches.map(match =>
        match.id === matchId ? { ...match, status: 'approved' } : match
      ));
    } catch (err) {
      console.error('Erro ao aprovar match:', err);
    }
  };

  const handleRejectMatch = async (_companyId: string, matchId: string) => {
    try {
      // TODO: Implement API call
      // await apiService.put(`/api/v1/companies/${companyId}/matches/${matchId}/reject`);
      setMatches(matches.map(match =>
        match.id === matchId ? { ...match, status: 'rejected' } : match
      ));
    } catch (err) {
      console.error('Erro ao rejeitar match:', err);
    }
  };

  if (loading && companies.length === 0) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-teal-50 to-cyan-100">
      <Header title="Gerenciamento de Empresas" />

      <div className="max-w-7xl mx-auto p-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 shadow-sm">
            {error}
          </div>
        )}

        {/* Header Actions */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Empresas</h2>
            <p className="text-gray-600">Gerencie suas empresas e conexões com influenciadores</p>
          </div>
          <button
            onClick={() => setShowForm(true)}
            className="bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-6 py-3 rounded-xl hover:from-emerald-700 hover:to-teal-700 flex items-center gap-2 shadow-lg transform hover:scale-105 transition-all duration-200"
          >
            <Plus className="w-5 h-5" />
            Nova Empresa
          </button>
        </div>

        {/* Companies Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          {companies.map((company) => (
            <div
              key={company.id}
              className="bg-white/80 backdrop-blur-sm rounded-xl shadow-lg border border-white/20 p-6 hover:shadow-xl hover:scale-105 transition-all duration-200 cursor-pointer group"
              onClick={() => {
                setSelectedCompany(company);
                loadMatches();
              }}
            >
              <div className="flex items-center gap-4 mb-4">
                <div className="p-3 bg-gradient-to-br from-emerald-500 to-teal-500 rounded-lg text-white">
                  <Building className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-gray-900 group-hover:text-emerald-700 transition-colors">{company.name}</h3>
                  <p className="text-sm text-gray-600">{company.industry}</p>
                </div>
              </div>

              <p className="text-gray-700 mb-4 line-clamp-2">{company.description}</p>

              <div className="space-y-3">
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Users className="w-4 h-4 text-emerald-500" />
                  <span>{company.target_audience}</span>
                </div>
                {company.website && (
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Target className="w-4 h-4" />
                    <a href={company.website} target="_blank" rel="noopener noreferrer" className="text-purple-600 hover:underline">
                      Website
                    </a>
                  </div>
                )}
              </div>

              <div className="flex flex-wrap gap-1 mt-4">
                {company.brand_values?.map((value, index) => (
                  <span key={index} className="bg-purple-100 text-purple-800 text-xs px-2 py-1 rounded">
                    {value}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Company Detail Modal */}
        {selectedCompany && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
              <div className="p-6 border-b">
                <div className="flex justify-between items-center">
                  <h3 className="text-xl font-bold text-gray-900">{selectedCompany.name}</h3>
                  <button
                    onClick={() => setSelectedCompany(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </div>

              <div className="p-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Informações Gerais</h4>
                    <div className="space-y-2 text-sm">
                      <p><strong>Indústria:</strong> {selectedCompany.industry}</p>
                      <p><strong>Público-alvo:</strong> {selectedCompany.target_audience}</p>
                      <p><strong>Website:</strong> {selectedCompany.website}</p>
                      <p><strong>Criado em:</strong> {new Date(selectedCompany.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>

                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Valores da Marca</h4>
                    <div className="flex flex-wrap gap-2">
                      {selectedCompany.brand_values?.map((value, index) => (
                        <span key={index} className="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm">
                          {value}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Matches Section */}
                <div>
                  <h4 className="font-semibold text-gray-900 mb-4">Matches de Influenciadores</h4>

                  {matches.length === 0 ? (
                    <p className="text-gray-600">Nenhum match encontrado.</p>
                  ) : (
                    <div className="space-y-4">
                      {matches.map((match) => (
                        <div key={match.id} className="border rounded-lg p-4">
                          <div className="flex justify-between items-center mb-2">
                            <h5 className="font-medium">@{match.influencer_username}</h5>
                            <div className="flex items-center gap-2">
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                match.status === 'approved' ? 'bg-green-100 text-green-800' :
                                match.status === 'rejected' ? 'bg-red-100 text-red-800' :
                                'bg-yellow-100 text-yellow-800'
                              }`}>
                                {match.status === 'approved' ? 'Aprovado' :
                                 match.status === 'rejected' ? 'Rejeitado' : 'Pendente'}
                              </span>
                              <span className="text-sm font-medium">
                                {match.compatibility_score}% compatibilidade
                              </span>
                            </div>
                          </div>

                          {match.status === 'pending' && (
                            <div className="flex gap-2 mt-3">
                              <button
                                onClick={() => handleApproveMatch(selectedCompany.id, match.id)}
                                className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700 flex items-center gap-1"
                              >
                                <CheckCircle className="w-4 h-4" />
                                Aprovar
                              </button>
                              <button
                                onClick={() => handleRejectMatch(selectedCompany.id, match.id)}
                                className="bg-red-600 text-white px-3 py-1 rounded text-sm hover:bg-red-700 flex items-center gap-1"
                              >
                                <XCircle className="w-4 h-4" />
                                Rejeitar
                              </button>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Create Company Form Modal */}
        {showForm && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg max-w-md w-full mx-4">
              <div className="p-6 border-b">
                <h3 className="text-xl font-bold text-gray-900">Nova Empresa</h3>
              </div>

              <form onSubmit={handleCreateCompany} className="p-6 space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Indústria</label>
                  <input
                    type="text"
                    value={formData.industry}
                    onChange={(e) => setFormData({ ...formData, industry: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Descrição</label>
                  <textarea
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    rows={3}
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Website</label>
                  <input
                    type="url"
                    value={formData.website}
                    onChange={(e) => setFormData({ ...formData, website: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Público-alvo</label>
                  <input
                    type="text"
                    value={formData.target_audience}
                    onChange={(e) => setFormData({ ...formData, target_audience: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Valores da Marca (separados por vírgula)</label>
                  <input
                    type="text"
                    value={formData.brand_values}
                    onChange={(e) => setFormData({ ...formData, brand_values: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    placeholder="qualidade, sustentabilidade, diversão"
                  />
                </div>

                <div className="flex gap-3 pt-4">
                  <button
                    type="submit"
                    disabled={loading}
                    className="flex-1 bg-purple-600 text-white py-2 px-4 rounded-md hover:bg-purple-700 disabled:opacity-50"
                  >
                    {loading ? 'Criando...' : 'Criar Empresa'}
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowForm(false)}
                    className="flex-1 bg-gray-300 text-gray-700 py-2 px-4 rounded-md hover:bg-gray-400"
                  >
                    Cancelar
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};