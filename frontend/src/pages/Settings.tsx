import React, { useState } from 'react';
import { Header } from '../components/Header';
import { Settings as SettingsIcon, Save, Lock } from 'lucide-react';

export const Settings: React.FC = () => {
  const [settings, setSettings] = useState({
    brandName: 'Inbazz Sorvetes',
    email: 'admin@inbazz.com',
    notifications: {
      email: true,
      push: false,
      slack: false,
    },
    sentimentThreshold: {
      alert: 30,
      warning: 50,
    },
    integrations: {
      instagram: true,
      tiktok: true,
      youtube: true,
      twitter: false,
    },
  });

  const [isSaving, setIsSaving] = useState(false);

  const handleSave = () => {
    setIsSaving(true);
    setTimeout(() => {
      setIsSaving(false);
      alert('Configurações salvas com sucesso!');
    }, 1000);
  };

  return (
    <div>
      <Header 
        title="Configurações"
        description="Gerencie preferências, integrações e notificações."
      />

      <div className="grid grid-cols-3 gap-6">
        {/* Sidebar Menu */}
        <div className="bg-white rounded-lg shadow-md p-6 h-fit">
          <h3 className="font-bold text-gray-900 mb-4">Configurações</h3>
          <div className="space-y-2">
            {[
              { id: 'profile', label: 'Perfil' },
              { id: 'notifications', label: 'Notificações' },
              { id: 'integrations', label: 'Integrações' },
              { id: 'security', label: 'Segurança' },
              { id: 'billing', label: 'Plano' },
            ].map((item) => (
              <button
                key={item.id}
                className="w-full text-left px-4 py-3 rounded-lg text-gray-700 hover:bg-purple-50 transition"
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>

        {/* Main Settings */}
        <div className="col-span-2 space-y-6">
          {/* Profile Section */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6 flex items-center gap-2">
              <SettingsIcon size={24} />
              Perfil da Marca
            </h2>

            <div className="space-y-6">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Nome da Marca</label>
                <input
                  type="text"
                  value={settings.brandName}
                  onChange={(e) => setSettings({ ...settings, brandName: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Email de Administrador</label>
                <input
                  type="email"
                  value={settings.email}
                  onChange={(e) => setSettings({ ...settings, email: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-purple-500"
                />
              </div>
            </div>
          </div>

          {/* Notifications */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Preferências de Notificação</h2>

            <div className="space-y-4">
              {Object.entries(settings.notifications).map(([key, value]) => (
                <label key={key} className="flex items-center gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={value}
                    onChange={(e) =>
                      setSettings({
                        ...settings,
                        notifications: { ...settings.notifications, [key]: e.target.checked },
                      })
                    }
                    className="w-4 h-4 rounded border-gray-300 text-purple-600 focus:ring-purple-500"
                  />
                  <span className="font-semibold text-gray-700 capitalize">{key}</span>
                  <span className="text-gray-600 text-sm">
                    {key === 'email' && 'Receber alertas por email'}
                    {key === 'push' && 'Notificações push no navegador'}
                    {key === 'slack' && 'Integração com Slack'}
                  </span>
                </label>
              ))}
            </div>
          </div>

          {/* Sentiment Thresholds */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Limites de Sentimento</h2>

            <div className="space-y-6">
              <div>
                <div className="flex justify-between mb-2">
                  <label className="block text-sm font-semibold text-gray-700">Limiar de Alerta</label>
                  <span className="text-sm font-bold text-red-600">{settings.sentimentThreshold.alert}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={settings.sentimentThreshold.alert}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      sentimentThreshold: { ...settings.sentimentThreshold, alert: parseInt(e.target.value) },
                    })
                  }
                  className="w-full"
                />
                <p className="text-xs text-gray-600 mt-2">Alerta quando sentimento cair abaixo de {settings.sentimentThreshold.alert}%</p>
              </div>

              <div>
                <div className="flex justify-between mb-2">
                  <label className="block text-sm font-semibold text-gray-700">Limiar de Aviso</label>
                  <span className="text-sm font-bold text-yellow-600">{settings.sentimentThreshold.warning}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={settings.sentimentThreshold.warning}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      sentimentThreshold: { ...settings.sentimentThreshold, warning: parseInt(e.target.value) },
                    })
                  }
                  className="w-full"
                />
                <p className="text-xs text-gray-600 mt-2">Aviso quando sentimento cair abaixo de {settings.sentimentThreshold.warning}%</p>
              </div>
            </div>
          </div>

          {/* Integrations */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Integrações de Plataformas</h2>

            <div className="space-y-4">
              {Object.entries(settings.integrations).map(([key, value]) => (
                <div key={key} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                  <div>
                    <h3 className="font-semibold text-gray-900 capitalize">{key}</h3>
                    <p className="text-sm text-gray-600">
                      {value ? '✓ Conectado' : '○ Desconectado'}
                    </p>
                  </div>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={value}
                      onChange={(e) =>
                        setSettings({
                          ...settings,
                          integrations: { ...settings.integrations, [key]: e.target.checked },
                        })
                      }
                      className="w-4 h-4 rounded border-gray-300 text-purple-600 focus:ring-purple-500"
                    />
                  </label>
                </div>
              ))}
            </div>
          </div>

          {/* Security */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6 flex items-center gap-2">
              <Lock size={24} />
              Segurança
            </h2>

            <button className="w-full px-4 py-3 border border-gray-300 rounded-lg font-semibold text-gray-700 hover:bg-gray-50 transition">
              Alterar Senha
            </button>

            <div className="mt-4 p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-blue-800">
                ℹ️ Sua senha foi alterada pela última vez há 30 dias. Recomendamos alterá-la a cada 90 dias.
              </p>
            </div>
          </div>

          {/* Save Button */}
          <div className="flex gap-3">
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="flex items-center gap-2 px-6 py-3 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-400 text-white rounded-lg font-semibold transition"
            >
              <Save size={20} />
              {isSaving ? 'Salvando...' : 'Salvar Alterações'}
            </button>
            <button className="px-6 py-3 border border-gray-300 rounded-lg font-semibold text-gray-700 hover:bg-gray-50 transition">
              Cancelar
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
