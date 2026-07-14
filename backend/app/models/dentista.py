import enum
from sqlalchemy import ForeignKey, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class TipoDentista(str, enum.Enum):
    CLINICO_GERAL = "clinico_geral"
    ESPECIALISTA = "especialista"


class Dentista(Base, TimestampMixin):
    __tablename__ = "dentistas"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False, unique=True)
    tipo: Mapped[TipoDentista] = mapped_column(
        SAEnum(TipoDentista, name="tipo_dentista"), nullable=False
    )
    especialidade: Mapped[str | None] = mapped_column(String(100), nullable=True)

    usuario: Mapped["Usuario"] = relationship(back_populates="dentista")
    metas: Mapped[list["MetaDentista"]] = relationship(back_populates="dentista")

    procedimentos_vendidos: Mapped[list["AtendimentoProcedimento"]] = relationship(
        foreign_keys="AtendimentoProcedimento.dentista_vendedor_id",
        back_populates="dentista_vendedor",
    )
    procedimentos_executados: Mapped[list["AtendimentoProcedimento"]] = relationship(
        foreign_keys="AtendimentoProcedimento.dentista_executor_id",
        back_populates="dentista_executor",
    )