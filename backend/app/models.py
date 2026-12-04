import enum
from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import relationship
from app.database import Base


class TipoSenha(str, enum.Enum):
    SP = "SP"  # Senha Prioritária
    SE = "SE"  # Senha para Retirada de Exames
    SG = "SG"  # Senha Geral


class EstadoSenha(str, enum.Enum):
    EMITIDA = "EMITIDA"
    AGUARDANDO = "AGUARDANDO"
    CHAMADA = "CHAMADA"
    CHAMADA_NOVAMENTE = "CHAMADA_NOVAMENTE"
    EM_ATENDIMENTO = "EM_ATENDIMENTO"
    ATENDIDA = "ATENDIDA"
    NAO_COMPARECEU = "NAO_COMPARECEU"
    DESCARTADA = "DESCARTADA"


class Atendente(Base):
    __tablename__ = "atendentes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    matricula = Column(String(30), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    is_gestor = Column(Boolean, default=False, nullable=False)
    ativo = Column(Boolean, default=True, nullable=False)
    criado_em = Column(DateTime, default=datetime.now, nullable=False)

    senhas = relationship("Senha", back_populates="atendente")
    auditorias = relationship("AuditoriaAtendimento", back_populates="atendente")


class Guiche(Base):
    __tablename__ = "guiches"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(Integer, unique=True, nullable=False, index=True)
    descricao = Column(String(80), nullable=False)
    ativo = Column(Boolean, default=True, nullable=False)

    senhas = relationship("Senha", back_populates="guiche")
    auditorias = relationship("AuditoriaAtendimento", back_populates="guiche")


class Senha(Base):
    __tablename__ = "senhas"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, nullable=False, index=True)  # YYMMDD-PPSQ
    data_referencia = Column(Date, default=date.today, nullable=False, index=True)
    tipo = Column(Enum(TipoSenha), nullable=False, index=True)
    sequencia = Column(Integer, nullable=False)
    estado = Column(Enum(EstadoSenha), default=EstadoSenha.AGUARDANDO, nullable=False, index=True)

    emitida_em = Column(DateTime, default=datetime.now, nullable=False)
    chamada_em = Column(DateTime, nullable=True)
    iniciado_em = Column(DateTime, nullable=True)
    finalizado_em = Column(DateTime, nullable=True)

    quantidade_chamadas = Column(Integer, default=0, nullable=False)
    duracao_segundos = Column(Integer, nullable=True)
    tm_estimado_minutos = Column(Integer, nullable=True)

    guiche_id = Column(Integer, ForeignKey("guiches.id"), nullable=True)
    atendente_id = Column(Integer, ForeignKey("atendentes.id"), nullable=True)

    guiche = relationship("Guiche", back_populates="senhas")
    atendente = relationship("Atendente", back_populates="senhas")
    auditoria = relationship("AuditoriaAtendimento", back_populates="senha", uselist=False)


class AuditoriaAtendimento(Base):
    __tablename__ = "auditoria_atendimento"

    id = Column(Integer, primary_key=True, index=True)
    senha_id = Column(Integer, ForeignKey("senhas.id"), unique=True, nullable=False)
    atendente_id = Column(Integer, ForeignKey("atendentes.id"), nullable=False)
    guiche_id = Column(Integer, ForeignKey("guiches.id"), nullable=False)

    primeira_chamada_em = Column(DateTime, nullable=True)
    segunda_chamada_em = Column(DateTime, nullable=True)
    inicio_atendimento_em = Column(DateTime, nullable=True)
    fim_atendimento_em = Column(DateTime, nullable=True)
    observacao = Column(String(255), nullable=True)

    senha = relationship("Senha", back_populates="auditoria")
    atendente = relationship("Atendente", back_populates="auditorias")
    guiche = relationship("Guiche", back_populates="auditorias")