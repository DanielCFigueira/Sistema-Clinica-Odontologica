from datetime import date
from typing import List, Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app.database import get_db
from app.core.deps import get_current_user
from app.models.atendimento_procedimento import AtendimentoProcedimento
from app.models.atendimento import Atendimento, StatusPagamentoAtendimento
from app.models.atendimento_pagamento import AtendimentoPagamento
from app.models.procedimento import Procedimento
from app.models.dentista import Dentista
from app.models.usuario import Usuario
from app.models.paciente import Paciente

router = APIRouter(prefix="/relatorios", tags=["relatorios"])


class ItemRelatorioFinanceiro(BaseModel):
    atendimento_id: int
    data_atendimento: date
    procedimento_nome: str
    dentista_executor_nome: str
    dentista_vendedor_nome: Optional[str] = None
    valor_procedimento: Decimal
    comissao_executor: Decimal
    comissao_vendedor: Decimal
    valor_clinica: Decimal


class DashboardAnalytics(BaseModel):
    faturamento_mes: Decimal = Decimal('0')
    novos_pacientes_mes: int = 0
    atendimentos_hoje: int = 0
    atendimentos_pendentes: int = 0


class PrestacaoContasItem(BaseModel):
    dentista_id: int
    dentista_nome: str
    total_comissao_execucao: Decimal = Decimal('0')
    total_comissao_venda: Decimal = Decimal('0')
    total_comissao: Decimal = Decimal('0')
    qtd_procedimentos: int = 0


@router.get("/financeiro", response_model=List[ItemRelatorioFinanceiro])
def relatorio_financeiro(
    clinica_id: int,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    dentista_id: Optional[int] = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    query = db.query(AtendimentoProcedimento).join(Atendimento).join(Procedimento)
    query = query.filter(Atendimento.clinica_id == clinica_id)

    if data_inicio:
        query = query.filter(func.date(Atendimento.data_atendimento) >= data_inicio)
    if data_fim:
        query = query.filter(func.date(Atendimento.data_atendimento) <= data_fim)
    if dentista_id:
        query = query.filter(
            (AtendimentoProcedimento.dentista_executor_id == dentista_id) |
            (AtendimentoProcedimento.dentista_vendedor_id == dentista_id)
        )

    resultados = query.all()

    relatorio = []
    for item in resultados:
        executor_nome = "N/A"
        vendedor_nome = "N/A"

        if item.dentista_executor_id:
            dentista_exec = db.query(Dentista).filter(Dentista.id == item.dentista_executor_id).first()
            if dentista_exec:
                exec_user = db.query(Usuario).filter(Usuario.id == dentista_exec.usuario_id).first()
                if exec_user:
                    executor_nome = exec_user.nome

        if item.dentista_vendedor_id:
            dentista_vend = db.query(Dentista).filter(Dentista.id == item.dentista_vendedor_id).first()
            if dentista_vend:
                vend_user = db.query(Usuario).filter(Usuario.id == dentista_vend.usuario_id).first()
                if vend_user:
                    vendedor_nome = vend_user.nome

        relatorio.append(ItemRelatorioFinanceiro(
            atendimento_id=item.atendimento_id,
            data_atendimento=item.atendimento.data_atendimento.date(),
            procedimento_nome=item.procedimento.nome,
            dentista_executor_nome=executor_nome,
            dentista_vendedor_nome=vendedor_nome,
            valor_procedimento=item.valor_procedimento_snapshot,
            comissao_executor=item.comissao_executor_snapshot,
            comissao_vendedor=item.comissao_vendedor_snapshot,
            valor_clinica=item.valor_clinica_snapshot
        ))

    return relatorio


@router.get("/dashboard", response_model=DashboardAnalytics)
def dashboard_analytics(
    clinica_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    from datetime import datetime, timezone
    hoje = datetime.now(timezone.utc).date()
    primeiro_dia_mes = hoje.replace(day=1)

    # Faturamento do mês
    faturamento = db.query(func.coalesce(func.sum(Atendimento.valor_total), 0)).filter(
        Atendimento.clinica_id == clinica_id,
        func.date(Atendimento.data_atendimento) >= primeiro_dia_mes,
        Atendimento.status_pagamento.in_([StatusPagamentoAtendimento.PAGO, StatusPagamentoAtendimento.PARCIAL])
    ).scalar()

    # Novos pacientes do mês
    novos_pacientes = db.query(func.count(Paciente.id)).filter(
        Paciente.clinica_id == clinica_id,
        func.date(Paciente.criado_em) >= primeiro_dia_mes
    ).scalar()

    # Atendimentos hoje
    atendimentos_hoje = db.query(func.count(Atendimento.id)).filter(
        Atendimento.clinica_id == clinica_id,
        func.date(Atendimento.data_atendimento) == hoje
    ).scalar()

    # Atendimentos pendentes
    pendentes = db.query(func.count(Atendimento.id)).filter(
        Atendimento.clinica_id == clinica_id,
        Atendimento.status_pagamento.in_([StatusPagamentoAtendimento.PENDENTE, StatusPagamentoAtendimento.PARCIAL])
    ).scalar()

    return DashboardAnalytics(
        faturamento_mes=Decimal(str(faturamento)),
        novos_pacientes_mes=novos_pacientes or 0,
        atendimentos_hoje=atendimentos_hoje or 0,
        atendimentos_pendentes=pendentes or 0
    )


@router.get("/prestacao-contas", response_model=List[PrestacaoContasItem])
def prestacao_contas(
    clinica_id: int,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    """Extrato de comissões por dentista para fechamento financeiro."""
    dentistas = db.query(Dentista).join(Usuario).filter(Usuario.clinica_id == clinica_id).all()

    resultado = []
    for dentista in dentistas:
        user = db.query(Usuario).filter(Usuario.id == dentista.usuario_id).first()

        query_exec = db.query(AtendimentoProcedimento).join(Atendimento).filter(
            Atendimento.clinica_id == clinica_id,
            AtendimentoProcedimento.dentista_executor_id == dentista.id
        )
        query_vend = db.query(AtendimentoProcedimento).join(Atendimento).filter(
            Atendimento.clinica_id == clinica_id,
            AtendimentoProcedimento.dentista_vendedor_id == dentista.id
        )

        if data_inicio:
            query_exec = query_exec.filter(func.date(Atendimento.data_atendimento) >= data_inicio)
            query_vend = query_vend.filter(func.date(Atendimento.data_atendimento) >= data_inicio)
        if data_fim:
            query_exec = query_exec.filter(func.date(Atendimento.data_atendimento) <= data_fim)
            query_vend = query_vend.filter(func.date(Atendimento.data_atendimento) <= data_fim)

        procs_exec = query_exec.all()
        procs_vend = query_vend.all()

        total_exec = sum(p.comissao_executor_snapshot for p in procs_exec)
        total_vend = sum(p.comissao_vendedor_snapshot for p in procs_vend)

        resultado.append(PrestacaoContasItem(
            dentista_id=dentista.id,
            dentista_nome=user.nome if user else "N/A",
            total_comissao_execucao=total_exec,
            total_comissao_venda=total_vend,
            total_comissao=total_exec + total_vend,
            qtd_procedimentos=len(procs_exec)
        ))

    return resultado
