from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query, Path # 1. Import Path
from sqlalchemy.orm import Session
from app.infra.sqlalchemy.config.database import get_db
from app.infra.sqlalchemy.models import models
from app.infra.sqlalchemy.repositorios.nota import RepositorioNota
from app.utils.jwt_bearer import get_current_user
from app.utils.role_checker import role_required
import pandas as pd
from io import BytesIO
from fastapi.responses import StreamingResponse
from datetime import datetime

router = APIRouter(
    prefix="/upload",
    tags=["Notas por Planilha"],
    dependencies=[Depends(get_current_user), Depends(role_required("adm"))]
)

def get_current_semester():
    """Calcula o semestre atual no formato YYYY[1|2]"""
    now = datetime.now()
    year = now.year
    month = now.month
    semester_part = 1 if 1 <= month <= 6 else 2
    return int(f"{year}{semester_part}")

# --- ROTAS DE DOWNLOAD DE TEMPLATES ---

@router.get("/template/individual/{fase}")
def download_template_individual(fase: str, db: Session = Depends(get_db)):
    """
    Gera e baixa uma planilha com todos os alunos de projetos ATIVOS do SEMESTRE ATUAL para a FASE especificada.
    """
    if fase not in ['1', '2']:
        raise HTTPException(status_code=400, detail="A fase deve ser '1' ou '2'.")

    current_semester = get_current_semester()

    alunos_query = db.query(
        models.Usuario.id_usuario,
        models.Usuario.nome.label('nome_aluno'),
        models.Projeto.id_projeto,
        models.Projeto.nome.label('nome_projeto'),
        models.Equipe_Projeto.semestre
    ).join(
        models.Membro_Equipe, models.Usuario.id_usuario == models.Membro_Equipe.id_usuario
    ).join(
        models.Equipe_Projeto, models.Membro_Equipe.id_equipe == models.Equipe_Projeto.id_equipe
    ).join(
        models.Projeto, models.Equipe_Projeto.id_projeto == models.Projeto.id_projeto
    ).filter(
        models.Projeto.status == 'Ativo',
        models.Equipe_Projeto.semestre == current_semester
    ).distinct().all()

    if not alunos_query:
        raise HTTPException(status_code=404, detail="Nenhum aluno encontrado em projetos ativos para o semestre atual.")

    if fase == '1':
        colunas_notas = {
            'MIF_F1': '', 'NEP_F1': '', 'CDI_F1': '', 'CIP_F1': '', 'CIP_F1_MAX': '',
            'OETI_F1': '', 'OGPI_F1': '', 'AAI_F1': '', 'ACI_F1': ''
        }
    else: # fase == '2'
        colunas_notas = {
            'MIF_F2': '', 'NFEP': '', 'CDIF': '', 'CIP_F2': '', 'CIP_F2_MAX': '',
            'OETI_F2': '', 'OGPI_F2': '', 'AAI_F2': '', 'ACI_F2': ''
        }
    
    data = []
    for aluno in alunos_query:
        linha = {
            'id_usuario': aluno.id_usuario,
            'nome_aluno': aluno.nome_aluno,
            'id_projeto': aluno.id_projeto,
            'nome_projeto': aluno.nome_projeto,
            'semestre': aluno.semestre,
        }
        linha.update(colunas_notas)
        data.append(linha)

    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name=f'Notas Individuais F{fase}')
    output.seek(0)

    headers = {
        'Content-Disposition': f'attachment; filename="template_notas_individuais_fase_{fase}_{current_semester}.xlsx"'
    }
    return StreamingResponse(output, headers=headers, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@router.get("/template/equipe/{fase}")
def download_template_equipe(fase: str = Path(..., description="Fase do projeto ('1' ou '2')"), db: Session = Depends(get_db)): # 2. Use Path instead of Query
    """
    Gera e baixa uma planilha com todas as equipes de projetos ATIVOS do SEMESTRE ATUAL para a FASE especificada.
    """
    current_semester = get_current_semester()
    
    if fase not in ['1', '2']:
        raise HTTPException(status_code=400, detail="A fase deve ser '1' ou '2'.")

    equipes_query = db.query(
        models.Equipe.id_equipe,
        models.Equipe.nome.label('nome_equipe'),
        models.Projeto.id_projeto,
        models.Projeto.nome.label('nome_projeto'),
        models.Equipe_Projeto.semestre
    ).join(
        models.Equipe_Projeto, models.Equipe.id_equipe == models.Equipe_Projeto.id_equipe
    ).join(
        models.Projeto, models.Equipe_Projeto.id_projeto == models.Projeto.id_projeto
    ).filter(
        models.Projeto.status == 'Ativo',
        models.Equipe_Projeto.fase == fase,
        models.Equipe_Projeto.semestre == current_semester
    ).distinct().all()

    if not equipes_query:
        raise HTTPException(status_code=404, detail=f"Nenhuma equipe encontrada para projetos ativos na fase {fase} do semestre atual.")

    if fase == '1':
        colunas_notas = {
            'APP': '', 'OET_F1': '', 'OGP_F1': '', 'A360_F1': '', 'NEP_F1': '', 'PM_Canvas': '',
            'Plano_Projeto': '', 'Cronograma': '', 'EP_F1': ''
        }
    else: # fase == '2'
        colunas_notas = {
            'NEP_F1': '', 'OET_F2': '', 'OGP_F2': '', 'A360_F2': '', 'ED': '', 'SD': '',
            'APF': '', 'NFEP': '', 'EP_F2': '', 'Resumo_Executivo': '', 'Caderno_de_Entregas_Final': ''
        }

    data = []
    for equipe in equipes_query:
        linha = {
            'id_equipe': equipe.id_equipe,
            'nome_equipe': equipe.nome_equipe,
            'id_projeto': equipe.id_projeto,
            'nome_projeto': equipe.nome_projeto,
            'semestre': equipe.semestre,
        }
        linha.update(colunas_notas)
        data.append(linha)
    
    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name=f'Notas Equipe Fase {fase}')
    output.seek(0)

    headers = {
        'Content-Disposition': f'attachment; filename="template_notas_equipe_fase_{fase}_{current_semester}.xlsx"'
    }
    return StreamingResponse(output, headers=headers, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


# --- ROTAS DE UPLOAD DE NOTAS ---

@router.post("/notas/individual/f1")
async def upload_notas_individuais_f1(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Formato de arquivo inválido. Use .xlsx ou .csv")

    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents)) if file.filename.endswith('.xlsx') else pd.read_csv(BytesIO(contents))
        df = df.where(pd.notna(df), None)

        repo_nota = RepositorioNota(db)
        
        for _, row in df.iterrows():
            nota_data = row.to_dict()
            
            nota_data.pop('nome_aluno', None)
            nota_data.pop('nome_projeto', None)
            
            repo_nota.upsert_nota_individual_f1(nota_data)

        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao processar o arquivo: {e}")

    return {"message": "Notas individuais da Fase 1 importadas com sucesso!"}

