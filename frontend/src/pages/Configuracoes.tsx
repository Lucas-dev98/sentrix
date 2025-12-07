import React from 'react';
import { Header } from '../components/Header';

export const Configuracoes: React.FC = () => {
  return (
    <div>
      <Header 
        title="Configurações"
        description="Gerencie suas preferências e integrações"
      />
      <div className="bg-white rounded-lg shadow-md p-8">
        <p className="text-gray-600">Página de Configurações - Em Desenvolvimento</p>
      </div>
    </div>
  );
};
