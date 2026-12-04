from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth import create_access_token, get_current_attendant, verify_password
from app.database import get_db
from app.models import Atendente
from app.schemas import AtendenteOut, LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    atendente = db.query(Atendente).filter(Atendente.matricula == payload.matricula).first()
    if not atendente or not verify_password(payload.senha, atendente.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Matrícula ou senha inválida.",
        )
    if not atendente.ativo:
        raise HTTPException(status_code=403, detail="Atendente inativo.")

    token = create_access_token({"sub": atendente.matricula, "is_gestor": atendente.is_gestor})
    return {
        "access_token": token,
        "token_type": "bearer",
        "atendente": AtendenteOut.model_validate(atendente),
    }


@router.get("/me", response_model=AtendenteOut)
def me(atendente: Atendente = Depends(get_current_attendant)):
    return AtendenteOut.model_validate(atendente)