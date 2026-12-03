import React, { useState } from 'react';
import { api } from '../services/api';

const OPCOES_SENHA = [
  {
    tipo: 'SP',
    titulo: 'Senha Prioritária (SP)',
    descricao: 'Idosos, gestantes, lactantes, pessoas com deficiência ou mobilidade reduzida.',
    cor: 'card-sp'
  },
  {
    tipo: 'SE',
    titulo: 'Retirada de Exames (SE)',
    descricao: 'Atendimento rápido exclusivo para retirada de resultados de exames.',
    cor: 'card-se'
  },
  {
    tipo: 'SG',
    titulo: 'Senha Geral (SG)',
    descricao: 'Atendimento geral, agendamentos e coletas laboratoriais.',
    cor: 'card-sg'
  }
];

export default function TotemView({ onTicketIssued }) {
  const [loadingTipo, setLoadingTipo] = useState(null);
  const [ultimaSenha, setUltimaSenha] = useState(null);
  const [erro, setErro] = useState('');

  async function handleEmitir(tipo) {
    setErro('');
    setLoadingTipo(tipo);
    try {
      const criada = await api.emitirSenha(tipo);
      setUltimaSenha(criada);
      if (onTicketIssued) onTicketIssued();
    } catch (err) {
      setErro(err.message);
    } finally {
      setLoadingTipo(null);
    }
  }

  return (
    <section className="card-section" aria-labelledby="totem-heading">
      <div className="section-header">
        <h2 id="totem-heading">Totem de Autoatendimento (Agente Cliente)</h2>
        <p>Selecione o tipo de atendimento abaixo. Nenhuma informação pessoal é exigida (LGPD).</p>
      </div>

      {erro && (
        <div className="alert alert-error" role="alert">
          {erro}
        </div>
      )}

      <div className="totem-grid">
        {OPCOES_SENHA.map((op) => (
          <button
            key={op.tipo}
            type="button"
            className={`totem-btn ${op.cor}`}
            disabled={loadingTipo !== null}
            onClick={() => handleEmitir(op.tipo)}
          >
            <span className="totem-sigla">{op.tipo}</span>
            <strong>{op.titulo}</strong>
            <span>{op.descricao}</span>
            <small>{loadingTipo === op.tipo ? 'Emitindo senha...' : 'Toque para emitir'}</small>
          </button>
        ))}
      </div>

      {ultimaSenha && (
        <div className="ticket-receipt" role="status" aria-live="polite">
          <h3>Senha Emitida com Sucesso</h3>
          <div className="ticket-code">{ultimaSenha.codigo}</div>
          <p>
            Tipo: <strong>{ultimaSenha.tipo}</strong> | Estado: <strong>{ultimaSenha.estado}</strong>
          </p>
          <p>
            Emitida em: {new Date(ultimaSenha.emitida_em).toLocaleTimeString('pt-BR')} — Aguarde a chamada no painel.
          </p>
        </div>
      )}
    </section>
  );
}