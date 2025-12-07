import { useState } from 'react';
import './index.css';
import { Sidebar } from './components/Sidebar';
import { Dashboard } from './pages/Dashboard';
import { Criadores } from './pages/Criadores';
import { Campanhas } from './pages/Campanhas';
import { Recomendacoes } from './pages/Recomendacoes';
import { Configuracoes } from './pages/Configuracoes';

function App() {
  const [activeMenu, setActiveMenu] = useState('dashboard');

  return (
    <div className="flex">
      <Sidebar activeMenu={activeMenu} setActiveMenu={setActiveMenu} />
      
      <main className="ml-56 w-[calc(100%-14rem)] min-h-screen bg-gray-50 p-8">
        {activeMenu === 'dashboard' && <Dashboard />}
        {activeMenu === 'campaigns' && <Campanhas />}
        {activeMenu === 'creators' && <Criadores />}
        {activeMenu === 'recommendations' && <Recomendacoes />}
        {activeMenu === 'settings' && <Configuracoes />}
      </main>
    </div>
  );
}

export default App;
