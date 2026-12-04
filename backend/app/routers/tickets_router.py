from datetime import date
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Senha
from app.schemas import EmitirSenhaRequest, SenhaOut
from app.services.ticket_service import emitir_senha_totem, serializar_senha

router = APIRouter(prefix="/senhas", tags=["Totem e Senhas"])


@router.post("/emitir", response_model=SenhaOut, status_code=201)
def emitir_senha(payload: EmitirSenhaRequest, db: Session = Depends(get_db)):
    return emitir_senha_totem(db, payload.tipo)


@router.get("/hoje", response_model=List[SenhaOut])
def listar_senhas_hoje(db: Session = Depends(get_db)):
    senhas = (
        db.query(Senha)
        .filter(Senha.data_referencia == date.today())
        .order_by(Senha.id.desc())
        .all()
    )
    return [serializar_senha(s) for s in senhas]