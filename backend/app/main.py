from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.auth import hash_password
from app.config import settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import Atendente, Guiche
from app.routers import (
    attendant_router,
    auth_router,
    manager_router,
    panel_router,
    tickets_router,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="API REST do Sistema de Controle de Atendimento nassauTickets (Laboratório de Análises Clínicas).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _seed_initial_data():
    db = SessionLocal()
    try:
        # Cria 1 atendente Gestor padrão e 1 Atendente padrão caso não existam
        gestor = db.query(Atendente).filter(Atendente.matricula == "01257857").first()
        if not gestor:
            db.add(
                Atendente(
                    nome="Vinícius Augusto Santos da Silva (Gestor)",
                    matricula="01257857",
                    senha_hash=hash_password("1234"),
                    is_gestor=True,
                    ativo=True,
                )
            )

        atendente = db.query(Atendente).filter(Atendente.matricula == "01806068").first()
        if not atendente:
            db.add(
                Atendente(
                    nome="João Henrique Silva de Sousa",
                    matricula="01806068",
                    senha_hash=hash_password("1234"),
                    is_gestor=False,
                    ativo=True,
                )
            )

        for num, desc in [(1, "Guichê de Atendimento 01"), (2, "Guichê de Atendimento 02")]:
            if not db.query(Guiche).filter(Guiche.numero == num).first():
                db.add(Guiche(numero=num, descricao=desc, ativo=True))

        db.commit()
    finally:
        db.close()


_seed_initial_data()


@app.get("/health", tags=["Saúde e Contingência"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected", "servico": settings.APP_NAME}
    except Exception as exc:
        return {"status": "degraded", "database": "unavailable", "detalhe": str(exc)}


app.include_router(auth_router.router)
app.include_router(tickets_router.router)
app.include_router(attendant_router.router)
app.include_router(panel_router.router)
app.include_router(manager_router.router)