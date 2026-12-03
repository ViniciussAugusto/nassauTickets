import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import { falarChamada } from './PanelView';

export default function AttendantView({ token, user, onLoginSuccess }) {
  const [matricula, setMatricula] = useState('01257857');
  const [senhaLogin, setSenhaLogin] = useState('1234');
  const [guiches, setGuiches] = useState([]);
  const [guicheSelecionado, setGuicheSelecionado] = useState('');
  const [filaAtiva, setFilaAtiva] = useState([]);
  const [senhaAtual, setSenhaAtual] = useState(null);
  const [mensagem, setMensagem] = useState('');
  const [erro, setErro] = useState('');
  const [carregando, setCarregando] = useState(false);

  async function carregarDadosAtendente() {
    if (!token) return;
    try {
      const [listaGuiches, listaFila] = await Promise.all([
        api.listarGuiches(token),
        api.listarFilaAtiva(token)
      ]);
      setGuiches(listaGuiches);
      if (!guicheSelecionado && listaGuiches.length > 0) {
        setGuicheSelecionado(String(listaGuiches[0].id));
      }
      setFilaAtiva(listaFila);

      const emCurso = listaFila.find(
        (s) =>
          ['CHAMADA', 'CHAMADA_NOVAMENTE', 'EM_ATENDIMENTO'].includes(s.estado) &&
          s.atendente_nome === user?.nome
      );
      if (emCurso) setSenhaAtual(emCurso);
    } catch (err) {
      setErro(err.message);
    }
  }

  useEffect(() => {
    carregarDadosAtendente();
  }, [token]);

  async function handleLogin(e) {
    e.preventDefault();
    setErro('');
    setCarregando(true);
    try {
      const res = await api.login(matricula, senhaLogin);
      onLoginSuccess(res.access_token, res.atendente);
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  async function handleChamarProxima() {
    setErro('');
    setMensagem('');
    setCarregando(true);
    try {
      const res = await api.chamarProxima(guicheSelecionado, token);
      setSenhaAtual(res.senha);
      setMensagem(res.mensagem_audio);
      falarChamada(res.mensagem_audio);
      await carregarDadosAtendente();
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  async function handleChamarNovamente() {
    if (!senhaAtual) return;
    setErro('');
    setMensagem('');
    setCarregando(true);
    try {
      const res = await api.chamarNovamente(senhaAtual.id, token);
      setSenhaAtual(res.senha);
      setMensagem(res.mensagem_audio);
      falarChamada(res.mensagem_audio);
      await carregarDadosAtendente();
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  async function handleIniciar() {
    if (!senhaAtual) return;
    setErro('');
    setCarregando(true);
    try {
      const atualizada = await api.iniciarAtendimento(senhaAtual.id, token);
      setSenhaAtual(atualizada);
      setMensagem(`Atendimento iniciado para a senha ${atualizada.codigo}.`);
      await carregarDadosAtendente();
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  async function handleFinalizar() {
    if (!senhaAtual) return;
    setErro('');
    setCarregando(true);
    try {
      const finalizada = await api.finalizarAtendimento(senhaAtual.id, token);
      setMensagem(
        `Atendimento finalizado para ${finalizada.codigo} (Duração: ${finalizada.duracao_segundos || 0}s).`
      );
      setSenhaAtual(null);
      await carregarDadosAtendente();
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  async function handleNaoCompareceu() {
    if (!senhaAtual) return;
    setErro('');
    setCarregando(true);
    try {
      const marcada = await api.marcarNaoCompareceu(senhaAtual.id, token);
      setMensagem(`Senha ${marcada.codigo} marcada como NÃO COMPARECEU após 2 chamadas.`);
      setSenhaAtual(null);
      await carregarDadosAtendente();
    } catch (err) {
      setErro(err.message);
    } finally {
      setCarregando(false);
    }
  }

  if (!token) {
    return (
      <section className="card-section auth-box" aria-labelledby="login-heading">
        <h2 id="login-heading">Acesso Restrito — Agente Atendente (AA)</h2>
        <p>Informe sua matrícula e senha para operar o guichê.</p>

        {erro && <div className="alert alert-error">{erro}</div>}

        <form onSubmit={handleLogin} className="form-stack">
          <label>
            Matrícula
            <input
              type="text"
              value={matricula}
              onChange={(e) => setMatricula(e.target.value)}
              required
            />
          </label>
          <label>
            Senha
            <input
              type="password"
              value={senhaLogin}
              onChange={(e) => setSenhaLogin(e.target.value)}
              required
            />
          </label>
          <button type="submit" className="btn btn-primary" disabled={carregando}>
            {carregando ? 'Autenticando...' : 'Entrar no Sistema'}
          </button>
        </form>
        <small className="hint">
          Credenciais iniciais: Gestor <code>01257857</code> / <code>1234</code> | Atendente{' '}
          <code>01806068</code> / <code>1234</code>
        </small>
      </section>
    );
  }

  const aguardando = filaAtiva.filter((s) => s.estado === 'AGUARDANDO');

  return (
    <section className="card-section" aria-labelledby="aa-heading">
      <div className="section-header row-between">
        <div>
          <h2 id="aa-heading">Console de Atendimento — Guichê</h2>
          <p>Qualquer guichê atende qualquer prioridade seguindo o ciclo [SP] → [SE | SG].</p>
        </div>

        <div className="guiche-selector">
          <label htmlFor="select-guiche">Guichê Ativo:</label>
          <select
            id="select-guiche"
            value={guicheSelecionado}
            onChange={(e) => setGuicheSelecionado(e.target.value)}
          >
            {guiches.map((g) => (
              <option key={g.id} value={g.id}>
                Guichê {g.numero} — {g.descricao}
              </option>
            ))}
          </select>
        </div>
      </div>

      {erro && <div className="alert alert-error">{erro}</div>}
      {mensagem && <div className="alert alert-success">{mensagem}</div>}

      <div className="attendant-grid">
        <div className="control-card">
          <h3>Controle da Senha Atual</h3>
          {senhaAtual ? (
            <div className="active-ticket-box">
              <div className="ticket-code">{senhaAtual.codigo}</div>
              <p>
                Tipo: <strong>{senhaAtual.tipo}</strong> | Estado:{' '}
                <span className="pill">{senhaAtual.estado}</span>
              </p>
              <p>Chamadas realizadas: {senhaAtual.quantidade_chamadas}</p>

              <div className="action-buttons">
                {['CHAMADA', 'CHAMADA_NOVAMENTE'].includes(senhaAtual.estado) && (
                  <>
                    <button
                      type="button"
                      className="btn btn-warning"
                      disabled={carregando}
                      onClick={handleChamarNovamente}
                    >
                      Chamar Novamente (Última Chamada)
                    </button>
                    <button
                      type="button"
                      className="btn btn-primary"
                      disabled={carregando}
                      onClick={handleIniciar}
                    >
                      Iniciar Atendimento
                    </button>
                    {senhaAtual.quantidade_chamadas >= 2 && (
                      <button
                        type="button"
                        className="btn btn-danger"
                        disabled={carregando}
                        onClick={handleNaoCompareceu}
                      >
                        Não Compareceu (Abandono)
                      </button>
                    )}
                  </>
                )}

                {senhaAtual.estado === 'EM_ATENDIMENTO' && (
                  <button
                    type="button"
                    className="btn btn-success"
                    disabled={carregando}
                    onClick={handleFinalizar}
                  >
                    Encerrar Atendimento
                  </button>
                )}
              </div>
            </div>
          ) : (
            <div className="empty-box">
              <p>Nenhuma senha vinculada ao seu guichê no momento.</p>
              <button
                type="button"
                className="btn btn-primary btn-lg"
                disabled={carregando || !guicheSelecionado}
                onClick={handleChamarProxima}
              >
                Chamar Próxima Senha
              </button>
            </div>
          )}
        </div>

        <div className="control-card">
          <div className="row-between">
            <h3>Senhas Aguardando na Fila ({aguardando.length})</h3>
            <button type="button" className="btn btn-sm" onClick={carregarDadosAtendente}>
              Atualizar
            </button>
          </div>
          {aguardando.length === 0 ? (
            <p className="empty-state">Fila vazia no momento.</p>
          ) : (
            <ul className="queue-list">
              {aguardando.map((s) => (
                <li key={s.id} className="queue-item">
                  <strong>{s.codigo}</strong>
                  <span className={`pill pill-${s.tipo.toLowerCase()}`}>{s.tipo}</span>
                  <small>Emitida às {new Date(s.emitida_em).toLocaleTimeString('pt-BR')}</small>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}