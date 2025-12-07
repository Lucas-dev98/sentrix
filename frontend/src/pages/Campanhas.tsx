import React from 'react';
import { Header } from '../components/Header';

export const Campanhas: React.FC = () => {
  return (
    <div>
      <Header 
        title="Campanhas"
        description="Gerencie suas campanhas de influenciadores"
      />
      <div className="bg-white rounded-lg shadow-md p-8">
        <p className="text-gray-600">Página de Campanhas - Em Desenvolvimento</p>
      </div>
    </div>
  );
};
