import random
import threading
from datetime import date, datetime
from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy import extract
from sqlalchemy.orm import Session
from app.config import settings
from app.models import (
    Atendente,
    AuditoriaAtendimento,
    EstadoSenha,
    Guiche,
    Senha,
    TipoSenha,
)

# Lock em memória para reforçar exclusão mútua entre chamadas simultâneas
# além das transações/bloqueios no banco de dados.
_CALL_LOCK = threading.Lock()

# Estado do ciclo de alternância [SP] -> [SE | SG] -> [SP] -> [SE | SG]
_LAST_CALLED_TYPE: Optional[TipoSenha] = None

DESCRICAO_TIPO = {
    TipoSenha.SP: "Prioritária",
    TipoSenha.SE: "Retirada de Exames",
    TipoSenha.SG: "Geral",
}


def verificar_expediente(agora: Optional[datetime] = None) -> tuple[bool, str]:
    if settings.IGNORAR_HORARIO_EXPEDIENTE:
        return True, "Expediente em modo de teste habilitado."
    now = agora or datetime.now()
    if settings.EXPEDIENTE_INICIO_HORA <= now.hour < settings.EXPEDIENTE_FIM_HORA:
        return True, "Expediente regular em andamento (07:00 às 17:00)."
    return False, "Fora do horário de expediente (07:00 às 17:00)."


def calcular_tm_estimado_minutos(tipo: TipoSenha) -> int:
    """
    Regras de Tempo Médio (TM):
    - SG: base 5 min, variando ±3 min em igual proporção (2 a 8 min).
    - SP: base 15 min, variando ±5 min em igual proporção (10 a 20 min).
    - SE: atendimento rápido (< 2 min geralmente): 1 min em 95% dos casos e 5 min em 5%.
    """
    if tipo == TipoSenha.SP:
        return max(1, 15 + random.choice([-5, 5]))
    if tipo == TipoSenha.SG:
        return max(1, 5 + random.choice([-3, 3]))
    # TipoSenha.SE
    return 1 if random.random() < 0.95 else 5


def serializar_senha(senha: Senha) -> dict:
    return {
        "id": senha.id,
        "codigo": senha.codigo,
        "tipo": senha.tipo,
        "sequencia": senha.sequencia,
        "estado": senha.estado,
        "emitida_em": senha.emitida_em,
        "chamada_em": senha.chamada_em,
        "iniciado_em": senha.iniciado_em,
        "finalizado_em": senha.finalizado_em,
        "quantidade_chamadas": senha.quantidade_chamadas,
        "duracao_segundos": senha.duracao_segundos,
        "tm_estimado_minutos": senha.tm_estimado_minutos,
        "guiche_numero": senha.guiche.numero if senha.guiche else None,
        "atendente_nome": senha.atendente.nome if senha.atendente else None,
    }


def _gerar_codigo_senha(db: Session, tipo: TipoSenha, data_ref: date) -> tuple[str, int]:
    ultima = (
        db.query(Senha)
        .filter(Senha.data_referencia == data_ref, Senha.tipo == tipo)
        .order_by(Senha.sequencia.desc())
        .first()
    )
    proxima_seq = (ultima.sequencia + 1) if ultima else 1
    yymmdd = data_ref.strftime("%y%m%d")
    codigo = f"{yymmdd}-{tipo.value}{proxima_seq:03d}"
    return codigo, proxima_seq


def emitir_senha_totem(db: Session, tipo: TipoSenha) -> dict:
    aberto, msg = verificar_expediente()
    if not aberto:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{msg} Não é possível emitir novas senhas.",
        )

    with _CALL_LOCK:
        agora = datetime.now()
        data_ref = agora.date()
        codigo, seq = _gerar_codigo_senha(db, tipo, data_ref)
        tm_est = calcular_tm_estimado_minutos(tipo)

        nova_senha = Senha(
            codigo=codigo,
            data_referencia=data_ref,
            tipo=tipo,
            sequencia=seq,
            estado=EstadoSenha.AGUARDANDO,
            emitida_em=agora,
            quantidade_chamadas=0,
            tm_estimado_minutos=tm_est,
        )
        db.add(nova_senha)
        db.commit()
        db.refresh(nova_senha)
        return serializar_senha(nova_senha)


