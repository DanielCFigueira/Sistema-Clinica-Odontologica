from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.deps import get_current_user
from app.models.paciente import Paciente
from app.models.procedimento import Procedimento
from app.models.natureza_procedimento import NaturezaProcedimento
from app.models.usuario import Usuario
from app.models.dentista import Dentista
from app.schemas.cadastros import (
    PacienteCreate, PacienteUpdate, PacienteResponse,
    ProcedimentoCreate, ProcedimentoUpdate, ProcedimentoResponse,
    UsuarioResponse, DentistaResponse, NaturezaProcedimentoResponse
)

router = APIRouter(prefix="/cadastros", tags=["cadastros"])

# PACIENTES
@router.get("/pacientes", response_model=List[PacienteResponse])
def listar_pacientes(
    clinica_id: int,
    busca: Optional[str] = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    query = db.query(Paciente).filter(Paciente.clinica_id == clinica_id)
    if busca:
        query = query.filter(Paciente.nome.ilike(f"%{busca}%"))
    return query.order_by(Paciente.nome).all()

@router.post("/pacientes", response_model=PacienteResponse)
def criar_paciente(
    paciente_in: PacienteCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    paciente = Paciente(**paciente_in.model_dump())
    db.add(paciente)
    db.commit()
    db.refresh(paciente)
    return paciente

@router.put("/pacientes/{paciente_id}", response_model=PacienteResponse)
def atualizar_paciente(
    paciente_id: int,
    paciente_in: PacienteUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")
    for field, value in paciente_in.model_dump(exclude_unset=True).items():
        setattr(paciente, field, value)
    db.commit()
    db.refresh(paciente)
    return paciente

@router.delete("/pacientes/{paciente_id}")
def excluir_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")
    db.delete(paciente)
    db.commit()
    return {"ok": True}

# PROCEDIMENTOS E NATUREZAS
@router.get("/naturezas-procedimento", response_model=List[NaturezaProcedimentoResponse])
def listar_naturezas(db: Session = Depends(get_db)):
    return db.query(NaturezaProcedimento).all()

@router.get("/procedimentos", response_model=List[ProcedimentoResponse])
def listar_procedimentos(
    clinica_id: int,
    busca: Optional[str] = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    query = db.query(Procedimento).filter(Procedimento.clinica_id == clinica_id)
    if busca:
        query = query.filter(Procedimento.nome.ilike(f"%{busca}%"))
    return query.order_by(Procedimento.nome).all()

@router.post("/procedimentos", response_model=ProcedimentoResponse)
def criar_procedimento(
    proc_in: ProcedimentoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    procedimento = Procedimento(**proc_in.model_dump())
    db.add(procedimento)
    db.commit()
    db.refresh(procedimento)
    return procedimento

@router.put("/procedimentos/{procedimento_id}", response_model=ProcedimentoResponse)
def atualizar_procedimento(
    procedimento_id: int,
    proc_in: ProcedimentoUpdate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    proc = db.query(Procedimento).filter(Procedimento.id == procedimento_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado")
    for field, value in proc_in.model_dump(exclude_unset=True).items():
        setattr(proc, field, value)
    db.commit()
    db.refresh(proc)
    return proc

@router.delete("/procedimentos/{procedimento_id}")
def excluir_procedimento(
    procedimento_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    proc = db.query(Procedimento).filter(Procedimento.id == procedimento_id).first()
    if not proc:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado")
    proc.ativo = False
    db.commit()
    return {"ok": True}

# DENTISTAS
@router.get("/dentistas", response_model=List[DentistaResponse])
def listar_dentistas(
    clinica_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    return db.query(Dentista).join(Usuario).filter(Usuario.clinica_id == clinica_id).all()
