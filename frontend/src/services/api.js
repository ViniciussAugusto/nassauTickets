const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}, token = null) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {})
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers
    });
  } catch {
    const err = new Error('Falha de comunicação com o servidor (Backend indisponível).');
    err.isNetworkError = true;
    throw err;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const err = new Error(data.detail || `Erro HTTP ${response.status}`);
    err.status = response.status;
    throw err;
  }

  return data;
}

export const api = {
  health: () => request('/health'),

  // AC - Totem (anônimo)
  emitirSenha: (tipo) =>
    request('/senhas/emitir', {
      method: 'POST',
      body: JSON.stringify({ tipo })
    }),
  listarSenhasHoje: () => request('/senhas/hoje'),

  // Painel de Chamadas
  obterPainel: () => request('/painel'),

  // AA - Autenticação e Atendimento
  login: (matricula, senha) =>
    request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ matricula, senha })
    }),
  me: (token) => request('/auth/me', {}, token),
  listarGuiches: (token) => request('/atendimento/guiches', {}, token),
  listarFilaAtiva: (token) => request('/atendimento/fila-ativa', {}, token),
  chamarProxima: (guicheId, token) =>
    request(
      '/atendimento/chamar-proxima',
      {
        method: 'POST',
        body: JSON.stringify({ guiche_id: Number(guicheId) })
      },
      token
    ),
  chamarNovamente: (senhaId, token) =>
    request(
      '/atendimento/chamar-novamente',
      {
        method: 'POST',
        body: JSON.stringify({ senha_id: Number(senhaId) })
      },
      token
    ),
  iniciarAtendimento: (senhaId, token) =>
    request(
      '/atendimento/iniciar',
      {
        method: 'POST',
        body: JSON.stringify({ senha_id: Number(senhaId) })
      },
      token
    ),
  finalizarAtendimento: (senhaId, token) =>
    request(
      '/atendimento/finalizar',
      {
        method: 'POST',
        body: JSON.stringify({ senha_id: Number(senhaId) })
      },
      token
    ),
  marcarNaoCompareceu: (senhaId, token) =>
    request(
      '/atendimento/nao-compareceu',
      {
        method: 'POST',
        body: JSON.stringify({ senha_id: Number(senhaId) })
      },
      token
    ),

  // Gestor
  obterRelatorios: (periodo, referencia, token) => {
    const params = new URLSearchParams({ periodo });
    if (referencia) params.set('referencia', referencia);
    return request(`/gestao/relatorios?${params.toString()}`, {}, token);
  },
  listarAtendentes: (token) => request('/gestao/atendentes', {}, token),
  criarAtendente: (payload, token) =>
    request(
      '/gestao/atendentes',
      {
        method: 'POST',
        body: JSON.stringify(payload)
      },
      token
    ),
  criarGuiche: (payload, token) =>
    request(
      '/gestao/guiches',
      {
        method: 'POST',
        body: JSON.stringify(payload)
      },
      token
    ),
  encerrarExpediente: (token) =>
    request('/gestao/encerrar-expediente', { method: 'POST' }, token)
};