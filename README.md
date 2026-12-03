# nassauTickets

Sistema de Controle de Atendimento para um Laboratório de Análises Clínicas, desenvolvido no âmbito da disciplina de projeto acadêmico da UNINASSAU.

## Descrição

O **nassauTickets** gerencia o fluxo de atendimento presencial de pacientes e clientes em um Laboratório de Análises Clínicas por meio da emissão de senhas em totem, organização de filas com priorização, chamada por guichê com anúncio em áudio, controle de estados das senhas, auditoria operacional, métricas de desempenho e relatórios gerenciais diários e mensais.

## Objetivo

Consolidar práticas de engenharia de software, organização de repositório, versionamento colaborativo em Git/GitHub, modelagem de requisitos e sistemas, integração entre frontend em React e backend em API REST, além de considerar aspectos críticos como concorrência, resiliência a falhas, segurança, LGPD e acessibilidade.

## Membros

| Nome | Matrícula | Papel |
| :--- | :--- | :--- |
| Vinícius Augusto Santos da Silva | 01257857 | Scrum Master |
| Heitor Freitas de Paula | 01800661 | Documentador |
| João Henrique Silva de Sousa | 01806068 | Desenvolvedor |
| Eduardo Gomes de Araújo | 01832563 | Testador |

## Tecnologias Utilizadas

- **Frontend:** React (executável em `frontend/` via `npm install` e `npm run dev`), HTML5, CSS3, JavaScript/TypeScript e Web Speech API (áudio das chamadas).
- **Backend:** Python 3.14 com **FastAPI** (em `backend/`), Pydantic e Uvicorn.
  - *Justificativa técnica da escolha:* O FastAPI oferece validação automática de dados via Pydantic, documentação interativa automática (OpenAPI/Swagger), alta produtividade, tipagem estática clara e excelente desempenho para APIs REST e operações concorrentes de fila/atendimento, alinhando-se diretamente às opções suportadas pela infraestrutura do laboratório.
- **Banco de Dados:** MySQL 8.0 (com suporte a transações/bloqueios para controle de concorrência na chamada de senhas).
- **Controle de Versão:** Git e GitHub (repositório público `nassauTickets` sob licença MIT).

## Arquitetura e Visão Geral do Sistema

O sistema opera com três agentes principais:
- **AS (Agente Sistema):** Backend/serviço responsável pela emissão de senhas no padrão `YYMMDD-PPSQ`, aplicação das regras de fila e priorização, controle da máquina de estados, prevenção de condições de corrida, registro de auditoria/TM e geração de relatórios.
- **AA (Agente Atendente):** Profissional autenticado que chama a próxima senha, realiza o recurso "Chamar Novamente" ("Última chamada"), inicia e finaliza atendimentos em qualquer guichê. Um único atendente possui perfil adicional de **Gestor** para cadastros e relatórios diários/mensais.
- **AC (Agente Cliente):** Usuário anônimo que emite senha no totem e acompanha as 5 últimas senhas chamadas no painel.

A estrutura do repositório segue a organização obrigatória:
- `backend/`: API REST em Python (FastAPI) e lógica de negócio/persistência.
- `frontend/`: Aplicação Web em React.
- `docs/branding/`: Identidade visual do projeto.
- `docs/mer/`: Modelo Entidade-Relacionamento (MER/DER) e scripts SQL.
- `docs/mockups/`: Mockups e protótipos de telas.
- `docs/models/uml/`: Diagramas UML (casos de uso, sequência, máquina de estados, classes).
- `docs/requirements/`: Requisitos funcionais, não funcionais, regras de negócio e conformidade (LGPD, acessibilidade, segurança, disponibilidade, auditoria, desempenho e concorrência).

## Branches e Fluxo de Versionamento

O repositório mantém obrigatoriamente as branches `main` e `dev`:
- `dev`: branch principal de integração do desenvolvimento diário da equipe.
- `main`: branch estável que recebe as entregas consolidadas via **merge** a partir de `dev`.

Recomenda-se commits pequenos e objetivos seguindo Conventional Commits (`chore:`, `docs:`, `feat:`, `fix:`, `test:`).

## Configuração, Instalação e Execução

### 1. Banco de Dados (MySQL 8.0)
Crie o banco de dados e aplique o script disponível em `docs/mer/` (ou configure as variáveis de ambiente no backend):
```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS nassautickets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"