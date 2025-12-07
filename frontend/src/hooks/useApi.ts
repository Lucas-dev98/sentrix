import { useState, useCallback } from 'react';
import { apiService } from '../services/api';

interface UseApiOptions<T = unknown> {
  onSuccess?: (data: T) => void;
  onError?: (error: Error) => void;
}

export function useApi<T = unknown>(options: UseApiOptions<T> = {}) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<T | null>(null);

  const execute = useCallback(async (apiCall: Promise<{ data: T }>) => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiCall;
      const result = response.data;
      setData(result);
      options.onSuccess?.(result);
      return result;
    } catch (err) {
      const error = err as Error;
      const errorMessage = (error as { response?: { data?: { message?: string } } }).response?.data?.message || error.message || 'Erro desconhecido';
      setError(errorMessage);
      options.onError?.(error);
      throw error;
    } finally {
      setLoading(false);
    }
  }, [options]);

  return { loading, error, data, execute };
}

export function useScrapePostsComments(options: UseApiOptions = {}) {
  const { loading, error, data, execute } = useApi(options);

  const scrape = useCallback(
    async (username: string, postsLimit = 5) => {
      return execute(
        apiService.scrapePostsComments({ username, posts_limit: postsLimit })
      );
    },
    [execute]
  );

  return { loading, error, data, scrape };
}

export function useSearchCreators(options: UseApiOptions = {}) {
  const { loading, error, data, execute } = useApi(options);

  const search = useCallback(
    async (usernames: string[]) => {
      return execute(apiService.searchMultiple(usernames));
    },
    [execute]
  );

  return { loading, error, data, search };
}

export function useGetInfluencerData(options: UseApiOptions = {}) {
  const { loading, error, data, execute } = useApi(options);

  const getInfluencer = useCallback(
    async (username: string) => {
      return execute(apiService.getInfluencerData(username));
    },
    [execute]
  );

  return { loading, error, data, getInfluencer };
}
