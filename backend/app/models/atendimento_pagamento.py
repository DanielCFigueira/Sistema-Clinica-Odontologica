import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class FormaPagamento(str, enum.Enum):
    DINHEIRO = "dinheiro"
    PIX = "pix"
    DEBITO = "debito"
    CREDITO = "credito"

class AtendimentoPagamento(Base, TimestampMixin):
    __tablename__ = "atendimento_pagamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    atendimento_id: Mapped[int] = mapped_column(ForeignKey("atendimentos.id"), nullable=False, index=True)
    data_pagamento: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valor_pago: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    forma_pagamento: Mapped[FormaPagamento] = mapped_column(
        SAEnum(FormaPagamento, name="forma_pagamento_enum"), nullable=False
    )
    bandeira: Mapped[str | None] = mapped_column(String(30), nullable=True)
    parcelas: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    taxa_maquininha_snapshot: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False, default=0)
    valor_liquido_snapshot: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    atendimento: Mapped["Atendimento"] = relationship(back_populates="pagamentos")