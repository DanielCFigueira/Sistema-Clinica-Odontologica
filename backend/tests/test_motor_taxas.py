from decimal import Decimal
import pytest
from fastapi import HTTPException
from app.services.motor_taxas import MotorTaxas
from app.models.taxa_maquininha import TaxaMaquininha, Bandeira, FormaPagamentoCartao

class MockQuery:
    def __init__(self, obj):
        self.obj = obj
    
    def filter(self, *args, **kwargs):
        return self
        
    def first(self):
        return self.obj

class MockDB:
    def __init__(self, obj=None):
        self.obj = obj

    def query(self, model):
        return MockQuery(self.obj)

def test_calcular_valor_liquido():
    taxa = TaxaMaquininha(taxa_percentual=Decimal('0.0400'))
    valor_bruto = Decimal('100.00')
    valor_liquido = MotorTaxas.calcular_valor_liquido(valor_bruto, taxa)
    
    assert valor_liquido == Decimal('96.00')

def test_obter_taxa_ativa_sucesso():
    taxa_esperada = TaxaMaquininha(
        bandeira=Bandeira.VISA,
        forma_pagamento=FormaPagamentoCartao.CREDITO,
        parcelas=3,
        taxa_percentual=Decimal('5.00')
    )
    db = MockDB(taxa_esperada)
    
    taxa = MotorTaxas.obter_taxa_ativa(db, 1, Bandeira.VISA, FormaPagamentoCartao.CREDITO, 3)
    assert taxa.taxa_percentual == Decimal('5.00')

def test_obter_taxa_ativa_nao_encontrada():
    db = MockDB(None)
    with pytest.raises(HTTPException) as excinfo:
        MotorTaxas.obter_taxa_ativa(db, 1, Bandeira.MASTER, FormaPagamentoCartao.CREDITO, 10)
    
    assert excinfo.value.status_code == 400
    assert "Taxa não configurada" in excinfo.value.detail
