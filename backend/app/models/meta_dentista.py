from datetime import date
from decimal import Decimal
from sqlalchemy import Date, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class MetaDentista(Base, TimestampMixin):
    __tablename__ = "metas_dentista"

    id: Mapped[int] = mapped_column(primary_key=True)
    dentista_id: Mapped[int] = mapped_column(ForeignKey("dentistas.id"), nullable=False, index=True)
    meta_individual: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    vigencia_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_fim: Mapped[date | None] = mapped_column(Date, nullable=True)

    dentista: Mapped["Dentista"] = relationship(back_populates="metas")