import { useState } from 'react';
import './index.css';
import { useAuth } from './context/AuthContext';
import { Sidebar } from './components/Sidebar';
import Login from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { Criadores } from './pages/Criadores';
import { Campanhas } from './pages/Campanhas';
import { Recomendacoes } from './pages/Recomendacoes';
import { Configuracoes } from './pages/Configuracoes';
import { ApiTest } from './pages/ApiTest';
import { AICreatorAnalysis } from './pages/AICreatorAnalysis';

function App() {
  const { isAuthenticated, login } = useAuth();
  const [activeMenu, setActiveMenu] = useState('dashboard');

  if (!isAuthenticated) {
    return <Login onLoginSuccess={(token) => login(localStorage.getItem('user_email') || '', token)} />;
  }

  return (
    <div className="flex">
      <Sidebar activeMenu={activeMenu} setActiveMenu={setActiveMenu} />
      
      <main className="md:ml-56 w-full md:w-[calc(100%-14rem)] min-h-screen bg-gray-50 md:p-8 p-4 pt-16 md:pt-8">
        {activeMenu === 'dashboard' && <Dashboard />}
        {activeMenu === 'campaigns' && <Campanhas />}
        {activeMenu === 'creators' && <Criadores />}
        {activeMenu === 'recommendations' && <Recomendacoes />}
        {activeMenu === 'ai-analysis' && <AICreatorAnalysis />}
        {activeMenu === 'settings' && <Configuracoes />}
        {activeMenu === 'api-test' && <ApiTest />}
      </main>
    </div>
  );
}

export default App;
