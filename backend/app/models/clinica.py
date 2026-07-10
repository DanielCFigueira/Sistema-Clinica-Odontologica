from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin

class Clinica(Base, TimestampMixin):
    __tablename__ = "clinicas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False)
    cnpj: Mapped[str | None] = mapped_column(String(18), unique=True, nullable=True)
    plano: Mapped[str] = mapped_column(String(30), default="padrao", server_default="padrao")

    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="clinica")
    pacientes: Mapped[list["Paciente"]] = relationship(back_populates="clinica")
    procedimentos: Mapped[list["Procedimento"]] = relationship(back_populates="clinica")
    configuracoes_financeiras: Mapped[list["ConfigFinanceira"]] = relationship(back_populates="clinica")
    taxas_maquininha: Mapped[list[TaxaMaquininha]] = relationship(back_populates="clinica")
    atendimentos: Mapped[list["Atendimento"]] = relationship(back_populates="clinica")

    
