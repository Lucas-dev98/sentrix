import React from 'react';
import { LogOut, User, Lock, Bell } from 'lucide-react';
import { Header } from '../components/Header';
import { useAuth } from '../context/AuthContext';

export const Configuracoes: React.FC = () => {
  const { logout, user } = useAuth();

  const handleLogout = () => {
    if (confirm('Tem certeza que deseja sair?')) {
      logout();
      window.location.reload();
    }
  };

  return (
    <div>
      <Header 
        title="Configurações"
        description="Gerencie suas preferências e integrações"
      />
      
      <div className="space-y-6">
        {/* Perfil */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
            <User className="w-5 h-5 text-purple-600" />
            Meu Perfil
          </h2>
          <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
            <p className="text-sm text-gray-600 mb-1">Email</p>
            <p className="text-gray-800 font-medium">{user?.email}</p>
          </div>
        </div>

        {/* Segurança */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
            <Lock className="w-5 h-5 text-purple-600" />
            Segurança
          </h2>
          <button className="bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-lg transition-colors">
            Alterar Senha
          </button>
        </div>

        {/* Notificações */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
            <Bell className="w-5 h-5 text-purple-600" />
            Notificações
          </h2>
          <div className="space-y-3">
            {['Email sobre novas campanhas', 'Alertas de sentimento negativo', 'Resumo semanal'].map((notif) => (
              <label key={notif} className="flex items-center gap-3 cursor-pointer">
                <input type="checkbox" defaultChecked className="w-4 h-4 text-purple-600" />
                <span className="text-gray-700">{notif}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Logout */}
        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-500">
          <h2 className="text-lg font-bold text-gray-800 mb-2 flex items-center gap-2">
            <LogOut className="w-5 h-5 text-red-600" />
            Sair
          </h2>
          <p className="text-gray-600 text-sm mb-4">Encerre sua sessão de forma segura</p>
          <button
            onClick={handleLogout}
            className="bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-6 rounded-lg transition-colors flex items-center gap-2"
          >
            <LogOut className="w-4 h-4" />
            Sair da Conta
          </button>
        </div>
      </div>
    </div>
  );
};