def _selecionar_proxima_senha_na_fila(db: Session, data_ref: date) -> Optional[Senha]:
    """
    Aplica o ciclo: [SP] -> [SE | SG] -> [SP] -> [SE | SG].
    Se alguma fila estiver vazia, escolhe a próxima disponível respeitando a ordem.
    """
    global _LAST_CALLED_TYPE

    def buscar_por_tipo(t: TipoSenha) -> Optional[Senha]:
        q = db.query(Senha).filter(
            Senha.data_referencia == data_ref,
            Senha.tipo == t,
            Senha.estado == EstadoSenha.AGUARDANDO,
        )
        # FOR UPDATE quando suportado pelo dialect (MySQL/PostgreSQL)
        if db.bind and db.bind.dialect.name != "sqlite":
            q = q.with_for_update(skip_locked=True)
        return q.order_by(Senha.id.asc()).first()

    sp = buscar_por_tipo(TipoSenha.SP)
    se = buscar_por_tipo(TipoSenha.SE)
    sg = buscar_por_tipo(TipoSenha.SG)

    escolhida: Optional[Senha] = None

    if _LAST_CALLED_TYPE == TipoSenha.SP:
        escolhida = se or sg or sp
    else:
        escolhida = sp or se or sg

    if escolhida:
        _LAST_CALLED_TYPE = escolhida.tipo

    return escolhida


def chamar_proxima_senha(db: Session, atendente: Atendente, guiche_id: int) -> dict:
    """
    Chama a próxima senha de forma concorrente segura.
    Se o expediente encerrou (17h+), descarta senhas ainda aguardando na fila.
    """
    guiche = db.query(Guiche).filter(Guiche.id == guiche_id, Guiche.ativo.is_(True)).first()
    if not guiche:
        raise HTTPException(status_code=404, detail="Guichê não encontrado ou inativo.")

    with _CALL_LOCK:
        agora = datetime.now()
        aberto, _ = verificar_expediente(agora)
        if not aberto:
            encerrar_expediente(db)
            raise HTTPException(
                status_code=400,
                detail="Expediente encerrado (17:00). Senhas restantes na fila foram descartadas.",
            )

        senha = _selecionar_proxima_senha_na_fila(db, agora.date())
        if not senha:
            raise HTTPException(
                status_code=404,
                detail="Não há senhas aguardando na fila no momento.",
            )

        senha.estado = EstadoSenha.CHAMADA
        senha.chamada_em = agora
        senha.quantidade_chamadas = 1
        senha.guiche_id = guiche.id
        senha.atendente_id = atendente.id

        auditoria = db.query(AuditoriaAtendimento).filter(AuditoriaAtendimento.senha_id == senha.id).first()
        if not auditoria:
            auditoria = AuditoriaAtendimento(
                senha_id=senha.id,
                atendente_id=atendente.id,
                guiche_id=guiche.id,
                primeira_chamada_em=agora,
            )
            db.add(auditoria)
        else:
            auditoria.atendente_id = atendente.id
            auditoria.guiche_id = guiche.id
            if not auditoria.primeira_chamada_em:
                auditoria.primeira_chamada_em = agora

        db.commit()
        db.refresh(senha)

        texto_audio = (
            f"Senha {DESCRICAO_TIPO[senha.tipo]}, código {senha.codigo}, "
            f"dirigir-se ao guichê {guiche.numero}."
        )
        return {
            "senha": serializar_senha(senha),
            "mensagem_audio": texto_audio,
            "ultima_chamada": False,
        }


