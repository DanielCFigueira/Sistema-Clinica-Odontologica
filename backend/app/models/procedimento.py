import enum
from decimal import Decimal
from sqlalchemy import Boolean, ForeignKey, Numeric, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class CategoriaProcedimento(str, enum.Enum):
    GERAL = "geral"
    ESPECIALIZADO = "especializado"
    PROTESE = "protese"

class Procedimento(Base, TimestampMixin):
    __tablename__ = "procedimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False)

    categoria: Mapped[CategoriaProcedimento] = mapped_column(
        SAEnum(CategoriaProcedimento, name="categoria_procedimento"), nullable=False
    )

    natureza_id: Mapped[int] = mapped_column(ForeignKey("naturezas_procedimento.id"), nullable=False)
    valor_atual: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    clinica: Mapped["Clinica"] = relationship(back_populates="procedimentos")
    natureza: Mapped["NaturezaProcedimento"] = relationship(back_populates="procedimentos")