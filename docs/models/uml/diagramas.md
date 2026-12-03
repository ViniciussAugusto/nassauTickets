stateDiagram-v2
    [*] --> EMITIDA: AC emite no Totem (07h-17h)
    EMITIDA --> AGUARDANDO: AS enfileira por prioridade
    AGUARDANDO --> CHAMADA: AA chama próxima senha
    CHAMADA --> CHAMADA_NOVAMENTE: AA aciona "Chamar Novamente"
    CHAMADA --> EM_ATENDIMENTO: AA inicia atendimento
    CHAMADA_NOVAMENTE --> EM_ATENDIMENTO: AA inicia atendimento
    CHAMADA --> NAO_COMPARECEU: Não comparece após chamadas
    CHAMADA_NOVAMENTE --> NAO_COMPARECEU: Não comparece após 2ª chamada
    EM_ATENDIMENTO --> ATENDIDA: AA encerra atendimento
    AGUARDANDO --> DESCARTADA: Fim do expediente (17h) sem chamada

    