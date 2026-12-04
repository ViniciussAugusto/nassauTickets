from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.auth import hash_password, require_manager
from app.database import get_db
from app.models import Atendente, Guiche
from app.schemas import (
    AtendenteCreate,
    AtendenteOut,
    GuicheCreate,
    GuicheOut,
    RelatorioConsolidadoResponse,
)
from app.services.ticket_service import encerrar_expediente, gerar_relatorio

router = APIRouter(prefix="/gestao", tags=["Perfil Gestor"])


@router.post("/atendentes", response_model=AtendenteOut, status_code=201)
def criar_atendente(
    payload: AtendenteCreate,
    db: Session = Depends(get_db),
    _: Atendente = Depends(require_manager),
):
    existente = db.query(Atendente).filter(Atendente.matricula == payload.matricula).first()
    if existente:
        raise HTTPException(status_code=400, detail="Matrícula já cadastrada.")

    novo = Atendente(
        nome=payload.nome,
        matricula=payload.matricula,
        senha_hash=hash_password(payload.senha),
        is_gestor=payload.is_gestor,
        ativo=True,
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return AtendenteOut.model_validate(novo)


@router.get("/atendentes", response_model=List[AtendenteOut])
def listar_atendentes(
    db: Session = Depends(get_db),
    _: Atendente = Depends(require_manager),
):
    atendentes = db.query(Atendente).order_by(Atendente.id.asc()).all()
    return [AtendenteOut.model_validate(a) for a in atendentes]


@router.post("/guiches", response_model=GuicheOut, status_code=201)
def criar_guiche(
    payload: GuicheCreate,
    db: Session = Depends(get_db),
    _: Atendente = Depends(require_manager),
):
    existente = db.query(Guiche).filter(Guiche.numero == payload.numero).first()
    if existente:
        raise HTTPException(status_code=400, detail="Número de guichê já cadastrado.")

    guiche = Guiche(numero=payload.numero, descricao=payload.descricao, ativo=True)
    db.add(guiche)
    db.commit()
    db.refresh(guiche)
    return GuicheOut.model_validate(guiche)


@router.post("/encerrar-expediente")
def forcar_encerramento_expediente(
    db: Session = Depends(get_db),
    _: Atendente = Depends(require_manager),
):
    descartadas = encerrar_expediente(db)
    return {"mensagem": "Expediente encerrado para senhas aguardando.", "senhas_descartadas": descartadas}


@router.get("/relatorios", response_model=RelatorioConsolidadoResponse)
def obter_relatorios(
    periodo: str = Query("diario", pattern="^(diario|mensal)$"),
    referencia: Optional[str] = Query(None, description="YYYY-MM-DD para diário ou YYYY-MM para mensal"),
    db: Session = Depends(get_db),
    _: Atendente = Depends(require_manager),
):
    return gerar_relatorio(db, periodo=periodo, referencia=referencia)