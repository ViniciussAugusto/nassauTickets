import React from 'react';

export default function Header({ activeTab, setActiveTab, user, onLogout }) {
  const tabs = [
    { id: 'totem', label: 'Totem (Cliente)' },
    { id: 'painel', label: 'Painel de Chamadas' },
    { id: 'atendente', label: 'Atendente (Guichê)' },
    ...(user?.is_gestor ? [{ id: 'gestor', label: 'Gestor & Relatórios' }] : [])
  ];

  return (
    <header className="topbar" role="banner">
      <div className="brand">
        <span className="brand-badge">UNINASSAU</span>
        <div>
          <h1>nassauTickets</h1>
          <p>Laboratório de Análises Clínicas</p>
        </div>
      </div>

      <nav className="nav-tabs" aria-label="Navegação principal do sistema">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
            aria-current={activeTab === tab.id ? 'page' : undefined}
          >
            {tab.label}
          </button>
        ))}
      </nav>

      <div className="user-status">
        {user ? (
          <>
            <span className="user-chip">
              {user.nome} ({user.is_gestor ? 'Gestor' : 'Atendente'})
            </span>
            <button type="button" className="btn btn-outline-light btn-sm" onClick={onLogout}>
              Sair
            </button>
          </>
        ) : (
          <span className="user-chip muted">Modo Público / Não autenticado</span>
        )}
      </div>
    </header>
  );
}