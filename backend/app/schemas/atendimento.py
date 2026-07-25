from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from app.models.atendimento import StatusPagamentoAtendimento

class ProcedimentoAtendimentoItem(BaseModel):
    procedimento_id: int
    dentista_executor_id: int
    dentista_vendedor_id: Optional[int] = None
    descricao: Optional[str] = None

class AtendimentoCreate(BaseModel):
    clinica_id: int
    paciente_id: int
    procedimentos: List[ProcedimentoAtendimentoItem]
    observacoes: Optional[str] = None

class AtendimentoPagamentoCreate(BaseModel):
    forma_pagamento: str  # dinheiro, pix, debito, credito
    bandeira: Optional[str] = None  # visa, master, elo, amex (obrigatório para cartão)
    parcelas: int = 1
    valor: Decimal

class ProcedimentoAtendimentoResponse(BaseModel):
    id: int
    procedimento_id: int
    dentista_executor_id: Optional[int] = None
    dentista_vendedor_id: Optional[int] = None
    valor_procedimento_snapshot: Decimal
    comissao_vendedor_snapshot: Decimal
    comissao_executor_snapshot: Decimal
    valor_clinica_snapshot: Decimal
    custo_auxiliar: Decimal = Decimal('0')
    descricao: Optional[str] = None
    status_execucao: str = "executado"
    model_config = ConfigDict(from_attributes=True)

class PagamentoResponse(BaseModel):
    id: int
    data_pagamento: datetime
    valor_pago: Decimal
    forma_pagamento: str
    bandeira: Optional[str] = None
    parcelas: int
    taxa_maquininha_snapshot: Decimal
    valor_liquido_snapshot: Decimal
    model_config = ConfigDict(from_attributes=True)

class AtendimentoResponse(BaseModel):
    id: int
    clinica_id: int
    paciente_id: int
    data_atendimento: datetime
    status_pagamento: StatusPagamentoAtendimento
    valor_total: Decimal
    valor_liquido_clinica: Decimal
    observacoes: Optional[str] = None
    procedimentos: List[ProcedimentoAtendimentoResponse] = []
    pagamentos: List[PagamentoResponse] = []
    model_config = ConfigDict(from_attributes=True)
