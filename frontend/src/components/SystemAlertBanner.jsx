import React from 'react';

export default function SystemAlertBanner({ systemHealth, onRetry }) {
  if (systemHealth.status === 'ok') return null;

  return (
    <div className="contingency-banner" role="alert" aria-live="assertive">
      <div>
        <strong>Modo de Contingência Ativo:</strong>{' '}
        {systemHealth.message ||
          'Instabilidade detectada na comunicação com o servidor ou banco de dados. Tentando reconexão automática...'}
      </div>
      <button type="button" className="btn btn-sm btn-warning" onClick={onRetry}>
        Tentar Reconectar Agora
      </button>
    </div>
  );
}