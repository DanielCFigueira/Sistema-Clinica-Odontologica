from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.taxa_maquininha import TaxaMaquininha, Bandeira, FormaPagamentoCartao

class MotorTaxas:
    @staticmethod
    def obter_taxa_ativa(
        db: Session,
        clinica_id: int,
        bandeira: str | None,
        forma_pagamento: str,
        parcelas: int
    ) -> TaxaMaquininha | None:
        """
        Busca a taxa de maquininha ativa para a combinação informada.
        Retorna None para pagamentos em dinheiro/pix (taxa 0).
        """
        if forma_pagamento in ("dinheiro", "pix"):
            return None

        taxa = db.query(TaxaMaquininha).filter(
            TaxaMaquininha.clinica_id == clinica_id,
            TaxaMaquininha.bandeira == bandeira,
            TaxaMaquininha.forma_pagamento == forma_pagamento,
            TaxaMaquininha.parcelas == parcelas,
            TaxaMaquininha.vigencia_fim.is_(None)
        ).first()

        if not taxa:
            raise HTTPException(
                status_code=400,
                detail=f"Taxa não configurada para {bandeira} - {forma_pagamento} - {parcelas}x"
            )
        return taxa

    @staticmethod
    def calcular_valor_liquido(valor_bruto: Decimal, taxa: TaxaMaquininha | None) -> Decimal:
        """
        Subtrai a taxa percentual do valor bruto.
        Se taxa for None (dinheiro/pix), retorna o valor bruto integral.
        """
        if taxa is None:
            return valor_bruto
        desconto = valor_bruto * taxa.taxa_percentual
        return valor_bruto - desconto
