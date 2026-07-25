import enum
from decimal import Decimal
from sqlalchemy import ForeignKey, Numeric, String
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
    natureza_id: Mapped[int | None] = mapped_column(ForeignKey("naturezas_procedimento.id"), nullable=True)
    dentista_vendedor_id: Mapped[int | None] = mapped_column(ForeignKey("dentistas.id"), nullable=True)
    dentista_executor_id: Mapped[int | None] = mapped_column(ForeignKey("dentistas.id"), nullable=True)

    valor_procedimento_snapshot: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    comissao_vendedor_snapshot: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    comissao_executor_snapshot: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    valor_clinica_snapshot: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    custo_auxiliar: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    descricao: Mapped[str | None] = mapped_column(String(500), nullable=True)

    status_execucao: Mapped[StatusExecucao] = mapped_column(
        SAEnum(StatusExecucao, name="status_execucao"),
        nullable=False,
        default=StatusExecucao.EXECUTADO,
    )

    atendimento: Mapped["Atendimento"] = relationship(back_populates="procedimentos")
    procedimento: Mapped["Procedimento"] = relationship()
    natureza: Mapped["NaturezaProcedimento | None"] = relationship()
    dentista_vendedor: Mapped["Dentista | None"] = relationship(
        foreign_keys=[dentista_vendedor_id], back_populates="procedimentos_vendidos"
    )
    dentista_executor: Mapped["Dentista | None"] = relationship(
        foreign_keys=[dentista_executor_id], back_populates="procedimentos_executados"
    )