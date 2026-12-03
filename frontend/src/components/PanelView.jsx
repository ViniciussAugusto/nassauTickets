import React, { useEffect, useRef, useState } from 'react';
import { api } from '../services/api';

const TIPO_LABEL = {
  SP: 'Senha Prioritária',
  SE: 'Retirada de Exames',
  SG: 'Senha Geral'
};

export function falarChamada(texto) {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(texto);
    utterance.lang = 'pt-BR';
    utterance.rate = 0.95;
    window.speechSynthesis.speak(utterance);
  } catch {
    // Ignora falhas de reprodução bloqueadas pelo navegador antes de interação do usuário
  }
}

export default function PanelView({ onSystemStatusChange }) {
  const [painel, setPainel] = useState(null);
  const [audioHabilitado, setAudioHabilitado] = useState(true);
  const [erroPainel, setErroPainel] = useState('');
  const ultimaAssinaturaRef = useRef('');

  async function carregarPainel() {
    try {
      const data = await api.obterPainel();
      setPainel(data);
      setErroPainel('');
      if (onSystemStatusChange) {
        onSystemStatusChange({ status: 'ok', message: '' });
      }

      const topo = data.ultimas_chamadas?.[0];
      if (topo) {
        const assinatura = `${topo.id}-${topo.estado}-${topo.chamada_em}`;
        if (ultimaAssinaturaRef.current && ultimaAssinaturaRef.current !== assinatura && audioHabilitado) {
          const prefixo = topo.ultima_chamada ? 'Última chamada. ' : '';
          const frase = `${prefixo}${TIPO_LABEL[topo.tipo] || topo.tipo}, senha ${topo.codigo}, guichê ${topo.guiche_numero}.`;
          falarChamada(frase);
        }
        ultimaAssinaturaRef.current = assinatura;
      }
    } catch (err) {
      setErroPainel(err.message);
      if (onSystemStatusChange) {
        onSystemStatusChange({
          status: 'degraded',
          message: 'Painel em contingência: falha ao consultar o servidor ou banco de dados.'
        });
      }
    }
  }

  useEffect(() => {
    carregarPainel();
    const interval = setInterval(carregarPainel, 3000);
    return () => clearInterval(interval);
  }, [audioHabilitado]);

  const destaque = painel?.ultimas_chamadas?.[0] || null;
  const historico = painel?.ultimas_chamadas?.slice(1, 5) || [];

  return (
    <section className="card-section" aria-labelledby="painel-heading">
      <div className="section-header row-between">
        <div>
          <h2 id="painel-heading">Painel de Chamadas (5 Últimas Senhas)</h2>
          <p>{painel?.mensagem_status || 'Acompanhamento em tempo real das chamadas por guichê.'}</p>
        </div>
        <div className="panel-controls">
          <button
            type="button"
            className={`btn ${audioHabilitado ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => {
              const proximo = !audioHabilitado;
              setAudioHabilitado(proximo);
              if (proximo) falarChamada('Áudio do painel ativado.');
            }}
          >
            {audioHabilitado ? 'Áudio Ativado' : 'Ativar Áudio'}
          </button>
        </div>
      </div>

      {erroPainel && (
        <div className="alert alert-error" role="alert">
          <strong>Aviso de Indisponibilidade:</strong> {erroPainel}. Exibindo últimos dados em cache local.
        </div>
      )}

      <div className="panel-layout">
        <div className={`panel-highlight ${destaque?.ultima_chamada ? 'last-call-pulse' : ''}`}>
          <span className="badge-live">CHAMADA ATUAL</span>
          {destaque ? (
            <>
              {destaque.ultima_chamada && <div className="ultima-chamada-tag">ÚLTIMA CHAMADA</div>}
              <div className="highlight-code">{destaque.codigo}</div>
              <div className="highlight-type">{TIPO_LABEL[destaque.tipo] || destaque.tipo}</div>
              <div className="highlight-guiche">GUICHÊ {destaque.guiche_numero}</div>
              <small>Estado: {destaque.estado}</small>
            </>
          ) : (
            <p className="empty-state">Nenhuma senha chamada até o momento.</p>
          )}
        </div>

        <div className="panel-history">
          <h3>Últimas Chamadas (Máx. 5)</h3>
          {historico.length === 0 && !destaque ? (
            <p className="empty-state">Aguardando primeiras chamadas do expediente.</p>
          ) : (
            <ul className="history-list">
              {(painel?.ultimas_chamadas || []).map((item, idx) => (
                <li key={`${item.id}-${idx}`} className="history-item">
                  <div>
                    <strong>{item.codigo}</strong>
                    <span className={`pill pill-${item.tipo.toLowerCase()}`}>{item.tipo}</span>
                    {item.ultima_chamada && <span className="pill pill-warn">Última chamada</span>}
                  </div>
                  <div className="history-meta">
                    <span>Guichê {item.guiche_numero}</span>
                    <small>{item.chamada_em ? new Date(item.chamada_em).toLocaleTimeString('pt-BR') : ''}</small>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}