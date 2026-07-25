from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.core.deps import get_current_user
from app.models.atendimento import Atendimento, StatusPagamentoAtendimento
from app.models.atendimento_procedimento import AtendimentoProcedimento
from app.models.atendimento_pagamento import AtendimentoPagamento
from app.models.procedimento import Procedimento
from app.models.configuracao_financeira import ConfigFinanceira
from app.models.usuario import Usuario
from app.schemas.atendimento import (
    AtendimentoCreate, AtendimentoResponse, AtendimentoPagamentoCreate, PagamentoResponse
)
from app.services.motor_taxas import MotorTaxas
from app.services.motor_rateio import MotorRateio
from app.services.motor_comissao import MotorComissao

router = APIRouter(prefix="/atendimentos", tags=["atendimentos"])


def _obter_config_ativa(db: Session, clinica_id: int) -> ConfigFinanceira:
    config = db.query(ConfigFinanceira).filter(
        ConfigFinanceira.clinica_id == clinica_id,
        ConfigFinanceira.vigencia_fim.is_(None)
    ).first()
    if not config:
        raise HTTPException(status_code=400, detail="Configuração financeira não encontrada para a clínica")
    return config


@router.get("/", response_model=List[AtendimentoResponse])
def listar_atendimentos(
    clinica_id: int,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    query = db.query(Atendimento).options(
        joinedload(Atendimento.procedimentos),
        joinedload(Atendimento.pagamentos),
        joinedload(Atendimento.paciente)
    ).filter(Atendimento.clinica_id == clinica_id)
    if status:
        query = query.filter(Atendimento.status_pagamento == status)
    return query.order_by(Atendimento.data_atendimento.desc()).all()


@router.get("/{atendimento_id}", response_model=AtendimentoResponse)
def obter_atendimento(
    atendimento_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    atendimento = db.query(Atendimento).options(
        joinedload(Atendimento.procedimentos),
        joinedload(Atendimento.pagamentos)
    ).filter(Atendimento.id == atendimento_id).first()
    if not atendimento:
        raise HTTPException(status_code=404, detail="Atendimento não encontrado")
    return atendimento


@router.post("/", response_model=AtendimentoResponse)
def criar_atendimento(
    atendimento_in: AtendimentoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    if not atendimento_in.procedimentos:
        raise HTTPException(status_code=400, detail="O atendimento deve ter ao menos um procedimento")

    config = _obter_config_ativa(db, atendimento_in.clinica_id)
    valor_total = Decimal('0.00')

    atendimento = Atendimento(
        clinica_id=atendimento_in.clinica_id,
        paciente_id=atendimento_in.paciente_id,
        data_atendimento=datetime.now(timezone.utc),
        status_pagamento=StatusPagamentoAtendimento.PENDENTE,
        valor_total=Decimal('0.00'),
        valor_liquido_clinica=Decimal('0.00'),
        observacoes=atendimento_in.observacoes
    )
    db.add(atendimento)
    db.flush()

    for item in atendimento_in.procedimentos:
        procedimento_db = db.query(Procedimento).filter(Procedimento.id == item.procedimento_id).first()
        if not procedimento_db:
            raise HTTPException(status_code=404, detail=f"Procedimento {item.procedimento_id} não encontrado")

        # Snapshot estimado (sem taxa, será recalculado quando o pagamento for registrado)
        rateio_estimado = MotorRateio.calcular_rateio(
            valor_liquido=procedimento_db.valor_atual,
            procedimento=procedimento_db,
            config=config,
            db=db,
            dentista_executor_id=item.dentista_executor_id,
            dentista_vendedor_id=item.dentista_vendedor_id,
            data_referencia=atendimento.data_atendimento.date()
        )

        atend_proc = AtendimentoProcedimento(
            atendimento_id=atendimento.id,
            procedimento_id=procedimento_db.id,
            natureza_id=procedimento_db.natureza_id,
            dentista_executor_id=item.dentista_executor_id,
            dentista_vendedor_id=item.dentista_vendedor_id,
            valor_procedimento_snapshot=procedimento_db.valor_atual,
            comissao_executor_snapshot=rateio_estimado["comissao_executor"],
            comissao_vendedor_snapshot=rateio_estimado["comissao_vendedor"],
            valor_clinica_snapshot=rateio_estimado["valor_clinica"],
            custo_auxiliar=Decimal('0.00'),
            descricao=item.descricao
        )
        db.add(atend_proc)
        valor_total += procedimento_db.valor_atual

    atendimento.valor_total = valor_total
    db.commit()
    db.refresh(atendimento)
    return atendimento


@router.post("/{atendimento_id}/pagamentos", response_model=PagamentoResponse)
def adicionar_pagamento(
    atendimento_id: int,
    pag_in: AtendimentoPagamentoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    atendimento = db.query(Atendimento).filter(Atendimento.id == atendimento_id).first()
    if not atendimento:
        raise HTTPException(status_code=404, detail="Atendimento não encontrado")

    # Determinar taxa
    taxa = MotorTaxas.obter_taxa_ativa(
        db,
        atendimento.clinica_id,
        pag_in.bandeira,
        pag_in.forma_pagamento,
        pag_in.parcelas
    )

    taxa_percentual = taxa.taxa_percentual if taxa else Decimal('0')
    valor_liquido = MotorTaxas.calcular_valor_liquido(pag_in.valor, taxa)

    pagamento = AtendimentoPagamento(
        atendimento_id=atendimento.id,
        data_pagamento=datetime.now(timezone.utc),
        valor_pago=pag_in.valor,
        forma_pagamento=pag_in.forma_pagamento,
        bandeira=pag_in.bandeira,
        parcelas=pag_in.parcelas,
        taxa_maquininha_snapshot=taxa_percentual,
        valor_liquido_snapshot=valor_liquido
    )
    db.add(pagamento)

    # Atualizar status e líquido do atendimento
    atendimento.valor_liquido_clinica += valor_liquido

    pagamentos_existentes = db.query(AtendimentoPagamento).filter(
        AtendimentoPagamento.atendimento_id == atendimento.id
    ).all()
    
    total_pago = sum(p.valor_pago for p in pagamentos_existentes) + pag_in.valor

    if total_pago >= atendimento.valor_total:
        atendimento.status_pagamento = StatusPagamentoAtendimento.PAGO
    elif total_pago > 0:
        atendimento.status_pagamento = StatusPagamentoAtendimento.PARCIAL

    # Recalcular comissões proporcionalmente a este pagamento
    config = _obter_config_ativa(db, atendimento.clinica_id)
    proporcao = (pag_in.valor / atendimento.valor_total) if atendimento.valor_total > 0 else Decimal('1.0')

    # Se for o primeiro pagamento, zeramos os snapshots que tinham apenas a estimativa
    if not pagamentos_existentes:
        for atend_proc in atendimento.procedimentos:
            atend_proc.comissao_executor_snapshot = Decimal('0.00')
            atend_proc.comissao_vendedor_snapshot = Decimal('0.00')
            atend_proc.valor_clinica_snapshot = Decimal('0.00')

    for atend_proc in atendimento.procedimentos:
        valor_bruto_proc = atend_proc.valor_procedimento_snapshot * proporcao
        
        resultado_comissao = MotorComissao.processar_procedimento(
            valor_bruto=valor_bruto_proc,
            procedimento=atend_proc.procedimento,
            taxa=taxa,
            config=config,
            db=db,
            dentista_executor_id=atend_proc.dentista_executor_id,
            dentista_vendedor_id=atend_proc.dentista_vendedor_id,
            data_referencia=atendimento.data_atendimento.date()
        )
        
        atend_proc.comissao_executor_snapshot += resultado_comissao["comissao_executor"]
        atend_proc.comissao_vendedor_snapshot += resultado_comissao["comissao_vendedor"]
        atend_proc.valor_clinica_snapshot += resultado_comissao["valor_clinica"]

    db.commit()
    db.refresh(pagamento)
    return pagamento
