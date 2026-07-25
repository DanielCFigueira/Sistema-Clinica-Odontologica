from datetime import date
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.deps import get_current_user
from app.models.configuracao_financeira import ConfigFinanceira
from app.models.taxa_maquininha import TaxaMaquininha
from app.models.usuario import Usuario
from app.schemas.configuracoes import (
    ConfigFinanceiraCreate, ConfigFinanceiraResponse,
    TaxaMaquininhaCreate, TaxaMaquininhaResponse
)

router = APIRouter(prefix="/configuracoes", tags=["configuracoes"])

@router.get("/taxas", response_model=List[TaxaMaquininhaResponse])
def listar_taxas_ativas(
    clinica_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    taxas = db.query(TaxaMaquininha).filter(
        TaxaMaquininha.clinica_id == clinica_id,
        TaxaMaquininha.vigencia_fim.is_(None)
    ).all()
    return taxas

@router.post("/taxas", response_model=TaxaMaquininhaResponse)
def criar_ou_atualizar_taxa(
    taxa_in: TaxaMaquininhaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    taxa_antiga = db.query(TaxaMaquininha).filter(
        TaxaMaquininha.clinica_id == taxa_in.clinica_id,
        TaxaMaquininha.bandeira == taxa_in.bandeira,
        TaxaMaquininha.forma_pagamento == taxa_in.forma_pagamento,
        TaxaMaquininha.parcelas == taxa_in.parcelas,
        TaxaMaquininha.vigencia_fim.is_(None)
    ).first()

    if taxa_antiga:
        taxa_antiga.vigencia_fim = date.today()
        db.add(taxa_antiga)

    nova_taxa = TaxaMaquininha(**taxa_in.model_dump())
    db.add(nova_taxa)
    db.commit()
    db.refresh(nova_taxa)
    return nova_taxa

@router.get("/financeira", response_model=ConfigFinanceiraResponse)
def obter_configuracao_financeira(
    clinica_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    config = db.query(ConfigFinanceira).filter(
        ConfigFinanceira.clinica_id == clinica_id,
        ConfigFinanceira.vigencia_fim.is_(None)
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    return config

@router.post("/financeira", response_model=ConfigFinanceiraResponse)
def atualizar_configuracao_financeira(
    config_in: ConfigFinanceiraCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    config_antiga = db.query(ConfigFinanceira).filter(
        ConfigFinanceira.clinica_id == config_in.clinica_id,
        ConfigFinanceira.vigencia_fim.is_(None)
    ).first()

    if config_antiga:
        config_antiga.vigencia_fim = date.today()
        db.add(config_antiga)

    nova_config = ConfigFinanceira(**config_in.model_dump())
    db.add(nova_config)
    db.commit()
    db.refresh(nova_config)
    return nova_config