def chamar_novamente_senha(db: Session, senha_id: int, atendente: Atendente) -> dict:
    with _CALL_LOCK:
        senha = db.query(Senha).filter(Senha.id == senha_id).first()
        if not senha:
            raise HTTPException(status_code=404, detail="Senha não encontrada.")

        if senha.estado not in (EstadoSenha.CHAMADA, EstadoSenha.CHAMADA_NOVAMENTE):
            raise HTTPException(
                status_code=400,
                detail=f"Não é possível chamar novamente uma senha no estado {senha.estado.value}.",
            )

        agora = datetime.now()
        senha.estado = EstadoSenha.CHAMADA_NOVAMENTE
        senha.chamada_em = agora
        senha.quantidade_chamadas += 1
        senha.atendente_id = atendente.id

        guiche_num = senha.guiche.numero if senha.guiche else 1
        guiche_id = senha.guiche_id or 1

        auditoria = db.query(AuditoriaAtendimento).filter(AuditoriaAtendimento.senha_id == senha.id).first()
        if auditoria:
            if not auditoria.primeira_chamada_em:
                auditoria.primeira_chamada_em = agora
            elif not auditoria.segunda_chamada_em:
                auditoria.segunda_chamada_em = agora
            auditoria.atendente_id = atendente.id
            auditoria.guiche_id = guiche_id
        else:
            auditoria = AuditoriaAtendimento(
                senha_id=senha.id,
                atendente_id=atendente.id,
                guiche_id=guiche_id,
                primeira_chamada_em=agora,
                segunda_chamada_em=agora,
            )
            db.add(auditoria)

        db.commit()
        db.refresh(senha)

        texto_audio = (
            f"Última chamada. Senha {DESCRICAO_TIPO[senha.tipo]}, código {senha.codigo}, "
            f"guichê {guiche_num}."
        )
        return {
            "senha": serializar_senha(senha),
            "mensagem_audio": texto_audio,
            "ultima_chamada": True,
        }


def marcar_nao_compareceu(db: Session, senha_id: int, atendente: Atendente) -> dict:
    """
    Após 2 chamadas sem comparecimento ao guichê, marca como NAO_COMPARECEU.
    """
    senha = db.query(Senha).filter(Senha.id == senha_id).first()
    if not senha:
        raise HTTPException(status_code=404, detail="Senha não encontrada.")

    if senha.quantidade_chamadas < 2:
        raise HTTPException(
            status_code=400,
            detail="A senha deve ter sido chamada pelo menos 2 vezes antes de ser marcada como não compareceu.",
        )

    if senha.estado not in (EstadoSenha.CHAMADA, EstadoSenha.CHAMADA_NOVAMENTE):
        raise HTTPException(
            status_code=400,
            detail=f"Estado inválido para não comparecimento: {senha.estado.value}.",
        )

    agora = datetime.now()
    senha.estado = EstadoSenha.NAO_COMPARECEU
    senha.finalizado_em = agora

    auditoria = db.query(AuditoriaAtendimento).filter(AuditoriaAtendimento.senha_id == senha.id).first()
    if auditoria:
        if not auditoria.segunda_chamada_em:
            auditoria.segunda_chamada_em = senha.chamada_em or agora
        auditoria.fim_atendimento_em = agora
        auditoria.observacao = f"Cliente não compareceu após {senha.quantidade_chamadas} chamadas (AA: {atendente.matricula})."

    db.commit()
    db.refresh(senha)
    return serializar_senha(senha)


def iniciar_atendimento(db: Session, senha_id: int, atendente: Atendente) -> dict:
    senha = db.query(Senha).filter(Senha.id == senha_id).first()
    if not senha:
        raise HTTPException(status_code=404, detail="Senha não encontrada.")

    if senha.estado not in (EstadoSenha.CHAMADA, EstadoSenha.CHAMADA_NOVAMENTE):
        raise HTTPException(
            status_code=400,
            detail=f"Só é possível iniciar atendimento de senha chamada. Estado atual: {senha.estado.value}.",
        )

    agora = datetime.now()
    senha.estado = EstadoSenha.EM_ATENDIMENTO
    senha.iniciado_em = agora
    senha.atendente_id = atendente.id

    auditoria = db.query(AuditoriaAtendimento).filter(AuditoriaAtendimento.senha_id == senha.id).first()
    if auditoria:
        auditoria.inicio_atendimento_em = agora
        auditoria.atendente_id = atendente.id

    db.commit()
    db.refresh(senha)
    return serializar_senha(senha)


