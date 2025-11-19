from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.infra.sqlalchemy.config.database import get_db
from app.schemas import schemas
from app.infra.sqlalchemy.repositorios.aluno import RepositorioAluno
from app.infra.sqlalchemy.models import models
from app.utils.jwt_bearer import get_current_user
from app.utils.role_checker import role_required


router = APIRouter(prefix="/alunos",
                   tags=["Alunos"],
                   dependencies=[Depends(get_current_user)]
                   )


@router.post("/", response_model=schemas.AlunoResponse, dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_201_CREATED)
def criar_aluno(aluno: schemas.AlunoCreate, db: Session = Depends(get_db)):
    if db.query(models.Aluno).filter(models.Aluno.ra == aluno.ra).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Já existe um aluno cadastrado com RA {aluno.ra}"
        )

    if db.query(models.Usuario).filter(models.Usuario.email == aluno.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Já existe um usuário cadastrado com o e-mail {aluno.email}"
        )

    if db.query(models.Usuario).filter(models.Usuario.telefone == aluno.telefone).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Já existe um usuário cadastrado com o telefone {aluno.telefone}"
        )

    repo = RepositorioAluno(db)
    aluno_criado = repo.criar(aluno)
    return aluno_criado


@router.get("/", response_model=list[schemas.AlunoResponse], dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_200_OK)
def listar_alunos(db: Session = Depends(get_db)):
    repo = RepositorioAluno(db)
    return repo.listar()


@router.get("/{aluno_id}", response_model=schemas.AlunoResponse, dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_200_OK)
def obter_aluno(aluno_id: int, db: Session = Depends(get_db)):
    repo = RepositorioAluno(db)
    aluno = repo.obter(aluno_id)
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return aluno


@router.put("/{aluno_id}", response_model=schemas.AlunoResponse, dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_200_OK)
def editar_aluno(aluno_id: int, aluno: schemas.AlunoUpdate, db: Session = Depends(get_db)):
    repo = RepositorioAluno(db)
    
    if not repo.obter(aluno_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aluno não encontrado")
        
    aluno_editado = repo.editar(aluno_id, aluno)
    return aluno_editado


@router.delete("/{aluno_id}", dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_204_NO_CONTENT)
def remover_aluno(aluno_id: int, db: Session = Depends(get_db)):
    repo = RepositorioAluno(db)
    sucesso = repo.remover(aluno_id)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return {"message": "Aluno removido com sucesso"}


@router.put("/{aluno_id}/feedback", response_model=schemas.FeedbackResponse, dependencies=[Depends(role_required("adm"))], status_code=status.HTTP_200_OK)
def dar_feedback(aluno_id: int, feedback_data: schemas.FeedbackCreate, db: Session = Depends(get_db)):
    repo = RepositorioAluno(db)
    
    # Verifica se o aluno existe
    if not repo.obter(aluno_id):
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    
    # Verifica se o projeto existe
    if not db.query(models.Projeto).filter(models.Projeto.id_projeto == feedback_data.id_projeto).first():
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    feedback_registrado = repo.dar_feedback(aluno_id, feedback_data)
    return feedback_registrado
