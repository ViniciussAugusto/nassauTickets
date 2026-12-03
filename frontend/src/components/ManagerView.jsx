import React, { useEffect, useState } from 'react';
import { api } from '../services/api';

export default function ManagerView({ token }) {
  const [periodo, setPeriodo] = useState('diario');
  const [referencia, setReferencia] = useState('');
  const [relatorio, setRelatorio] = useState(null);
  const [erro, setErro] = useState('');
  const [feedback, setFeedback] = useState('');

  // Formulários de cadastro
  const [novoNome, setNovoNome] = useState('');
  const [novaMatricula, setNovaMatricula] = useState('');
  const [novaSenha, setNovaSenha] = useState('');
  const [novoGuicheNum, setNovoGuicheNum] = useState('');
  const [novoGuicheDesc, setNovoGuicheDesc] = useState('');

  async function carregarRelatorio() {
    setErro('');
    try {
      const data = await api.obterRelatorios(periodo, referencia || null, token);
      setRelatorio(data);
    } catch (err) {
      setErro(err.message);
    }
  }

  useEffect(() => {
    carregarRelatorio();
  }, [periodo]);

  async function handleCadastrarAtendente(e) {
    e.preventDefault();
    setErro('');
    setFeedback('');
    try {
      await api.criarAtendente(
        {
          nome: novoNome,
          matricula: novaMatricula,
          senha: novaSenha,
          is_gestor: false
        },
        token
      );
      setFeedback(`Atendente ${novoNome} cadastrado com sucesso.`);
      setNovoNome('');
      setNovaMatricula('');
      setNovaSenha('');
    } catch (err) {
      setErro(err.message);
    }
  }

  async function handleCadastrarGuiche(e) {
    e.preventDefault();
    setErro('');
    setFeedback('');
    try {
      await api.criarGuiche(
        {
          numero: Number(novoGuicheNum),
          descricao: novoGuicheDesc
        },
        token
      );
      setFeedback(`Guichê ${novoGuicheNum} cadastrado com sucesso.`);
      setNovoGuicheNum('');
      setNovoGuicheDesc('');
    } catch (err) {
      setErro(err.message);
    }
  }

  async function handleEncerrarExpediente() {
    setErro('');
    setFeedback('');
    try {
      const res = await api.encerrarExpediente(token);
      setFeedback(`${res.mensagem} Senhas descartadas: ${res.senhas_descartadas}.`);
      carregarRelatorio();
    } catch (err) {
      setErro(err.message);
    }
  }

  return (
    <section className="card-section" aria-labelledby="gestor-heading">
      <div className="section-header row-between">
        <div>
          <h2 id="gestor-heading">Painel do Gestor — Relatórios, Auditoria e Cadastros</h2>
          <p>Acompanhamento de desempenho, tempo médio (TM), relatórios diários/mensais e cadastros.</p>
        </div>

        <div className="filter-bar">
          <select value={periodo} onChange={(e) => setPeriodo(e.target.value)}>
            <option value="diario">Relatório Diário</option>
            <option value="mensal">Relatório Mensal</option>
          </select>
          <input
            type="text"
            placeholder={periodo === 'diario' ? 'YYYY-MM-DD (opcional)' : 'YYYY-MM (opcional)'}
            value={referencia}
            onChange={(e) => setReferencia(e.target.value)}
          />
          <button type="button" className="btn btn-primary" onClick={carregarRelatorio}>
            Gerar Relatório
          </button>
          <button type="button" className="btn btn-danger" onClick={handleEncerrarExpediente}>
            Encerrar Expediente (Descartar Fila)
          </button>
        </div>
      </div>

      {erro && <div className="alert alert-error">{erro}</div>}
      {feedback && <div className="alert alert-success">{feedback}</div>}

      {relatorio && (
        <>
          <div className="kpi-grid">
            <div className="kpi-card">
              <span>Total Emitidas</span>
              <strong>{relatorio.quantitativo_geral_emitidas}</strong>
              <small>
                SP: {relatorio.emitidas_por_prioridade.SP} | SE: {relatorio.emitidas_por_prioridade.SE} | SG:{' '}
                {relatorio.emitidas_por_prioridade.SG}
              </small>
            </div>
            <div className="kpi-card">
              <span>Total Atendidas</span>
              <strong>{relatorio.quantitativo_geral_atendidas}</strong>
              <small>
                SP: {relatorio.atendidas_por_prioridade.SP} | SE: {relatorio.atendidas_por_prioridade.SE} | SG:{' '}
                {relatorio.atendidas_por_prioridade.SG}
              </small>
            </div>
            <div className="kpi-card">
              <span>Taxa de Abandono / Não Atendidas</span>
              <strong>{relatorio.desempenho.taxa_abandono_percentual}%</strong>
              <small>Não atendidas total: {relatorio.desempenho.taxa_nao_atendimento_percentual}%</small>
            </div>
            <div className="kpi-card">
              <span>TM Realizado Médio</span>
              <strong>{relatorio.desempenho.tm_realizado_medio_segundos}s</strong>
              <small>Ciclo atual: {relatorio.desempenho.proximo_ciclo_sugerido}</small>
            </div>
          </div>

          <h3>Relatório Detalhado das Senhas</h3>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Senha</th>
                  <th>Tipo</th>
                  <th>Estado</th>
                  <th>Emissão</th>
                  <th>Atendimento</th>
                  <th>Guichê</th>
                </tr>
              </thead>
              <tbody>
                {relatorio.detalhado.map((item) => (
                  <tr key={item.codigo}>
                    <td>{item.codigo}</td>
                    <td>{item.tipo}</td>
                    <td>{item.estado}</td>
                    <td>{new Date(item.emitida_em).toLocaleString('pt-BR')}</td>
                    <td>{item.atendimento_em ? new Date(item.atendimento_em).toLocaleString('pt-BR') : '—'}</td>
                    <td>{item.guiche || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h3>Relatório de Auditoria</h3>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Senha</th>
                  <th>Atendente (AA)</th>
                  <th>Guichê</th>
                  <th>1ª Chamada</th>
                  <th>2ª Chamada</th>
                  <th>Início Atendimento</th>
                  <th>Finalização</th>
                </tr>
              </thead>
              <tbody>
                {relatorio.auditoria.map((aud, idx) => (
                  <tr key={`${aud.senha}-${idx}`}>
                    <td>{aud.senha}</td>
                    <td>{aud.atendente}</td>
                    <td>{aud.guiche}</td>
                    <td>{aud.primeira_chamada_em ? new Date(aud.primeira_chamada_em).toLocaleTimeString('pt-BR') : '—'}</td>
                    <td>{aud.segunda_chamada_em ? new Date(aud.segunda_chamada_em).toLocaleTimeString('pt-BR') : '—'}</td>
                    <td>{aud.inicio_atendimento_em ? new Date(aud.inicio_atendimento_em).toLocaleTimeString('pt-BR') : '—'}</td>
                    <td>{aud.fim_atendimento_em ? new Date(aud.fim_atendimento_em).toLocaleTimeString('pt-BR') : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      <div className="forms-two-col">
        <form onSubmit={handleCadastrarAtendente} className="control-card form-stack">
          <h3>Cadastrar Novo Atendente (AA)</h3>
          <input
            type="text"
            placeholder="Nome completo"
            value={novoNome}
            onChange={(e) => setNovoNome(e.target.value)}
            required
          />
          <input
            type="text"
            placeholder="Matrícula"
            value={novaMatricula}
            onChange={(e) => setNovaMatricula(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Senha de acesso"
            value={novaSenha}
            onChange={(e) => setNovaSenha(e.target.value)}
            required
          />
          <button type="submit" className="btn btn-primary">
            Salvar Atendente
          </button>
        </form>

        <form onSubmit={handleCadastrarGuiche} className="control-card form-stack">
          <h3>Cadastrar Novo Guichê</h3>
          <input
            type="number"
            placeholder="Número do guichê (ex: 3)"
            value={novoGuicheNum}
            onChange={(e) => setNovoGuicheNum(e.target.value)}
            required
          />
          <input
            type="text"
            placeholder="Descrição (ex: Guichê 03 - Coleta)"
            value={novoGuicheDesc}
            onChange={(e) => setNovoGuicheDesc(e.target.value)}
            required
          />
          <button type="submit" className="btn btn-primary">
            Salvar Guichê
          </button>
        </form>
      </div>
    </section>
  );
}