@router.post("/notas/individual/f2")
async def upload_notas_individuais_f2(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Formato de arquivo inválido. Use .xlsx ou .csv")

    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents)) if file.filename.endswith('.xlsx') else pd.read_csv(BytesIO(contents))
        df = df.where(pd.notna(df), None)

        repo_nota = RepositorioNota(db)
        
        for _, row in df.iterrows():
            nota_data = row.to_dict()
            
            nota_data.pop('nome_aluno', None)
            nota_data.pop('nome_projeto', None)
            
            repo_nota.upsert_nota_individual_f2(nota_data)

        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao processar o arquivo: {e}")

    return {"message": "Notas individuais da Fase 2 importadas com sucesso!"}


@router.post("/notas/equipe/f1")
async def upload_notas_equipe_f1(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Formato de arquivo inválido. Use .xlsx ou .csv")
    
    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents)) if file.filename.endswith('.xlsx') else pd.read_csv(BytesIO(contents))
        df = df.where(pd.notna(df), None)

        repo_nota = RepositorioNota(db)
        
        for _, row in df.iterrows():
            nota_data = row.to_dict()

            nota_data.pop('nome_equipe', None)
            nota_data.pop('nome_projeto', None)

            repo_nota.upsert_nota_equipe_f1(nota_data)
        
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao processar o arquivo: {e}")

    return {"message": "Notas de equipe (Fase 1) importadas com sucesso!"}


@router.post("/notas/equipe/f2")
async def upload_notas_equipe_f2(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Formato de arquivo inválido. Use .xlsx ou .csv")
    
    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents)) if file.filename.endswith('.xlsx') else pd.read_csv(BytesIO(contents))
        df = df.where(pd.notna(df), None)

        repo_nota = RepositorioNota(db)
        
        for _, row in df.iterrows():
            nota_data = row.to_dict()

            nota_data.pop('nome_equipe', None)
            nota_data.pop('nome_projeto', None)

            repo_nota.upsert_nota_equipe_f2(nota_data)
        
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro ao processar o arquivo: {e}")

    return {"message": "Notas de equipe (Fase 2) importadas com sucesso!"}