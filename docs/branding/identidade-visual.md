# Identidade Visual — nassauTickets

## 1. Conceito e Posicionamento
O **nassauTickets** adota uma linguagem visual clínica, institucional e de alto contraste, projetada para legibilidade imediata em painéis de TV (a distância), totens de autoatendimento (uso rápido por pacientes de todas as idades) e consoles operacionais de guichês.

## 2. Paleta de Cores

| Token | Hex | Uso Principal | Contraste / Acessibilidade |
| :--- | :--- | :--- | :--- |
| `--primary` | `#0F3D68` | Cabeçalho, botões primários, destaque institucional | Alto contraste com texto `#FFFFFF` (WCAG AAA) |
| `--primary-dark` | `#092642` | Card de chamada atual no Painel de TV | Alto contraste com texto `#FFFFFF` e `#EAB308` |
| `--accent` | `#EAB308` | Destaque da senha atual, aba ativa, alerta de atenção | Destaque visual imediato para chamada ativa |
| `--bg` | `#F1F5F9` | Fundo geral das telas operacionais e do totem | Reduz fadiga visual em ambientes iluminados |
| `--surface` | `#FFFFFF` | Cartões, formulários, tabelas de relatórios | Separação limpa de blocos de informação |
| `--danger` (`SP`) | `#DC2626` | Identificação semântica de **Senha Prioritária (SP)** e banner de contingência | Diferenciação rápida por cor + sigla textual |
| `--info` (`SE`) | `#0284C7` | Identificação semântica de **Retirada de Exames (SE)** | Diferenciação rápida por cor + sigla textual |
| `--success` (`SG`) | `#16A34A` | Identificação semântica de **Senha Geral (SG)** e confirmações | Diferenciação rápida por cor + sigla textual |

## 3. Tipografia e Hierarquia
- **Família Tipográfica:** `system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif` (renderização nativa nítida e de carregamento instantâneo).
- **Hierarquia:**
  - Código da senha no Painel (`YYMMDD-PPSQ`): `2.8rem`, peso `900`, espaçamento ampliado para leitura a distância.
  - Guichê de destino no Painel: `1.6rem`, peso `700`.
  - Siglas do Totem (`SP`, `SE`, `SG`): `1.75rem`, peso `800`, acompanhadas de título e descrição completa (não depende apenas de cor, atendendo à acessibilidade).

## 4. Diretrizes de Acessibilidade e Feedback Multimodal
- **Visual:** Siglas explícitas (`SP`, `SE`, `SG`), bordas laterais espessas nos botões do totem e selo pulsante de `ÚLTIMA CHAMADA`.
- **Sonoro:** Síntese de voz em português (`pt-BR`) via Web Speech API anunciando tipo de senha, código e guichê, precedida por *"Última chamada"* na segunda chamada.