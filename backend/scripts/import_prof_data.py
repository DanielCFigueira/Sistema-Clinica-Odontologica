import os
import re
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.clinica import Clinica
from app.models.usuario import Usuario, PerfilUsuario
from app.models.dentista import Dentista, TipoDentista
from app.models.paciente import Paciente
from app.models.procedimento import Procedimento, CategoriaProcedimento
from app.models.natureza_procedimento import NaturezaProcedimento
from app.models.atendimento import Atendimento, StatusPagamentoAtendimento
from app.models.atendimento_procedimento import AtendimentoProcedimento, StatusExecucao
from app.models.atendimento_pagamento import AtendimentoPagamento, FormaPagamento
from app.models.configuracao_financeira import ConfigFinanceira, CenarioComissao
from app.core.security import hash_senha
import ast
import sys
from pathlib import Path

# Permite rodar o script independentemente do diretório atual
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

def parse_sql_values(values_str):
    """Parses a MySQL VALUES string into a list of tuples."""
    # This is a simple regex that assumes no nested parentheses or complex strings with parentheses.
    # We will use ast.literal_eval on each tuple.
    # Replace NULL with None, and clean up for Python eval
    values_str = values_str.replace("NULL", "None")
    
    # We'll try to find all (...), (...)
    matches = re.findall(r'\((.*?)\)', values_str)
    
    parsed = []
    for match in matches:
        try:
            # Add quotes to unquoted strings like enum values if necessary, but ast.literal_eval needs valid Python.
            # A better approach for this script is custom splitting.
            # But let's just do a naive split by comma, ignoring commas inside quotes.
            pass
        except Exception:
            pass
            
    return parsed

# Alternative: just a regex that extracts values carefully
def parse_insert(sql_line):
    # Extract table name
    table_match = re.search(r'INSERT INTO `([^`]+)`', sql_line)
    if not table_match: return None, []
    table = table_match.group(1)
    
    # Extract values string
    values_part = sql_line.split("VALUES")[1].strip()
    if values_part.endswith(";"):
        values_part = values_part[:-1]
    
    # Split by '),('
    if values_part.startswith("("):
        values_part = values_part[1:]
    if values_part.endswith(")"):
        values_part = values_part[:-1]
        
    row_strings = values_part.split("),(")
    
    rows = []
    for row_str in row_strings:
        # Split by comma, respecting quotes
        cols = []
        in_quotes = False
        current_col = []
        for char in row_str:
            if char == "'":
                in_quotes = not in_quotes
            elif char == "," and not in_quotes:
                cols.append("".join(current_col).strip())
                current_col = []
                continue
            current_col.append(char)
        if current_col:
            cols.append("".join(current_col).strip())
            
        # Clean up quotes and NULLs
        clean_cols = []
        for c in cols:
            if c == 'NULL':
                clean_cols.append(None)
            elif c.startswith("'") and c.endswith("'"):
                clean_cols.append(c[1:-1])
            else:
                clean_cols.append(c)
        rows.append(clean_cols)
        
    return table, rows

