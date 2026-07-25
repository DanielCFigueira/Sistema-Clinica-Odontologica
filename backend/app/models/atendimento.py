import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class StatusPagamentoAtendimento(str, enum.Enum):
    PENDENTE = "pendente"
    PARCIAL = "parcial"
    PAGO = "pago"

class Atendimento(Base, TimestampMixin):
    __tablename__ = "atendimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("pacientes.id"), nullable=False, index=True)
    data_atendimento: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status_pagamento: Mapped[StatusPagamentoAtendimento] = mapped_column(
        SAEnum(StatusPagamentoAtendimento, name="status_pagamento_atendimento"),
        nullable=False,
        default=StatusPagamentoAtendimento.PENDENTE,
    )
    valor_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    valor_liquido_clinica: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    observacoes: Mapped[str | None] = mapped_column(String(500), nullable=True)

    clinica: Mapped["Clinica"] = relationship(back_populates="atendimentos")
    paciente: Mapped["Paciente"] = relationship(back_populates="atendimentos")
    procedimentos: Mapped[list["AtendimentoProcedimento"]] = relationship(
        back_populates="atendimento", cascade="all, delete-orphan"
    )
    pagamentos: Mapped[list["AtendimentoPagamento"]] = relationship(
        back_populates="atendimento", cascade="all, delete-orphan"
    )