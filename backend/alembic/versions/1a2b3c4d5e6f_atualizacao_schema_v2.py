"""atualizacao_schema_v2

Revision ID: 1a2b3c4d5e6f
Revises: 0c2812064f98
Create Date: 2026-07-24 18:59:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '1a2b3c4d5e6f'
down_revision: Union[str, None] = '0c2812064f98'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # Update Paciente table with extra address/details fields
    op.add_column('pacientes', sa.Column('data_nascimento', sa.Date(), nullable=True))
    op.add_column('pacientes', sa.Column('cep', sa.String(length=10), nullable=True))
    op.add_column('pacientes', sa.Column('endereco', sa.String(length=255), nullable=True))
    op.add_column('pacientes', sa.Column('numero', sa.String(length=20), nullable=True))
    op.add_column('pacientes', sa.Column('complemento', sa.String(length=100), nullable=True))
    op.add_column('pacientes', sa.Column('bairro', sa.String(length=100), nullable=True))
    op.add_column('pacientes', sa.Column('cidade', sa.String(length=100), nullable=True))
    op.add_column('pacientes', sa.Column('estado', sa.String(length=2), nullable=True))

    # Update AtendimentoProcedimento table field names
    op.add_column('atendimento_procedimentos', sa.Column('custo_auxiliar', sa.Numeric(precision=10, scale=2), server_default='0.00', nullable=False))
    op.add_column('atendimento_procedimentos', sa.Column('descricao', sa.String(length=500), nullable=True))
    op.alter_column('atendimento_procedimentos', 'natureza_id', existing_type=sa.INTEGER(), nullable=True)

    # Update Atendimento table
    op.add_column('atendimentos', sa.Column('observacoes', sa.String(length=500), nullable=True))

def downgrade() -> None:
    pass
