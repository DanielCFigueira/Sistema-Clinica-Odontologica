from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.configuracao_financeira import CenarioComissao
from app.models.taxa_maquininha import Bandeira, FormaPagamentoCartao

class ConfigFinanceiraBase(BaseModel):
    cenario_comissao_geral: CenarioComissao
    comissao_geral_base: Decimal
    comissao_geral_bonus: Decimal
    meta_faturamento_geral: Decimal
    pct_execucao_especialista: Decimal
    pct_venda_indicacao: Decimal
    comissao_protese: Decimal
    vigencia_inicio: date

class ConfigFinanceiraCreate(ConfigFinanceiraBase):
    clinica_id: int

class ConfigFinanceiraResponse(ConfigFinanceiraBase):
    id: int
    clinica_id: int
    vigencia_fim: Optional[date]
    model_config = ConfigDict(from_attributes=True)

class TaxaMaquininhaBase(BaseModel):
    bandeira: Bandeira
    forma_pagamento: FormaPagamentoCartao
    parcelas: int
    taxa_percentual: Decimal
    vigencia_inicio: date

class TaxaMaquininhaCreate(TaxaMaquininhaBase):
    clinica_id: int

class TaxaMaquininhaResponse(TaxaMaquininhaBase):
    id: int
    clinica_id: int
    vigencia_fim: Optional[date]
    model_config = ConfigDict(from_attributes=True)