def import_data(sql_file_path):
    print(f"Reading from {sql_file_path}")
    
    inserts = []
    with open(sql_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Find all INSERT statements
    insert_lines = [line for line in content.split("\n") if line.startswith("INSERT INTO")]
    
    db = SessionLocal()
    
    try:
        # 1. Create a default clinic
        clinica = db.query(Clinica).first()
        if not clinica:
            clinica = Clinica(
                nome_fantasia="Prev Dentista",
                razao_social="Prev Dentista LTDA",
                cnpj="00000000000000"
            )
            db.add(clinica)
            db.commit()
            db.refresh(clinica)
            
        # Default config
        config = db.query(ConfigFinanceira).first()
        if not config:
            config = ConfigFinanceira(
                clinica_id=clinica.id,
                cenario_comissao=CenarioComissao.BRUTO,
                comissao_geral_base=Decimal('0.30'),
                comissao_protese=Decimal('0.20'),
                pct_venda_indicacao=Decimal('0.05'),
                pct_execucao_especialista=Decimal('0.40')
            )
            db.add(config)
            db.commit()

        # Parse data
        data_by_table = {}
        for line in insert_lines:
            table, rows = parse_insert(line)
            if table:
                if table not in data_by_table:
                    data_by_table[table] = []
                data_by_table[table].extend(rows)

        # Map profiles
        perfil_map = {
            'Admin': PerfilUsuario.ADMIN,
            'Dentista': PerfilUsuario.DENTISTA,
            'Atendimento': PerfilUsuario.ATENDIMENTO,
            'master': PerfilUsuario.MASTER
        }

        # 2. Import Usuarios and Dentistas
        old_id_to_dentista_id = {}
        if 'usuarios' in data_by_table:
            for row in data_by_table['usuarios']:
                old_id, nome, login, senha, perfil, criado_em = row
                
                user = db.query(Usuario).filter(Usuario.email == login).first()
                if not user:
                    user = Usuario(
                        clinica_id=clinica.id,
                        nome=nome,
                        email=login,
                        senha_hash=hash_senha("123456"), # Default password
                        perfil=perfil_map.get(perfil, PerfilUsuario.ATENDIMENTO)
                    )
                    db.add(user)
                    db.commit()
                    db.refresh(user)
                
                if user.perfil == PerfilUsuario.DENTISTA or "dentista" in nome.lower():
                    dent = db.query(Dentista).filter(Dentista.usuario_id == user.id).first()
                    if not dent:
                        dent = Dentista(
                            clinica_id=clinica.id,
                            usuario_id=user.id,
                            tipo=TipoDentista.GERAL
                        )
                        db.add(dent)
                        db.commit()
                        db.refresh(dent)
                    old_id_to_dentista_id[int(old_id)] = dent.id

        # 3. Import Pacientes
        old_paciente_id = {}
        if 'pacientes' in data_by_table:
            for row in data_by_table['pacientes']:
                old_id, nome, cpf, data_nasc, email, tel, cep, end, num, comp, bairro, cid, est, foto, c_at, u_at = row
                
                pac = Paciente(
                    clinica_id=clinica.id,
                    nome=nome,
                    cpf=cpf if cpf else None,
                    data_nascimento=datetime.strptime(data_nasc, '%Y-%m-%d').date() if data_nasc and data_nasc != '0000-00-00' else None,
                    email=email if email else None,
                    telefone=tel if tel else None,
                    cep=cep if cep else None,
                    endereco=end if end else None,
                    numero=num if num else None,
                    complemento=comp if comp else None,
                    bairro=bairro if bairro else None,
                    cidade=cid if cid else None,
                    estado=est if est else None
                )
                db.add(pac)
                db.commit()
                db.refresh(pac)
                old_paciente_id[int(old_id)] = pac.id

        # 4. Import Procedimentos
        old_proc_id = {}
        if 'procedimentos' in data_by_table:
            # Create a default Natureza
            nat = db.query(NaturezaProcedimento).first()
            if not nat:
                nat = NaturezaProcedimento(codigo="GERAL", descricao="Geral")
                db.add(nat)
                db.commit()
                db.refresh(nat)

            for row in data_by_table['procedimentos']:
                old_id, nome, cat, tipo, val = row
                
                cat_enum = CategoriaProcedimento.GERAL
                if cat and 'prot' in cat.lower():
                    cat_enum = CategoriaProcedimento.PROTESE
                elif cat and 'esp' in cat.lower():
                    cat_enum = CategoriaProcedimento.ESPECIALIZADO

                proc = Procedimento(
                    clinica_id=clinica.id,
                    natureza_id=nat.id,
                    nome=nome,
                    categoria=cat_enum,
                    valor_atual=Decimal(val) if val else Decimal('0')
                )
                db.add(proc)
                db.commit()
                db.refresh(proc)
                old_proc_id[int(old_id)] = proc.id

        # 5. Import Atendimentos
        old_atend_id = {}
        if 'atendimentos' in data_by_table:
            for row in data_by_table['atendimentos']:
                # id, paciente_id, id_dentista, data_atendimento, valor_total, taxa_cartao, valor_liquido_clinica, custo_auxiliar, comissao_dentista, status_pagamento, url_arquivo, criado_em
                old_id, p_id, d_id, dt_atend, val_tot, taxa_c, val_liq, c_aux, com_d, status_p, url_arq, cr_em = row
                
                st_map = {
                    'Pendente': StatusPagamentoAtendimento.PENDENTE,
                    'Pago Parcialmente': StatusPagamentoAtendimento.PARCIAL,
                    'Pago': StatusPagamentoAtendimento.PAGO
                }
                
                atend = Atendimento(
                    clinica_id=clinica.id,
                    paciente_id=old_paciente_id.get(int(p_id), list(old_paciente_id.values())[0] if old_paciente_id else 1),
                    data_atendimento=datetime.strptime(dt_atend, '%Y-%m-%d %H:%M:%S') if dt_atend else datetime.now(),
                    status_pagamento=st_map.get(status_p, StatusPagamentoAtendimento.PENDENTE),
                    valor_total=Decimal(val_tot) if val_tot else Decimal('0'),
                    valor_liquido_clinica=Decimal(val_liq) if val_liq else Decimal('0')
                )
                db.add(atend)
                db.commit()
                db.refresh(atend)
                old_atend_id[int(old_id)] = atend.id
                
                # Assign default dentista from old data to procedures later

        # 6. Import AtendimentoProcedimentos
        if 'atendimento_procedimentos' in data_by_table:
            for row in data_by_table['atendimento_procedimentos']:
                # id, id_atendimento, id_procedimento, quantidade, valor_procedimento, custo_auxiliar, natureza, url_arquivo, local, descricao, status_execucao, data_execucao
                old_id, id_at, id_pr, qtd, val_pr, cust_aux, nat, url, loc, desc, st_ex, dt_ex = row
                
                atend_proc = AtendimentoProcedimento(
                    atendimento_id=old_atend_id.get(int(id_at)),
                    procedimento_id=old_proc_id.get(int(id_pr)),
                    valor_procedimento_snapshot=Decimal(val_pr) if val_pr else Decimal('0'),
                    comissao_vendedor_snapshot=Decimal('0'),
                    comissao_executor_snapshot=Decimal('0'),
                    valor_clinica_snapshot=Decimal('0'),
                    custo_auxiliar=Decimal(cust_aux) if cust_aux else Decimal('0'),
                    descricao=desc,
                    status_execucao=StatusExecucao.EXECUTADO if st_ex == 'Executado' else StatusExecucao.PENDENTE
                )
                db.add(atend_proc)
            db.commit()

        # 7. Import AtendimentoPagamentos
        if 'atendimento_pagamentos' in data_by_table:
            for row in data_by_table['atendimento_pagamentos']:
                # id, id_atendimento, forma_pagamento, valor, qtd_parcelas
                old_id, id_at, f_pag, val, qtd_p = row
                
                fp_map = {
                    'Dinheiro': FormaPagamento.DINHEIRO,
                    'Pix': FormaPagamento.PIX,
                    'Cartão de Débito': FormaPagamento.DEBITO,
                    'Cartão de Crédito': FormaPagamento.CREDITO,
                    'Boleto': FormaPagamento.PIX, # fallback
                    'Transferência': FormaPagamento.PIX # fallback
                }
                
                pag = AtendimentoPagamento(
                    atendimento_id=old_atend_id.get(int(id_at)),
                    data_pagamento=datetime.now(),
                    valor_pago=Decimal(val) if val else Decimal('0'),
                    forma_pagamento=fp_map.get(f_pag, FormaPagamento.DINHEIRO),
                    parcelas=int(qtd_p) if qtd_p else 1,
                    taxa_maquininha_snapshot=Decimal('0'),
                    valor_liquido_snapshot=Decimal(val) if val else Decimal('0')
                )
                db.add(pag)
            db.commit()

        print("Data imported successfully!")

    except Exception as e:
        print(f"Error importing data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    sql_path = os.path.join(os.path.dirname(__file__), "..", "..", "scratch", "prof_repo", "database", "clinica_prev_dentistas.sql")
    import_data(os.path.abspath(sql_path))
