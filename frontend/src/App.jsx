import React, { useEffect, useState } from 'react';
import Header from './components/Header';
import SystemAlertBanner from './components/SystemAlertBanner';
import TotemView from './components/TotemView';
import PanelView from './components/PanelView';
import AttendantView from './components/AttendantView';
import ManagerView from './components/ManagerView';
import { api } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('totem');
  const [token, setToken] = useState(() => localStorage.getItem('nassau_token') || '');
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('nassau_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [systemHealth, setSystemHealth] = useState({ status: 'ok', message: '' });

  async function verificarSaudeSistema() {
    try {
      const res = await api.health();
      if (res.status === 'ok') {
        setSystemHealth({ status: 'ok', message: '' });
      } else {
        setSystemHealth({
          status: 'degraded',
          message: 'Banco de dados indisponível no momento. Algumas operações podem falhar.'
        });
      }
    } catch (err) {
      setSystemHealth({ status: 'degraded', message: err.message });
    }
  }

  useEffect(() => {
    verificarSaudeSistema();
    const timer = setInterval(verificarSaudeSistema, 10000);
    return () => clearInterval(timer);
  }, []);

  function handleLoginSuccess(newToken, atendente) {
    setToken(newToken);
    setUser(atendente);
    localStorage.setItem('nassau_token', newToken);
    localStorage.setItem('nassau_user', JSON.stringify(atendente));
  }

  function handleLogout() {
    setToken('');
    setUser(null);
    localStorage.removeItem('nassau_token');
    localStorage.removeItem('nassau_user');
    if (activeTab === 'gestor') setActiveTab('atendente');
  }

  return (
    <div className="app-shell">
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        user={user}
        onLogout={handleLogout}
      />

      <SystemAlertBanner systemHealth={systemHealth} onRetry={verificarSaudeSistema} />

      <main className="main-container">
        {activeTab === 'totem' && <TotemView />}
        {activeTab === 'painel' && <PanelView onSystemStatusChange={setSystemHealth} />}
        {activeTab === 'atendente' && (
          <AttendantView
            token={token}
            user={user}
            onLoginSuccess={handleLoginSuccess}
          />
        )}
        {activeTab === 'gestor' && user?.is_gestor && <ManagerView token={token} />}
      </main>
    </div>
  );
}