def finalizar_atendimento(db: Session, senha_id: int, atendente: Atendente) -> dict:
    senha = db.query(Senha).filter(Senha.id == senha_id).first()
    if not senha:
        raise HTTPException(status_code=404, detail="Senha não encontrada.")

    if senha.estado != EstadoSenha.EM_ATENDIMENTO:
        raise HTTPException(
            status_code=400,
            detail=f"Só é possível finalizar senha em atendimento. Estado atual: {senha.estado.value}.",
        )

    agora = datetime.now()
    senha.estado = EstadoSenha.ATENDIDA
    senha.finalizado_em = agora
    senha.atendente_id = atendente.id

    if senha.iniciado_em:
        senha.duracao_segundos = max(1, int((agora - senha.iniciado_em).total_seconds()))

    auditoria = db.query(AuditoriaAtendimento).filter(AuditoriaAtendimento.senha_id == senha.id).first()
    if auditoria:
        auditoria.fim_atendimento_em = agora
        auditoria.atendente_id = atendente.id

    db.commit()
    db.refresh(senha)
    return serializar_senha(senha)


def encerrar_expediente(db: Session, data_ref: Optional[date] = None) -> int:
    """
    Ao encerrar o expediente (17h), senhas ainda na fila (AGUARDANDO) são descartadas.
    Atendimentos já iniciados (EM_ATENDIMENTO) permanecem para conclusão e encerramento pelo AA.
    """
    ref = data_ref or date.today()
    pendentes = (
        db.query(Senha)
        .filter(Senha.data_referencia == ref, Senha.estado == EstadoSenha.AGUARDANDO)
        .all()
    )
    count = 0
    for s in pendentes:
        s.estado = EstadoSenha.DESCARTADA
        s.finalizado_em = datetime.now()
        count += 1
    if count > 0:
        db.commit()
    return count


def obter_painel_chamadas(db: Session) -> dict:
    """
    Retorna exclusivamente as 5 últimas senhas chamadas (nunca a próxima senha).
    """
    aberto, msg = verificar_expediente()
    if not aberto:
        encerrar_expediente(db)

    chamadas = (
        db.query(Senha)
        .filter(
            Senha.estado.in_([
                EstadoSenha.CHAMADA,
                EstadoSenha.CHAMADA_NOVAMENTE,
                EstadoSenha.EM_ATENDIMENTO,
                EstadoSenha.ATENDIDA,
                EstadoSenha.NAO_COMPARECEU,
            ]),
            Senha.chamada_em.isnot(None),
        )
        .order_by(Senha.chamada_em.desc(), Senha.id.desc())
        .limit(5)
        .all()
    )

    itens = [
        {
            "id": s.id,
            "codigo": s.codigo,
            "tipo": s.tipo,
            "estado": s.estado,
            "guiche_numero": s.guiche.numero if s.guiche else None,
            "chamada_em": s.chamada_em,
            "ultima_chamada": s.estado == EstadoSenha.CHAMADA_NOVAMENTE,
        }
        for s in chamadas
    ]

    return {
        "ultimas_chamadas": itens,
        "expediente_aberto": aberto,
        "mensagem_status": msg,
        "atualizado_em": datetime.now(),
    }


