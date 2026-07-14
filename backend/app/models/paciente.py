from datetime import date
from sqlalchemy import Date, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class Paciente(Base, TimestampMixin):
    __tablename__ = "pacientes"
    __table_args__ = (UniqueConstraint("clinica_id", "cpf", name="uq_paciente_clinica_cpf"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False)
    cpf: Mapped[str | None] = mapped_column(String(14), nullable=True)
    data_nascimento: Mapped[date | None] = mapped_column(Date, nullable=True)

    clinica: Mapped["Clinica"] = relationship(back_populates="pacientes")
    atendimentos: Mapped[list["Atendimento"]] = relationship(back_populates="paciente")