from datetime import date
from decimal import Decimal
from unittest.mock import Mock, patch

from app.services.motor_rateio import MotorRateio
from app.models.procedimento import Procedimento, CategoriaProcedimento
from app.models.natureza_procedimento import NaturezaProcedimento
from app.models.configuracao_financeira import ConfigFinanceira, CenarioComissao


def get_mock_config():
    return ConfigFinanceira(
        clinica_id=1,
        comissao_geral_base=Decimal('0.50'),
        comissao_geral_bonus=Decimal('0.55'),
        comissao_protese=Decimal('0.40'),
        pct_execucao_especialista=Decimal('0.60'),
        pct_venda_indicacao=Decimal('0.10'),
        cenario_comissao_geral=CenarioComissao.INDIVIDUAL,
        meta_faturamento_geral=Decimal('5000.00')
    )


def test_calcular_rateio_geral_sem_vendedor():
    natureza = NaturezaProcedimento(codigo="geral", descricao="Procedimento Geral")
    procedimento = Procedimento(natureza=natureza, categoria=CategoriaProcedimento.GERAL, valor_atual=Decimal('100.00'))
    config = get_mock_config()
    valor_liquido = Decimal('100.00')
    
    # Executor = Vendedor, logo vendedor deve ser 0
    resultado = MotorRateio.calcular_rateio(
        valor_liquido=valor_liquido,
        procedimento=procedimento,
        config=config,
        dentista_executor_id=1,
        dentista_vendedor_id=1
    )
    
    assert resultado["valor_liquido"] == Decimal('100.00')
    assert resultado["comissao_executor"] == Decimal('50.00') # 50%
    assert resultado["comissao_vendedor"] == Decimal('0.00')  # 0%
    assert resultado["valor_clinica"] == Decimal('50.00')     # 50%


def test_calcular_rateio_geral_com_vendedor():
    natureza = NaturezaProcedimento(codigo="geral", descricao="Procedimento Geral")
    procedimento = Procedimento(natureza=natureza, categoria=CategoriaProcedimento.GERAL, valor_atual=Decimal('100.00'))
    config = get_mock_config()
    valor_liquido = Decimal('100.00')
    
    # Executor != Vendedor, vendedor ganha
    resultado = MotorRateio.calcular_rateio(
        valor_liquido=valor_liquido,
        procedimento=procedimento,
        config=config,
        dentista_executor_id=1,
        dentista_vendedor_id=2
    )
    
    assert resultado["comissao_executor"] == Decimal('50.00') # 50%
    assert resultado["comissao_vendedor"] == Decimal('10.00') # 10%
    assert resultado["valor_clinica"] == Decimal('40.00')


def test_calcular_rateio_ortodontia():
    natureza = NaturezaProcedimento(codigo="orto", descricao="Ortodontia")
    procedimento = Procedimento(natureza=natureza, categoria=CategoriaProcedimento.GERAL, valor_atual=Decimal('100.00'))
    config = get_mock_config()
    valor_liquido = Decimal('100.00')
    
    # Ortodontia: vendedor 0, independentemente de quem indicou
    resultado = MotorRateio.calcular_rateio(
        valor_liquido=valor_liquido,
        procedimento=procedimento,
        config=config,
        dentista_executor_id=1,
        dentista_vendedor_id=2
    )
    
    assert resultado["comissao_vendedor"] == Decimal('0.00')  # 0%


@patch('app.services.motor_rateio.MotorRateio._verificar_meta_batida')
def test_calcular_rateio_geral_bateu_meta(mock_meta):
    mock_meta.return_value = True
    
    natureza = NaturezaProcedimento(codigo="geral", descricao="Procedimento Geral")
    procedimento = Procedimento(natureza=natureza, categoria=CategoriaProcedimento.GERAL, valor_atual=Decimal('100.00'))
    config = get_mock_config()
    valor_liquido = Decimal('100.00')
    
    db_mock = Mock()
    resultado = MotorRateio.calcular_rateio(
        valor_liquido=valor_liquido,
        procedimento=procedimento,
        config=config,
        db=db_mock,
        dentista_executor_id=1,
        dentista_vendedor_id=1,
        data_referencia=date.today()
    )
    
    # Como bateu meta, deve usar o comissao_geral_bonus (55%)
    assert resultado["comissao_executor"] == Decimal('55.00')

