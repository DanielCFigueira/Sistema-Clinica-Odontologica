from datetime import date
from decimal import Decimal
from typing import TypedDict
from sqlalchemy.orm import Session
from app.models.configuracao_financeira import ConfigFinanceira
from app.models.procedimento import Procedimento
from app.models.taxa_maquininha import TaxaMaquininha
from app.services.motor_taxas import MotorTaxas
from app.services.motor_rateio import MotorRateio, ResultadoRateio

class ResultadoComissao(TypedDict):
    valor_bruto: Decimal
    valor_liquido: Decimal
    valor_taxa: Decimal
    comissao_executor: Decimal
    comissao_vendedor: Decimal
    valor_clinica: Decimal

class MotorComissao:
    @staticmethod
    def processar_procedimento(
        valor_bruto: Decimal,
        procedimento: Procedimento,
        taxa: TaxaMaquininha | None,
        config: ConfigFinanceira,
        db: Session | None = None,
        dentista_executor_id: int | None = None,
        dentista_vendedor_id: int | None = None,
        data_referencia: date | None = None
    ) -> ResultadoComissao:
        """
        Orquestra o cálculo da taxa e em seguida o rateio da comissão.
        """
        valor_liquido = MotorTaxas.calcular_valor_liquido(valor_bruto, taxa)
        valor_taxa = valor_bruto - valor_liquido

        resultado_rateio = MotorRateio.calcular_rateio(
            valor_liquido=valor_liquido,
            procedimento=procedimento,
            config=config,
            db=db,
            dentista_executor_id=dentista_executor_id,
            dentista_vendedor_id=dentista_vendedor_id,
            data_referencia=data_referencia
        )

        return ResultadoComissao(
            valor_bruto=valor_bruto,
            valor_liquido=valor_liquido,
            valor_taxa=valor_taxa,
            comissao_executor=resultado_rateio["comissao_executor"],
            comissao_vendedor=resultado_rateio["comissao_vendedor"],
            valor_clinica=resultado_rateio["valor_clinica"]
        )
