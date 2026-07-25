from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.procedimento import CategoriaProcedimento
from app.models.dentista import TipoDentista
from app.models.usuario import PerfilUsuario

class PacienteBase(BaseModel):
    nome: str
    cpf: Optional[str] = None
    data_nascimento: Optional[date] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    cep: Optional[str] = None
    endereco: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None

class PacienteCreate(PacienteBase):
    clinica_id: int

class PacienteUpdate(BaseModel):
    nome: Optional[str] = None
    cpf: Optional[str] = None
    data_nascimento: Optional[date] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    cep: Optional[str] = None
    endereco: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None

class PacienteResponse(PacienteBase):
    id: int
    clinica_id: int
    model_config = ConfigDict(from_attributes=True)

class NaturezaProcedimentoResponse(BaseModel):
    id: int
    codigo: str
    descricao: str
    model_config = ConfigDict(from_attributes=True)

class ProcedimentoBase(BaseModel):
    nome: str
    categoria: CategoriaProcedimento
    natureza_id: int
    valor_atual: Decimal
    ativo: bool = True

class ProcedimentoCreate(ProcedimentoBase):
    clinica_id: int

class ProcedimentoUpdate(BaseModel):
    nome: Optional[str] = None
    categoria: Optional[CategoriaProcedimento] = None
    natureza_id: Optional[int] = None
    valor_atual: Optional[Decimal] = None
    ativo: Optional[bool] = None

class ProcedimentoResponse(ProcedimentoBase):
    id: int
    clinica_id: int
    natureza: NaturezaProcedimentoResponse
    model_config = ConfigDict(from_attributes=True)

class UsuarioResponse(BaseModel):
    id: int
    clinica_id: int
    nome: str
    email: str
    perfil: PerfilUsuario
    ativo: bool
    model_config = ConfigDict(from_attributes=True)

class DentistaResponse(BaseModel):
    id: int
    usuario_id: int
    tipo: TipoDentista
    especialidade: Optional[str] = None
    usuario: UsuarioResponse
    model_config = ConfigDict(from_attributes=True)
