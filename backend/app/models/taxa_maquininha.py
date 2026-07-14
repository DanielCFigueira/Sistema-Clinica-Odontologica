import enum
from datetime import date
from decimal import Decimal
from sqlalchemy import Date, ForeignKey, Integer, Numeric
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class Bandeira(str, enum.Enum):
    VISA = "visa"
    MASTER = "master"
    ELO = "elo"
    AMEX = "amex"
    OUTRAS = "outras"

class FormaPagamentoCartao(str, enum.Enum):
    DEBITO = "debito"
    CREDITO = "credito"

class TaxaMaquininha(Base, TimestampMixin):
    __tablename__ = "taxas_maquininha"

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    bandeira: Mapped[Bandeira] = mapped_column(SAEnum(Bandeira, name="bandeira"), nullable=False)
    forma_pagamento: Mapped[FormaPagamentoCartao] = mapped_column(
        SAEnum(FormaPagamentoCartao, name="forma_pagamento_cartao"), nullable=False
    )
    parcelas: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    taxa_percentual: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    vigencia_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_fim: Mapped[date | None] = mapped_column(Date, nullable=True)

    clinica: Mapped["Clinica"] = relationship(back_populates="taxas_maquininha")