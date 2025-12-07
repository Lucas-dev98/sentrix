import React from 'react';
import { ChevronDown, Search } from 'lucide-react';

interface HeaderProps {
  title: string;
  description?: string;
}

export const Header: React.FC<HeaderProps> = ({ title, description }) => {
  return (
    <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
      <div className="flex flex-col md:flex-row justify-between items-start gap-4 mb-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900">{title}</h1>
          {description && <p className="text-gray-600 mt-2 text-sm md:text-base">{description}</p>}
        </div>
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-2 w-full md:w-auto">
          <div className="flex items-center gap-2 bg-gray-100 rounded-lg px-3 py-2 w-full sm:w-auto">
            <span className="text-xs sm:text-sm font-medium text-gray-700 truncate">Marca: Inbazz Sorvetes</span>
            <ChevronDown size={16} className="text-gray-500 flex-shrink-0" />
          </div>
          <div className="flex items-center gap-2 bg-gray-100 rounded-lg px-3 py-2 w-full sm:w-auto">
            <span className="text-xs sm:text-sm font-medium text-gray-700 truncate">Período: Últimos 30 dias</span>
            <ChevronDown size={16} className="text-gray-500 flex-shrink-0" />
          </div>
        </div>
      </div>
      
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={20} />
        <input
          type="text"
          placeholder="Buscar criador por nome ou @handle"
          className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
        />
      </div>
    </div>
  );
};
