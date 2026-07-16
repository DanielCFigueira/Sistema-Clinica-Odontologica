import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.database import SessionLocal
from app.models import (
    Bandeira,
    CenarioComissao,
    Clinica,
    ConfigFinanceira,
    Dentista,
    FormaPagamentoCartao,
    NaturezaProcedimento,
    PerfilUsuario,
    TipoDentista,
    Usuario,
    TaxaMaquininha
)

db = SessionLocal()

try:
    clinica = Clinica(nome="Clínica Prev Dentista", cnpj="00.000.000/0001-00", plano="padrao")
    db.add(clinica)
    db.flush()

    admin = Usuario(
        clinica_id=clinica.id,
        nome="Admin Geral",
        email="admin@prevdentista.com",
        senha_hash="$2b$12$30Pq5rQhB2e3uRbp84Qu0OfMXUOue20kWYKrw04QW96jDyRwSFepS",
        perfil=PerfilUsuario.ADMIN,
        ativo=True
    )
    db.add(admin)

    usuario_dentista1 = Usuario(
        clinica_id=clinica.id,
        nome="Dr. João Clínico",
        email="joao@prevdentista.com",
        senha_hash="$2b$12$30Pq5rQhB2e3uRbp84Qu0OfMXUOue20kWYKrw04QW96jDyRwSFepS",
        perfil=PerfilUsuario.DENTISTA,
        ativo=True
    )

    usuario_dentista2 = Usuario(
        clinica_id=clinica.id,
        nome="Dra. Maria Especialista",
        email="maria@prevdentista.com",
        senha_hash="$2b$12$30Pq5rQhB2e3uRbp84Qu0OfMXUOue20kWYKrw04QW96jDyRwSFepS",
        perfil=PerfilUsuario.DENTISTA,
        ativo=True,
    )

    db.add_all([usuario_dentista1, usuario_dentista2])
    db.flush()

    dentista1 = Dentista(usuario_id=usuario_dentista1.id, tipo=TipoDentista.CLINICO_GERAL)
    dentista2 = Dentista(
        usuario_id=usuario_dentista2.id,
        tipo=TipoDentista.ESPECIALISTA,
        especialidade='Endodontia'
    )
    db.add_all([dentista1, dentista2])

    naturezas = [
        NaturezaProcedimento(codigo="padrao", descricao="Procedimento padrão"),
        NaturezaProcedimento(codigo="canal", descricao="Tratamento de canal"),
        NaturezaProcedimento(codigo="cirurgia_especializada", descricao="Cirurgia especializada"),
        NaturezaProcedimento(codigo="orto", descricao="Ortodontia")
    ]
    db.add_all(naturezas)

    config = ConfigFinanceira(
        clinica_id=clinica.id,
        cenario_comissao_geral=CenarioComissao.UNIFICADO,
        comissao_geral_base=0.20,
        comissao_geral_bonus=0.30,
        meta_faturamento_geral=10000.00,
        pct_execucao_especialista=0.50,
        pct_venda_indicacao=0.10,
        comissao_protese=0.30,
        vigencia_inicio=date(2026, 1, 1),
        vigencia_fim=None
    )
    db.add_all(config)

    taxas = [
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.VISA, forma_pagamento=FormaPagamentoCartao.DEBITO, parcelas=1, taxa_percentual=0.0150, vigencia_inicio=date(2026, 1, 1)),
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.VISA, forma_pagamento=FormaPagamentoCartao.CREDITO, parcelas=1, taxa_percentual=0.0400, vigencia_inicio=date(2026, 1, 1)),
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.VISA, forma_pagamento=FormaPagamentoCartao.CREDITO, parcelas=6, taxa_percentual=0.0700, vigencia_inicio=date(2026, 1, 1)),
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.MASTER, forma_pagamento=FormaPagamentoCartao.DEBITO, parcelas=1, taxa_percentual=0.0150, vigencia_inicio=date(2026, 1, 1)),
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.MASTER, forma_pagamento=FormaPagamentoCartao.CREDITO, parcelas=1, taxa_percentual=0.0400, vigencia_inicio=date(2026, 1, 1)),
        TaxaMaquininha(clinica_id=clinica.id, bandeira=Bandeira.MASTER, forma_pagamento=FormaPagamentoCartao.CREDITO, parcelas=6, taxa_percentual=0.0700, vigencia_inicio=date(2026, 1, 1))
    ]
    db.add_all(taxas)

    db.commit()
    print("Seed aplicado com sucesso")

except Exception as e:
    db.rollback()
    print(f"Erro ao aplicar seed: {e}")
    raise
finally:
    db.close()