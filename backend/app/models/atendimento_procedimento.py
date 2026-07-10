import enum
from decimal import Decimal
from sqlalchemy import ForeignKey, Numeric
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin


class StatusExecucao(str, enum.Enum):
    PENDENTE = "pendente"
    EXECUTADO = "executado"
    CANCELADO = "cancelado"


class AtendimentoProcedimento(Base, TimestampMixin):
    __tablename__ = "atendimento_procedimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    atendimento_id: Mapped[int] = mapped_column(ForeignKey("atendimentos.id"), nullable=False, index=True)
    procedimento_id: Mapped[int] = mapped_column(ForeignKey("procedimentos.id"), nullable=False)
    natureza_id: Mapped[int] = mapped_column(ForeignKey("naturezas_procedimento.id"), nullable=False)
    dentista_vendedor_id: Mapped[int | None] = mapped_column(ForeignKey("dentistas.id"), nullable=True)
    dentista_executor_id: Mapped[int | None] = mapped_column(ForeignKey("dentistas.id"), nullable=True)

    # --- campos snapshot: calculados uma vez e nunca recalculados ---
    valor_procedimento: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    comissao_vendedor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    comissao_executor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    valor_liquido_clinica: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    status_execucao: Mapped[StatusExecucao] = mapped_column(
        SAEnum(StatusExecucao, name="status_execucao"),
        nullable=False,
        default=StatusExecucao.EXECUTADO,
    )

    atendimento: Mapped["Atendimento"] = relationship(back_populates="procedimentos")
    procedimento: Mapped["Procedimento"] = relationship()
    natureza: Mapped["NaturezaProcedimento"] = relationship()
    dentista_vendedor: Mapped["Dentista | None"] = relationship(
        foreign_keys=[dentista_vendedor_id], back_populates="procedimentos_vendidos"
    )
    dentista_executor: Mapped["Dentista | None"] = relationship(
        foreign_keys=[dentista_executor_id], back_populates="procedimentos_executados"
    )