from datetime import date
from decimal import Decimal
from typing import TypedDict
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.configuracao_financeira import ConfigFinanceira, CenarioComissao
from app.models.procedimento import Procedimento, CategoriaProcedimento
from app.models.natureza_procedimento import NaturezaProcedimento
from app.models.meta_dentista import MetaDentista
from app.models.atendimento_procedimento import AtendimentoProcedimento
from app.models.atendimento import Atendimento

class ResultadoRateio(TypedDict):
    valor_liquido: Decimal
    comissao_executor: Decimal
    comissao_vendedor: Decimal
    valor_clinica: Decimal

class MotorRateio:
    @staticmethod
    def _verificar_meta_batida(
        db: Session,
        dentista_executor_id: int,
        config: ConfigFinanceira,
        data_referencia: date
    ) -> bool:
        """
        Verifica se a meta de faturamento foi batida no mês de referência.
        Calcula o total faturado (valor bruto dos procedimentos executados).
        """
        total_faturado = db.query(func.sum(AtendimentoProcedimento.valor_procedimento_snapshot)).join(
            Atendimento
        ).filter(
            AtendimentoProcedimento.dentista_executor_id == dentista_executor_id,
            Atendimento.clinica_id == config.clinica_id,
            func.extract('month', Atendimento.data_atendimento) == data_referencia.month,
            func.extract('year', Atendimento.data_atendimento) == data_referencia.year
        ).scalar() or Decimal('0.00')

        if config.cenario_comissao_geral == CenarioComissao.INDIVIDUAL:
            meta = db.query(MetaDentista).filter(
                MetaDentista.dentista_id == dentista_executor_id,
                MetaDentista.vigencia_inicio <= data_referencia,
                (MetaDentista.vigencia_fim.is_(None) | (MetaDentista.vigencia_fim >= data_referencia))
            ).first()
            valor_meta = meta.meta_individual if meta else config.meta_faturamento_geral
        else:
            valor_meta = config.meta_faturamento_geral

        return total_faturado >= valor_meta

    @staticmethod
    def calcular_rateio(
        valor_liquido: Decimal,
        procedimento: Procedimento,
        config: ConfigFinanceira,
        db: Session | None = None,
        dentista_executor_id: int | None = None,
        dentista_vendedor_id: int | None = None,
        data_referencia: date | None = None
    ) -> ResultadoRateio:
        """
        Calcula o rateio de comissões sobre o valor líquido usando a ConfigFinanceira ativa.
        
        Regras baseadas na categoria do procedimento:
        - Prótese: usa comissao_protese para executor, pct_venda_indicacao para vendedor
        - Especializado: usa pct_execucao_especialista para executor, pct_venda_indicacao para vendedor
        - Geral: usa comissao_geral_base para executor, pct_venda_indicacao para vendedor
        """
        is_orto = False
        try:
            if procedimento.natureza and procedimento.natureza.codigo.lower() == 'orto':
                is_orto = True
        except Exception:
            if db:
                nat = db.query(NaturezaProcedimento).filter(NaturezaProcedimento.id == procedimento.natureza_id).first()
                if nat and nat.codigo.lower() == 'orto':
                    is_orto = True

        pct_vendedor = config.pct_venda_indicacao
        
        if procedimento.categoria == CategoriaProcedimento.PROTESE:
            pct_executor = config.comissao_protese
        elif procedimento.categoria == CategoriaProcedimento.ESPECIALIZADO:
            pct_executor = config.pct_execucao_especialista
        else:
            # Categoria GERAL
            pct_executor = config.comissao_geral_base
            if db and dentista_executor_id and data_referencia:
                if MotorRateio._verificar_meta_batida(db, dentista_executor_id, config, data_referencia):
                    pct_executor = config.comissao_geral_bonus

            # Procedimento Geral só paga vendedor se for alguém diferente do executor
            if dentista_vendedor_id is None or dentista_vendedor_id == dentista_executor_id:
                pct_vendedor = Decimal('0.00')

        # Exceção da Ortodontia: não paga vendedor
        if is_orto:
            pct_vendedor = Decimal('0.00')

        comissao_executor = valor_liquido * pct_executor
        comissao_vendedor = valor_liquido * pct_vendedor
        valor_clinica = valor_liquido - comissao_executor - comissao_vendedor

        return ResultadoRateio(
            valor_liquido=valor_liquido,
            comissao_executor=comissao_executor,
            comissao_vendedor=comissao_vendedor,
            valor_clinica=valor_clinica
        )
