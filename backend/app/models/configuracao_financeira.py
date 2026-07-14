import enum
from datetime import date
from decimal import Decimal
from sqlalchemy import Date, ForeignKey, Numeric
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class CenarioComissao(str, enum.Enum):
    UNIFICADO = "unificado"
    INDIVIDUAL = "individual"

class ConfigFinanceira(Base, TimestampMixin):
    __tablename__ = "config_financeira"

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    cenario_comissao_geral: Mapped[CenarioComissao] = mapped_column(
        SAEnum(CenarioComissao, name="cenario_comissao"),
        nullable=False,
        default=CenarioComissao.UNIFICADO,
    )
    comissao_geral_base: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    comissao_geral_bonus: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    meta_faturamento_geral: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    pct_execucao_especialista: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    pct_venda_indicacao: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    comissao_protese: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    vigencia_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_fim: Mapped[date | None] = mapped_column(Date, nullable=True)

    clinica: Mapped["Clinica"] = relationship(back_populates="configuracoes_financeiras")