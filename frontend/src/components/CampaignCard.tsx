import React from 'react';

interface CampaignCardProps {
  name: string;
  segment: string;
  creators: number;
  posts: number;
  sentiment: number;
  sentimentType: 'positive' | 'neutral' | 'negative';
}

export const CampaignCard: React.FC<CampaignCardProps> = ({
  name,
  segment,
  creators,
  posts,
  sentiment,
  sentimentType,
}) => {
  const getBadgeColor = () => {
    if (sentimentType === 'positive') return 'bg-green-100 text-green-800';
    if (sentimentType === 'neutral') return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const getSentimentPercentage = () => {
    if (sentimentType === 'positive') return `${sentiment}% positivo`;
    if (sentimentType === 'neutral') return `${sentiment}% neutro`;
    return `${sentiment}% negativo`;
  };

  return (
    <tr className="border-b hover:bg-gray-50 transition text-sm md:text-base">
      <td className="px-2 md:px-6 py-4 font-semibold text-gray-900">{name}</td>
      <td className="px-2 md:px-6 py-4 text-gray-600 hidden sm:table-cell">{segment}</td>
      <td className="px-2 md:px-6 py-4 text-center">{creators}</td>
      <td className="px-2 md:px-6 py-4 text-center hidden md:table-cell">{posts}</td>
      <td className="px-2 md:px-6 py-4 text-center">
        <span className={`inline-flex items-center px-2 md:px-3 py-1 rounded-full text-xs md:text-sm font-semibold ${getBadgeColor()}`}>
          {getSentimentPercentage()}
        </span>
      </td>
      <td className="px-2 md:px-6 py-4 text-right">
        <button className="text-purple-600 hover:text-purple-700 font-semibold text-xs md:text-base">Detalhes</button>
      </td>
    </tr>
  );
};
