import React, { useState } from 'react';
import { Search, AlertCircle, CheckCircle } from 'lucide-react';
import { useScrapePostsComments } from '../hooks/useApi';
import { LoadingSpinner, ErrorBoundary } from '../components/Loading';

export const TestAPI: React.FC = () => {
  const [username, setUsername] = useState('');
  const [scraped, setScraped] = useState(false);
  const { loading, error, data, scrape } = useScrapePostsComments({
    onSuccess: () => setScraped(true),
  });

  const handleScrape = async (e: React.FormEvent) => {
    e.preventDefault();
    if (username.trim()) {
      try {
        await scrape(username, 3);
      } catch (err) {
        console.error('Erro ao fazer scrape:', err);
      }
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Teste de API</h1>
          <p className="text-gray-600 mb-6">Teste a integração com o backend do Inbazz</p>

          {/* Status de Conexão */}
          <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg flex items-start gap-3">
            <CheckCircle className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-semibold text-blue-900">Conectado ao Backend</p>
              <p className="text-blue-700 text-sm">API: http://localhost:8000</p>
            </div>
          </div>

          {/* Teste de Scraping */}
          <div className="mb-8">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Testar Scraping</h2>
            <form onSubmit={handleScrape} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Nome de usuário Instagram
                </label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="Ex: avril.lavine"
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                    disabled={loading}
                  />
                  <button
                    type="submit"
                    disabled={loading || !username.trim()}
                    className="bg-purple-600 hover:bg-purple-700 disabled:opacity-50 text-white font-medium px-6 py-2 rounded-lg flex items-center gap-2 transition"
                  >
                    <Search className="w-4 h-4" />
                    Scrape
                  </button>
                </div>
              </div>
            </form>
          </div>

          {/* Estado de Carregamento */}
          {loading && (
            <div className="mb-8">
              <LoadingSpinner message="Fazendo scrape dos posts..." />
            </div>
          )}

          {/* Estado de Erro */}
          {error && !loading && (
            <ErrorBoundary error={error} onRetry={() => setUsername('')} />
          )}

          {/* Resultados */}
          {data && scraped && !loading && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-6">
              <div className="flex items-start gap-3 mb-4">
                <CheckCircle className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <p className="font-semibold text-green-900">Scraping realizado com sucesso!</p>
                  <p className="text-green-700 text-sm">@{data.username}</p>
                </div>
              </div>

              <div className="bg-white rounded p-4 space-y-3">
                <div>
                  <span className="text-gray-600 text-sm">Posts analisados:</span>
                  <p className="font-bold text-gray-900">{data.posts_analyzed}</p>
                </div>
                <div>
                  <span className="text-gray-600 text-sm">Total de comentários:</span>
                  <p className="font-bold text-gray-900">{data.total_comments}</p>
                </div>
                <div>
                  <span className="text-gray-600 text-sm">Data da análise:</span>
                  <p className="font-bold text-gray-900">{data.analysis_date}</p>
                </div>

                {data.posts && data.posts.length > 0 && (
                  <div className="mt-4">
                    <p className="text-gray-600 text-sm font-semibold mb-2">Posts:</p>
                    <div className="space-y-2">
                      {data.posts.map((post: any, idx: number) => (
                        <div key={idx} className="bg-gray-50 p-3 rounded">
                          <p className="text-sm font-medium text-gray-900">Post #{idx + 1}</p>
                          <p className="text-xs text-gray-600">Comentários: {post.comments_count}</p>
                          {post.avg_sentiment_score && (
                            <p className="text-xs text-gray-600">
                              Sentimento médio: {(post.avg_sentiment_score * 100).toFixed(1)}%
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Instruções */}
          <div className="mt-8 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
            <h3 className="font-semibold text-yellow-900 mb-2">📝 Dicas:</h3>
            <ul className="text-sm text-yellow-800 space-y-1 list-disc list-inside">
              <li>Certifique-se de que o backend está rodando em localhost:8000</li>
              <li>Use um nome de usuário real do Instagram para testar</li>
              <li>O scraping pode levar alguns segundos</li>
              <li>Os dados são salvos em cache para testes rápidos</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TestAPI;
