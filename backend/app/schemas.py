from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models import TipoSenha, EstadoSenha


# --- Auth ---
class LoginRequest(BaseModel):
    matricula: str
    senha: str


class AtendenteOut(BaseModel):
    id: int
    nome: str
    matricula: str
    is_gestor: bool
    ativo: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    atendente: AtendenteOut


# --- Cadastros (Gestor) ---
class AtendenteCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    matricula: str = Field(..., min_length=2, max_length=30)
    senha: str = Field(..., min_length=4, max_length=100)
    is_gestor: bool = False


class GuicheCreate(BaseModel):
    numero: int = Field(..., gt=0)
    descricao: str = Field(..., min_length=2, max_length=80)


class GuicheOut(BaseModel):
    id: int
    numero: int
    descricao: str
    ativo: bool

    class Config:
        from_attributes = True


# --- Totem / Senhas ---
class EmitirSenhaRequest(BaseModel):
    tipo: TipoSenha


class SenhaOut(BaseModel):
    id: int
    codigo: str
    tipo: TipoSenha
    sequencia: int
    estado: EstadoSenha
    emitida_em: datetime
    chamada_em: Optional[datetime] = None
    iniciado_em: Optional[datetime] = None
    finalizado_em: Optional[datetime] = None
    quantidade_chamadas: int
    duracao_segundos: Optional[int] = None
    tm_estimado_minutos: Optional[int] = None
    guiche_numero: Optional[int] = None
    atendente_nome: Optional[str] = None


class ChamarProximaRequest(BaseModel):
    guiche_id: int


class AcaoSenhaRequest(BaseModel):
    senha_id: int
    guiche_id: Optional[int] = None


class ChamadaResposta(BaseModel):
    senha: SenhaOut
    mensagem_audio: str
    ultima_chamada: bool = False


# --- Painel ---
class PainelItem(BaseModel):
    id: int
    codigo: str
    tipo: TipoSenha
    estado: EstadoSenha
    guiche_numero: Optional[int]
    chamada_em: Optional[datetime]
    ultima_chamada: bool


class PainelResponse(BaseModel):
    ultimas_chamadas: List[PainelItem]
    expediente_aberto: bool
    mensagem_status: str
    atualizado_em: datetime


# --- Relatórios e Desempenho ---
class RelatorioDetalhadoItem(BaseModel):
    codigo: str
    tipo: TipoSenha
    estado: EstadoSenha
    emitida_em: datetime
    atendimento_em: Optional[datetime] = None
    guiche: Optional[str] = None


class RelatorioAuditoriaItem(BaseModel):
    senha: str
    atendente: str
    guiche: str
    primeira_chamada_em: Optional[datetime] = None
    segunda_chamada_em: Optional[datetime] = None
    inicio_atendimento_em: Optional[datetime] = None
    fim_atendimento_em: Optional[datetime] = None
    observacao: Optional[str] = None


class DesempenhoMetricas(BaseModel):
    total_emitidas: int
    total_atendidas: int
    total_nao_compareceu: int
    total_descartadas: int
    taxa_abandono_percentual: float
    taxa_nao_atendimento_percentual: float
    tm_esperado_por_tipo_min: dict
    tm_realizado_medio_segundos: float
    filas_aguardando_por_tipo: dict
    proximo_ciclo_sugerido: str


class RelatorioConsolidadoResponse(BaseModel):
    periodo: str
    referencia: str
    quantitativo_geral_emitidas: int
    quantitativo_geral_atendidas: int
    emitidas_por_prioridade: dict
    atendidas_por_prioridade: dict
    tempo_medio_atendimento: dict
    detalhado: List[RelatorioDetalhadoItem]
    auditoria: List[RelatorioAuditoriaItem]
    desempenho: DesempenhoMetricas