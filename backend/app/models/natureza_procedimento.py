from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class NaturezaProcedimento(Base, TimestampMixin):
    __tablename__ = "naturezas_procedimento"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    descricao: Mapped[str] = mapped_column(String(150), nullable=False)

    procedimentos: Mapped[list["Procedimento"]] = relationship(back_populates="natureza")