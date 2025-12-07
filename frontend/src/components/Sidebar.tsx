import React, { useState } from 'react';
import { Menu, X } from 'lucide-react';

interface SidebarProps {
  activeMenu: string;
  setActiveMenu: (menu: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeMenu, setActiveMenu }) => {
  const [isOpen, setIsOpen] = useState(false);

  const menuItems = [
    { id: 'dashboard', icon: '📊', label: 'Dashboard' },
    { id: 'campaigns', icon: '📢', label: 'Campanhas' },
    { id: 'creators', icon: '👤', label: 'Criadores' },
    { id: 'recommendations', icon: '⭐', label: 'Recomendações' },
    { id: 'ai-analysis', icon: '🤖', label: 'Análise IA' },
    { id: 'companies', icon: '🏢', label: 'Empresas' },
    { id: 'monitoring', icon: '📈', label: 'Monitoramento' },
    { id: 'discovery', icon: '🔍', label: 'Descoberta' },
    { id: 'analyses', icon: '📋', label: 'Análises' },
    { id: 'influencers', icon: '👥', label: 'Influenciadores' },
    { id: 'statistics', icon: '📊', label: 'Estatísticas' },
    { id: 'settings', icon: '⚙️', label: 'Configurações' },
    { id: 'api-test', icon: '🧪', label: 'Teste API' },
  ];

  const handleMenuClick = (menu: string) => {
    setActiveMenu(menu);
    setIsOpen(false);
  };

  return (
    <>
      {/* Mobile Hamburger Menu */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed top-4 left-4 z-50 md:hidden bg-purple-600 text-white p-2 rounded-lg hover:bg-purple-700"
      >
        {isOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
      </button>

      {/* Overlay for mobile */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 md:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar */}
      <div className={`fixed left-0 top-0 w-56 h-screen bg-gradient-to-b from-purple-600 to-purple-700 text-white shadow-lg z-50 transition-transform md:translate-x-0 ${
        isOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
      }`}>
        {/* Logo */}
        <div className="p-6 border-b border-purple-500">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-orange-500 rounded-full flex items-center justify-center font-bold text-lg">
              In
            </div>
            <div>
              <h1 className="text-2xl font-bold">Inbazz</h1>
              <p className="text-xs text-purple-200">Administrador</p>
            </div>
          </div>
        </div>

        {/* Create Campaign Button */}
        <div className="p-4 border-b border-purple-500">
          <button className="w-full bg-purple-500 hover:bg-purple-400 text-white font-semibold py-2 px-4 rounded-lg flex items-center justify-center gap-2 transition">
            <span>+</span>
            <span>Criar campanha</span>
          </button>
        </div>

        {/* Menu */}
        <nav className="p-4 space-y-2">
          <p className="text-xs text-purple-300 font-semibold uppercase tracking-wider mb-4">Menu</p>
          
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => handleMenuClick(item.id)}
              className={`w-full text-left px-4 py-3 rounded-lg flex items-center gap-3 transition ${
                activeMenu === item.id
                  ? 'bg-purple-500 text-white'
                  : 'text-purple-100 hover:bg-purple-500/50'
              }`}
            >
              <span className="text-lg">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        {/* Footer */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-purple-500 space-y-2">
          <p className="text-xs text-purple-300">Último acesso: hoje, 09:24</p>
        </div>
      </div>
    </>
  );
};
