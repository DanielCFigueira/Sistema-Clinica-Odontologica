from decimal import Decimal
from sqlalchemy import ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class AtendimentoPagamento(Base, TimestampMixin):
    __tablename__ = "atendimento_pagamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    atendimento_id: Mapped[int] = mapped_column(ForeignKey("atendimentos.id"), nullable=False, index=True)
    taxa_maquininha_id: Mapped[int | None] = mapped_column(
        ForeignKey("taxas_maquininha.id"), nullable=True
    )

    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    qtd_parcelas: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    taxa_aplicada: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False, default=0)
    valor_liquido: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    atendimento: Mapped["Atendimento"] = relationship(back_populates="pagamentos")  
    taxa_maquininha: Mapped["TaxaMaquininha | None"] = relationship()