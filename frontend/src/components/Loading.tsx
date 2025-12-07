import React from 'react';

export const Skeleton: React.FC<{ className?: string; count?: number }> = ({ className = '', count = 1 }) => {
  return (
    <>
      {Array(count)
        .fill(0)
        .map((_, i) => (
          <div
            key={i}
            className={`bg-gradient-to-r from-gray-200 via-gray-100 to-gray-200 rounded animate-pulse ${className}`}
          />
        ))}
    </>
  );
};

export const SkeletonCard: React.FC = () => (
  <div className="bg-white rounded-lg shadow-md p-6 space-y-4">
    <Skeleton className="h-6 w-3/4" />
    <Skeleton className="h-4 w-full" />
    <Skeleton className="h-4 w-5/6" />
    <div className="pt-2 flex gap-2">
      <Skeleton className="h-10 w-24" />
      <Skeleton className="h-10 w-24" />
    </div>
  </div>
);

export const SkeletonTable: React.FC<{ rows?: number; columns?: number }> = ({ rows = 5, columns = 4 }) => (
  <div className="bg-white rounded-lg shadow-md p-6">
    <div className="space-y-3">
      {Array(rows)
        .fill(0)
        .map((_, i) => (
          <div key={i} className="flex gap-4">
            {Array(columns)
              .fill(0)
              .map((_, j) => (
                <Skeleton key={j} className="h-4 flex-1" />
              ))}
          </div>
        ))}
    </div>
  </div>
);

export const SkeletonGrid: React.FC<{ count?: number; columns?: number }> = ({ count = 6, columns = 3 }) => (
  <div className={`grid grid-cols-${columns} gap-6`}>
    {Array(count)
      .fill(0)
      .map((_, i) => (
        <SkeletonCard key={i} />
      ))}
  </div>
);

export const LoadingSpinner: React.FC<{ message?: string }> = ({ message = 'Carregando...' }) => (
  <div className="flex flex-col items-center justify-center py-12">
    <div className="relative w-12 h-12">
      <div className="absolute inset-0 bg-gradient-to-r from-purple-600 to-cyan-500 rounded-full animate-spin"></div>
      <div className="absolute inset-1 bg-white rounded-full"></div>
    </div>
    <p className="mt-4 text-gray-600 font-medium">{message}</p>
  </div>
);

export const ErrorBoundary: React.FC<{ error: string; onRetry?: () => void }> = ({ error, onRetry }) => (
  <div className="bg-red-50 border border-red-200 rounded-lg p-6">
    <h3 className="text-red-800 font-bold mb-2">Oops! Algo deu errado</h3>
    <p className="text-red-700 text-sm mb-4">{error}</p>
    {onRetry && (
      <button
        onClick={onRetry}
        className="bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-4 rounded-lg transition-colors"
      >
        Tentar Novamente
      </button>
    )}
  </div>
);
