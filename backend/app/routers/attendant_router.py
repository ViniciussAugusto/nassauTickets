from datetime import date
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.auth import get_current_attendant
from app.database import get_db
from app.models import Atendente, EstadoSenha, Guiche, Senha
from app.schemas import (
    AcaoSenhaRequest,
    ChamadaResposta,
    ChamarProximaRequest,
    GuicheOut,
    SenhaOut,
)
from app.services.ticket_service import (
    chamar_novamente_senha,
    chamar_proxima_senha,
    finalizar_atendimento,
    iniciar_atendimento,
    marcar_nao_compareceu,
    serializar_senha,
)

router = APIRouter(prefix="/atendimento", tags=["Agente Atendente"])


@router.get("/guiches", response_model=List[GuicheOut])
def listar_guiches(
    db: Session = Depends(get_db),
    _: Atendente = Depends(get_current_attendant),
):
    return db.query(Guiche).filter(Guiche.ativo.is_(True)).order_by(Guiche.numero.asc()).all()


@router.get("/fila-ativa", response_model=List[SenhaOut])
def listar_fila_ativa(
    db: Session = Depends(get_db),
    _: Atendente = Depends(get_current_attendant),
):
    senhas = (
        db.query(Senha)
        .filter(
            Senha.data_referencia == date.today(),
            Senha.estado.in_([
                EstadoSenha.AGUARDANDO,
                EstadoSenha.CHAMADA,
                EstadoSenha.CHAMADA_NOVAMENTE,
                EstadoSenha.EM_ATENDIMENTO,
            ]),
        )
        .order_by(Senha.id.asc())
        .all()
    )
    return [serializar_senha(s) for s in senhas]


@router.post("/chamar-proxima", response_model=ChamadaResposta)
def chamar_proxima(
    payload: ChamarProximaRequest,
    db: Session = Depends(get_db),
    atendente: Atendente = Depends(get_current_attendant),
):
    return chamar_proxima_senha(db, atendente, payload.guiche_id)


@router.post("/chamar-novamente", response_model=ChamadaResposta)
def chamar_novamente(
    payload: AcaoSenhaRequest,
    db: Session = Depends(get_db),
    atendente: Atendente = Depends(get_current_attendant),
):
    return chamar_novamente_senha(db, payload.senha_id, atendente)


@router.post("/iniciar", response_model=SenhaOut)
def iniciar(
    payload: AcaoSenhaRequest,
    db: Session = Depends(get_db),
    atendente: Atendente = Depends(get_current_attendant),
):
    return iniciar_atendimento(db, payload.senha_id, atendente)


@router.post("/finalizar", response_model=SenhaOut)
def finalizar(
    payload: AcaoSenhaRequest,
    db: Session = Depends(get_db),
    atendente: Atendente = Depends(get_current_attendant),
):
    return finalizar_atendimento(db, payload.senha_id, atendente)


@router.post("/nao-compareceu", response_model=SenhaOut)
def nao_compareceu(
    payload: AcaoSenhaRequest,
    db: Session = Depends(get_db),
    atendente: Atendente = Depends(get_current_attendant),
):
    return marcar_nao_compareceu(db, payload.senha_id, atendente)