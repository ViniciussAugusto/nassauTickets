CREATE DATABASE IF NOT EXISTS nassautickets
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE nassautickets;

CREATE TABLE atendentes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    matricula VARCHAR(30) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    is_gestor BOOLEAN NOT NULL DEFAULT FALSE,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE guiches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero INT NOT NULL UNIQUE,
    descricao VARCHAR(80) NOT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE senhas (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE, -- Formato YYMMDD-PPSQ
    data_referencia DATE NOT NULL,
    tipo ENUM('SP', 'SE', 'SG') NOT NULL,
    sequencia INT NOT NULL,
    estado ENUM(
        'EMITIDA',
        'AGUARDANDO',
        'CHAMADA',
        'CHAMADA_NOVAMENTE',
        'EM_ATENDIMENTO',
        'ATENDIDA',
        'NAO_COMPARECEU',
        'DESCARTADA'
    ) NOT NULL DEFAULT 'AGUARDANDO',
    emitida_em DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    iniciado_em DATETIME NULL,
    finalizado_em DATETIME NULL,
    guiche_id INT NULL,
    atendente_id INT NULL,
    duracao_segundos INT NULL,
    CONSTRAINT fk_senhas_guiche FOREIGN KEY (guiche_id) REFERENCES guiches(id),
    CONSTRAINT fk_senhas_atendente FOREIGN KEY (atendente_id) REFERENCES atendentes(id),
    INDEX idx_fila_prioridade (data_referencia, tipo, estado, id),
    INDEX idx_painel_chamadas (estado, emitida_em)
);

CREATE TABLE auditoria_atendimento (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    senha_id BIGINT NOT NULL,
    atendente_id INT NOT NULL,
    guiche_id INT NOT NULL,
    primeira_chamada_em DATETIME NULL,
    segunda_chamada_em DATETIME NULL,
    inicio_atendimento_em DATETIME NULL,
    fim_atendimento_em DATETIME NULL,
    observacao VARCHAR(255) NULL,
    CONSTRAINT fk_auditoria_senha FOREIGN KEY (senha_id) REFERENCES senhas(id),
    CONSTRAINT fk_auditoria_atendente FOREIGN KEY (atendente_id) REFERENCES atendentes(id),
    CONSTRAINT fk_auditoria_guiche FOREIGN KEY (guiche_id) REFERENCES guiches(id)
);