def gerar_relatorio(db: Session, periodo: str = "diario", referencia: Optional[str] = None) -> dict:
    """
    Gera relatório diário (YYYY-MM-DD) ou mensal (YYYY-MM).
    """
    hoje = date.today()
    if periodo == "mensal":
        ref_str = referencia or hoje.strftime("%Y-%m")
        ano, mes = map(int, ref_str.split("-"))
        senhas = (
            db.query(Senha)
            .filter(
                extract("year", Senha.data_referencia) == ano,
                extract("month", Senha.data_referencia) == mes,
            )
            .order_by(Senha.id.asc())
            .all()
        )
    else:
        periodo = "diario"
        ref_str = referencia or hoje.strftime("%Y-%m-%d")
        data_alvo = date.fromisoformat(ref_str)
        senhas = (
            db.query(Senha)
            .filter(Senha.data_referencia == data_alvo)
            .order_by(Senha.id.asc())
            .all()
        )

    emitidas_por_prio = {"SP": 0, "SE": 0, "SG": 0}
    atendidas_por_prio = {"SP": 0, "SE": 0, "SG": 0}
    duracoes_por_prio: dict[str, List[int]] = {"SP": [], "SE": [], "SG": []}
    todas_duracoes: List[int] = []

    total_atendidas = 0
    total_nao_compareceu = 0
    total_descartadas = 0
    aguardando_por_prio = {"SP": 0, "SE": 0, "SG": 0}

    detalhado = []
    auditoria_lista = []

    for s in senhas:
        t = s.tipo.value
        emitidas_por_prio[t] += 1

        if s.estado == EstadoSenha.AGUARDANDO:
            aguardando_por_prio[t] += 1

        if s.estado == EstadoSenha.ATENDIDA:
            total_atendidas += 1
            atendidas_por_prio[t] += 1
            if s.duracao_segundos:
                duracoes_por_prio[t].append(s.duracao_segundos)
                todas_duracoes.append(s.duracao_segundos)
        elif s.estado == EstadoSenha.NAO_COMPARECEU:
            total_nao_compareceu += 1
        elif s.estado == EstadoSenha.DESCARTADA:
            total_descartadas += 1

        foi_atendida = s.estado == EstadoSenha.ATENDIDA
        detalhado.append({
            "codigo": s.codigo,
            "tipo": s.tipo,
            "estado": s.estado,
            "emitida_em": s.emitida_em,
            "atendimento_em": s.iniciado_em if foi_atendida else None,
            "guiche": f"Guichê {s.guiche.numero}" if (foi_atendida and s.guiche) else None,
        })

        if s.auditoria:
            auditoria_lista.append({
                "senha": s.codigo,
                "atendente": s.auditoria.atendente.nome if s.auditoria.atendente else "N/A",
                "guiche": f"Guichê {s.auditoria.guiche.numero}" if s.auditoria.guiche else "N/A",
                "primeira_chamada_em": s.auditoria.primeira_chamada_em,
                "segunda_chamada_em": s.auditoria.segunda_chamada_em,
                "inicio_atendimento_em": s.auditoria.inicio_atendimento_em,
                "fim_atendimento_em": s.auditoria.fim_atendimento_em,
                "observacao": s.auditoria.observacao,
            })

    total_emitidas = len(senhas)
    nao_atendidas_total = max(0, total_emitidas - total_atendidas)
    taxa_nao_atendimento = round((nao_atendidas_total / total_emitidas) * 100, 2) if total_emitidas else 0.0
    taxa_abandono = round((total_nao_compareceu / total_emitidas) * 100, 2) if total_emitidas else 0.0

    tm_realizado_tipo = {
        k: round(sum(v) / len(v), 1) if v else 0.0
        for k, v in duracoes_por_prio.items()
    }
    tm_geral_seg = round(sum(todas_duracoes) / len(todas_duracoes), 1) if todas_duracoes else 0.0

    proximo_ciclo = (
        "SE ou SG (após SP)" if _LAST_CALLED_TYPE == TipoSenha.SP else "SP (prioridade do ciclo)"
    )

    return {
        "periodo": periodo,
        "referencia": ref_str,
        "quantitativo_geral_emitidas": total_emitidas,
        "quantitativo_geral_atendidas": total_atendidas,
        "emitidas_por_prioridade": emitidas_por_prio,
        "atendidas_por_prioridade": atendidas_por_prio,
        "tempo_medio_atendimento": {
            "parametros_especificacao_min": {
                "SP": "15 min (±5 min em igual proporção)",
                "SE": "< 2 min geralmente (1 min em 95% e 5 min em 5%)",
                "SG": "5 min (±3 min em igual proporção)",
            },
            "realizado_medio_por_prioridade_segundos": tm_realizado_tipo,
            "realizado_medio_geral_segundos": tm_geral_seg,
        },
        "detalhado": detalhado,
        "auditoria": auditoria_lista,
        "desempenho": {
            "total_emitidas": total_emitidas,
            "total_atendidas": total_atendidas,
            "total_nao_compareceu": total_nao_compareceu,
            "total_descartadas": total_descartadas,
            "taxa_abandono_percentual": taxa_abandono,
            "taxa_nao_atendimento_percentual": taxa_nao_atendimento,
            "tm_esperado_por_tipo_min": {"SP": 15, "SE": 1.2, "SG": 5},
            "tm_realizado_medio_segundos": tm_geral_seg,
            "filas_aguardando_por_tipo": aguardando_por_prio,
            "proximo_ciclo_sugerido": proximo_ciclo,
        },
    }