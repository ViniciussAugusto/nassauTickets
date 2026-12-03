# Especificação de Requisitos e Regras de Negócio — nassauTickets

## 1. Agentes do Sistema
- **AS (Agente Sistema):** Executa as regras do sistema, comunica-se com o banco de dados e infraestruturas, gera senhas no formato `YYMMDD-PPSQ`, gerencia filas, atualiza o painel, registra auditoria/métricas e responde aos comandos de AA e AC.
- **AA (Agente Atendente):** Autentica-se no sistema, aciona a chamada da próxima senha, executa "Chamar Novamente", inicia e encerra atendimentos em qualquer guichê. Um único AA possui perfil adicional de **Gestor** para cadastros e emissão de relatórios diários e mensais.
- **AC (Agente Cliente):** Interage anonimamente no totem para retirar senha e aguarda a chamada no painel indicando o guichê.

## 2. Tipos de Senha e Numeração (`YYMMDD-PPSQ`)
- **SP:** Senha Prioritária (maior prioridade; TM base de 15 min, variando aleatoriamente ±5 min em igual proporção).
- **SE:** Senha para Retirada de Exames (prioridade operacional especial; atendimento rápido, geralmente < 2 min — 1 min em 95% dos casos e 5 min em 5%; chamada após senha SP quando disponível).
- **SG:** Senha Geral (menor prioridade; TM base de 5 min, variando ±3 min em igual proporção).
- **Formato:** `YYMMDD-PPSQ`, onde `YY` = ano (2 dígitos), `MM` = mês (2 dígitos), `DD` = dia (2 dígitos), `PP` = tipo (`SP`, `SE`, `SG`) e `SQ` = sequência diária por prioridade com 3 dígitos (`001` a `999`), reiniciando todo dia.

## 3. Regras de Atendimento, Priorização e Expediente
- **Ciclo de chamada:** `[SP] -> [SE | SG] -> [SP] -> [SE | SG]`. Após uma senha `SP` (quando houver), avalia-se `SE` (se disponível) e em seguida `SG`, adaptando-se caso alguma fila esteja vazia.
- **Guichês:** Qualquer guichê pode atender qualquer tipo de senha.
- **Horário de expediente:** 07:00 às 17:00. Atendimentos já iniciados devem ser concluídos e encerrados pelo AA. Senhas restantes na fila ao final do expediente devem ser descartadas.
- **Não comparecimento / Abandono:** Após 2 chamadas sem comparecimento ao guichê, o sistema avança para a próxima prioridade e marca a senha como `NÃO_COMPARECEU`.
- **Taxa histórica de não atendidas:** Considera-se que aproximadamente 5% das senhas emitidas não são atendidas por responsabilidade do AC.

## 4. Painel, Áudio e Máquina de Estados
- **Painel:** Exibe apenas as **5 últimas senhas chamadas** (nunca a próxima senha, pois novas senhas podem entrar antes da chamada).
- **Áudio e "Chamar Novamente":** Ao chamar, informa prioridade, senha e guichê. Ao clicar em **"Chamar Novamente"**, repete o áudio precedido por **"Última chamada"** e registra a segunda chamada na auditoria.
- **Máquina de Estados:**
  `EMITIDA` -> `AGUARDANDO` -> `CHAMADA` -> `CHAMADA_NOVAMENTE` -> `EM_ATENDIMENTO` -> `ATENDIDA` (ou `NÃO_COMPARECEU` quando o cliente não comparece após as chamadas).

## 5. Relatórios Diários e Mensais
Devem contemplar (diário e mensal):
1. Quantitativo geral de senhas emitidas.
2. Quantitativo geral de senhas atendidas.
3. Quantitativo de senhas emitidas por prioridade (`SP`, `SE`, `SG`).
4. Quantitativo de senhas atendidas por prioridade (`SP`, `SE`, `SG`).
5. Relatório detalhado das senhas (numeração, tipo, data/hora de emissão, data/hora de atendimento, guichê responsável; campos de atendimento em branco se não atendida).
6. Relatório de Tempo Médio de atendimento (TM) considerando variações.
7. Relatório de auditoria (AA, guichê, senha, horário da 1ª chamada, horário da 2ª chamada se houver, horário de início do atendimento e horário de finalização).

## 6. Requisitos Não Funcionais, Desafios e Conformidade
- **Concorrência:** Uso de transações/bloqueio atômico na seleção e atribuição da próxima senha para evitar que dois AA recebam a mesma senha simultaneamente.
- **Desempenho e Acompanhamento:** Métricas operacionais como tempo de espera na fila, tempo médio de atendimento (TM vs. realizado), taxa de abandono/não comparecimento e vazão de atendimentos por hora/guichê.
- **Disponibilidade e Recuperação de Desastres:** Em falha do backend ou banco de dados, o frontend e o painel exibem estado de contingência/reconexão claro e preservam feedback visual seguro sem travar a interface.
- **Segurança:** Autenticação para AA e controle de acesso baseado em papel (RBAC) para o perfil adicional de Gestor; totem anônimo sem exposição de dados sensíveis.
- **LGPD:** Coleta mínima de dados — o AC emite senha anonimamente no totem sem necessidade de CPF ou dados pessoais sensíveis; logs de auditoria focam em eventos operacionais do sistema.
- **Acessibilidade:** Contraste adequado, navegação por teclado, rótulos ARIA e suporte a anúncio em áudio/leitura para facilitar o uso por idosos e pessoas com deficiência visual ou auditiva (complemento visual claro no painel).