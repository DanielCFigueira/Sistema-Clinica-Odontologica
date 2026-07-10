import enum 
from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin
 
class PerfilUsuario(str, enum.Enum):
    ADMIN = "admin"
    RECEPCIONISTA = "recepcionista"
    DENTISTA = "dentista"


class Usuario(Base, TimestampMixin):
    __tablename__ = 'usuarios'

    id: Mapped[int] = mapped_column(primary_key=True)
    clinica_id: Mapped[int] = mapped_column(ForeignKey("clinicas.id"), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    perfil: Mapped[PerfilUsuario] = mapped_column(
        SAEnum(PerfilUsuario, name="perfil_usuario"), nullable=False
    )
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    clinica: Mapped["Clinica"] = relationship(back_populates="usuarios")
    dentista: Mapped["Dentista | None"] = relationship(back_populates="usuario", uselist=False)