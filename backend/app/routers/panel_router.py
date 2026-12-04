from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import PainelResponse
from app.services.ticket_service import obter_painel_chamadas

router = APIRouter(prefix="/painel", tags=["Painel de Chamadas"])


@router.get("", response_model=PainelResponse)
def get_painel(db: Session = Depends(get_db)):
    return obter_painel_chamadas(db)