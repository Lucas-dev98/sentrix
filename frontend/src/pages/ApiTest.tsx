import React, { useEffect, useState, useRef, useCallback } from 'react';
import { Header } from '../components/Header';
import { useAuth } from '../hooks/useAuth';
import { LoadingSpinner } from '../components/Loading';

interface ApiTestResult {
  endpoint: string;
  status: 'success' | 'error';
  response: unknown;
  error?: string;
}

export const ApiTest: React.FC = () => {
  const { token } = useAuth();
  const [results, setResults] = useState<ApiTestResult[]>([]);
  const [testing, setTesting] = useState(false);
  const hasRunTests = useRef(false);

  const rerunTests = useCallback(async () => {
    setTesting(true);
    const baseUrl = 'http://localhost:8000';
    const endpoints = [
      '/health',
      '/api/v1/instagram/status',
      '/api/v1/scraper/creators',
    ];

    const testResults: ApiTestResult[] = [];

    for (const endpoint of endpoints) {
      try {
        const headers: HeadersInit = {
          'Content-Type': 'application/json',
        };

        if (token && endpoint !== '/health') {
          headers['Authorization'] = `Bearer ${token}`;
        }

        const response = await fetch(`${baseUrl}${endpoint}`, {
          headers,
        });

        const data = await response.json();

        testResults.push({
          endpoint,
          status: response.ok ? 'success' : 'error',
          response: data,
        });
      } catch (error) {
        testResults.push({
          endpoint,
          status: 'error',
          response: null,
          error: error instanceof Error ? error.message : 'Unknown error',
        });
      }
    }

    setResults(testResults);
    setTesting(false);
  }, [token]);

  useEffect(() => {
    // Only run tests when token is available and tests haven't been run yet
    if (token && !hasRunTests.current) {
      hasRunTests.current = true;
      
      const runTests = async () => {
        setTesting(true);
        const baseUrl = 'http://localhost:8000';
        const endpoints = [
          '/health',
          '/api/v1/instagram/status',
          '/api/v1/scraper/creators',
        ];

        const testResults: ApiTestResult[] = [];

        for (const endpoint of endpoints) {
          try {
            const headers: HeadersInit = {
              'Content-Type': 'application/json',
            };

            if (token && endpoint !== '/health') {
              headers['Authorization'] = `Bearer ${token}`;
            }

            const response = await fetch(`${baseUrl}${endpoint}`, {
              headers,
            });

            const data = await response.json();

            testResults.push({
              endpoint,
              status: response.ok ? 'success' : 'error',
              response: data,
            });
          } catch (error) {
            testResults.push({
              endpoint,
              status: 'error',
              response: null,
              error: error instanceof Error ? error.message : 'Unknown error',
            });
          }
        }

        setResults(testResults);
        setTesting(false);
      };
      
      runTests();
    }
  }, [token]);

  return (
    <div>
      <Header
        title="Teste de API"
        description="Verifique a conexão com os endpoints do backend"
      />

      <div className="space-y-6">
        <button
          onClick={rerunTests}
          disabled={testing}
          className="bg-purple-600 hover:bg-purple-700 disabled:bg-gray-400 text-white font-medium py-2 px-6 rounded-lg"
        >
          {testing ? 'Testando...' : 'Testar Endpoints'}
        </button>

        {testing && <LoadingSpinner message="Testando endpoints..." />}

        {results.map((result) => (
          <div
            key={result.endpoint}
            className={`bg-white rounded-lg shadow-md p-6 border-l-4 ${
              result.status === 'success' ? 'border-green-500' : 'border-red-500'
            }`}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-900">{result.endpoint}</h3>
              <span
                className={`px-3 py-1 rounded-full text-sm font-semibold ${
                  result.status === 'success'
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}
              >
                {result.status === 'success' ? '✅ OK' : '❌ Erro'}
              </span>
            </div>

            <pre className="bg-gray-100 rounded-lg p-4 text-sm overflow-x-auto">
              {JSON.stringify(result.response || result.error, null, 2)}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
};
