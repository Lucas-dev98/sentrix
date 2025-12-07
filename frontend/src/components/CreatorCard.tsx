import React from 'react';

interface CreatorCardProps {
  name: string;
  platform: string;
  handle: string;
  category: string[];
  score: number;
  followers?: number;
}

export const CreatorCard: React.FC<CreatorCardProps> = ({
  name,
  platform,
  handle,
  category,
  score,
  followers,
}) => {
  return (
    <div className="bg-white rounded-lg shadow-md p-4 border-l-4 border-purple-600">
      <div className="flex items-start gap-4">
        <div className="w-10 md:w-12 h-10 md:h-12 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex-shrink-0" />
        
        <div className="flex-1 min-w-0">
          <h3 className="font-bold text-base md:text-lg text-gray-900 truncate">{name}</h3>
          <p className="text-xs md:text-sm text-gray-600 truncate">
            {platform} • <span className="font-semibold">@{handle}</span>
          </p>
          
          <div className="flex gap-2 mt-2 flex-wrap">
            {category.map((cat) => (
              <span key={cat} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded whitespace-nowrap">
                {cat}
              </span>
            ))}
          </div>

          <div className="mt-4 flex items-center justify-between gap-2">
            <div className="flex-1 min-w-0">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-gradient-to-r from-green-400 to-purple-600 h-2 rounded-full"
                  style={{ width: `${(score / 100) * 100}%` }}
                />
              </div>
            </div>
            <span className="font-bold text-purple-600 text-lg whitespace-nowrap">{score}/100</span>
          </div>

          {followers && (
            <p className="text-xs text-gray-600 mt-2">
              Seguidores: {followers.toLocaleString()}
            </p>
          )}
        </div>
      </div>
    </div>
  );
};
