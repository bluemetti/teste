from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.infra.sqlalchemy.config.database import get_db
from app.schemas import schemas
from app.infra.sqlalchemy.repositorios.nota import RepositorioNota
from app.utils.jwt_bearer import get_current_user
from app.utils.role_checker import role_required
from app.infra.sqlalchemy.models import models

router = APIRouter(
    prefix="/notas",
    tags=["Notas"],
    dependencies=[Depends(get_current_user)]
)

# --- Rotas para Notas Individuais F1 ---


@router.post("/individuais/f1", response_model=schemas.NotaIndividualF1Response, status_code=status.HTTP_201_CREATED, dependencies=[Depends(role_required("adm"))])
def criar_nota_individual_f1(nota: schemas.NotaIndividualF1Create, db: Session = Depends(get_db)):
    return RepositorioNota(db).criar_nota_individual_f1(nota)


@router.get("/individuais/f1/{aluno_id}", response_model=list[schemas.NotaIndividualF1Response])
def listar_notas_individuais_f1(aluno_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "adm" and current_user.get("user_id") != aluno_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
    return RepositorioNota(db).listar_notas_individuais_f1_por_aluno(aluno_id)


@router.put("/individuais/f1/{projeto_id}/{aluno_id}/{semestre}", response_model=schemas.NotaIndividualF1Response, dependencies=[Depends(role_required("adm"))])
def editar_nota_individual_f1(projeto_id: int, aluno_id: int, semestre: int, nota: schemas.NotaIndividualF1Create, db: Session = Depends(get_db)):
    repo = RepositorioNota(db)
    if not repo.obter_nota_individual_f1(projeto_id, aluno_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")
    return repo.editar_nota_individual_f1(projeto_id, aluno_id, semestre, nota)


@router.delete("/individuais/f1/{projeto_id}/{aluno_id}/{semestre}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_required("adm"))])
def remover_nota_individual_f1(projeto_id: int, aluno_id: int, semestre: int, db: Session = Depends(get_db)):
    if not RepositorioNota(db).remover_nota_individual_f1(projeto_id, aluno_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")

# --- Rotas para Notas Individuais F2 ---


@router.post("/individuais/f2", response_model=schemas.NotaIndividualF2Response, status_code=status.HTTP_201_CREATED, dependencies=[Depends(role_required("adm"))])
def criar_nota_individual_f2(nota: schemas.NotaIndividualF2Create, db: Session = Depends(get_db)):
    return RepositorioNota(db).criar_nota_individual_f2(nota)


@router.get("/individuais/f2/{aluno_id}", response_model=list[schemas.NotaIndividualF2Response])
def listar_notas_individuais_f2(aluno_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "adm" and current_user.get("user_id") != aluno_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")
    return RepositorioNota(db).listar_notas_individuais_f2_por_aluno(aluno_id)


@router.put("/individuais/f2/{projeto_id}/{aluno_id}/{semestre}", response_model=schemas.NotaIndividualF2Response, dependencies=[Depends(role_required("adm"))])
def editar_nota_individual_f2(projeto_id: int, aluno_id: int, semestre: int, nota: schemas.NotaIndividualF2Create, db: Session = Depends(get_db)):
    repo = RepositorioNota(db)
    if not repo.obter_nota_individual_f2(projeto_id, aluno_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")
    return repo.editar_nota_individual_f2(projeto_id, aluno_id, semestre, nota)


@router.delete("/individuais/f2/{projeto_id}/{aluno_id}/{semestre}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_required("adm"))])
def remover_nota_individual_f2(projeto_id: int, aluno_id: int, semestre: int, db: Session = Depends(get_db)):
    if not RepositorioNota(db).remover_nota_individual_f2(projeto_id, aluno_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")

# --- Rotas para Notas de Equipe F1 ---


@router.post("/equipe/f1", response_model=schemas.NotaEquipeF1Response, status_code=status.HTTP_201_CREATED, dependencies=[Depends(role_required("adm"))])
def criar_nota_equipe_f1(nota: schemas.NotaEquipeF1Create, db: Session = Depends(get_db)):
    return RepositorioNota(db).criar_nota_equipe_f1(nota)


@router.get("/equipe/f1/{equipe_id}", response_model=list[schemas.NotaEquipeF1Response])
def listar_notas_equipe_f1(equipe_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    # Verifica se o usuário é membro da equipe ou adm
    if current_user.get("role") != "adm":
        membro = db.query(models.Membro_Equipe).filter_by(
            id_equipe=equipe_id, id_usuario=current_user.get("user_id")).first()
        if not membro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")

    return db.query(models.Nota_Equipe_F1).filter(models.Nota_Equipe_F1.id_equipe == equipe_id).all()


@router.put("/equipe/f1/{projeto_id}/{equipe_id}/{semestre}", response_model=schemas.NotaEquipeF1Response, dependencies=[Depends(role_required("adm"))])
def editar_nota_equipe_f1(projeto_id: int, equipe_id: int, semestre: int, nota: schemas.NotaEquipeF1Create, db: Session = Depends(get_db)):
    repo = RepositorioNota(db)
    if not repo.obter_nota_equipe_f1(projeto_id, equipe_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")
    return repo.editar_nota_equipe_f1(projeto_id, equipe_id, semestre, nota)


@router.delete("/equipe/f1/{projeto_id}/{equipe_id}/{semestre}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_required("adm"))])
def remover_nota_equipe_f1(projeto_id: int, equipe_id: int, semestre: int, db: Session = Depends(get_db)):
    if not RepositorioNota(db).remover_nota_equipe_f1(projeto_id, equipe_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")

# --- Rotas para Notas de Equipe F2 ---


@router.post("/equipe/f2", response_model=schemas.NotaEquipeF2Response, status_code=status.HTTP_201_CREATED, dependencies=[Depends(role_required("adm"))])
def criar_nota_equipe_f2(nota: schemas.NotaEquipeF2Create, db: Session = Depends(get_db)):
    return RepositorioNota(db).criar_nota_equipe_f2(nota)


@router.get("/equipe/f2/{equipe_id}", response_model=list[schemas.NotaEquipeF2Response])
def listar_notas_equipe_f2(equipe_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    # Verifica se o usuário é membro da equipe ou adm
    if current_user.get("role") != "adm":
        membro = db.query(models.Membro_Equipe).filter_by(
            id_equipe=equipe_id, id_usuario=current_user.get("user_id")).first()
        if not membro:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado")

    return db.query(models.Nota_Equipe_F2).filter(models.Nota_Equipe_F2.id_equipe == equipe_id).all()


@router.put("/equipe/f2/{projeto_id}/{equipe_id}/{semestre}", response_model=schemas.NotaEquipeF2Response, dependencies=[Depends(role_required("adm"))])
def editar_nota_equipe_f2(projeto_id: int, equipe_id: int, semestre: int, nota: schemas.NotaEquipeF2Create, db: Session = Depends(get_db)):
    repo = RepositorioNota(db)
    if not repo.obter_nota_equipe_f2(projeto_id, equipe_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")
    return repo.editar_nota_equipe_f2(projeto_id, equipe_id, semestre, nota)


@router.delete("/equipe/f2/{projeto_id}/{equipe_id}/{semestre}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_required("adm"))])
def remover_nota_equipe_f2(projeto_id: int, equipe_id: int, semestre: int, db: Session = Depends(get_db)):
    if not RepositorioNota(db).remover_nota_equipe_f2(projeto_id, equipe_id, semestre):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Nota não encontrada")
