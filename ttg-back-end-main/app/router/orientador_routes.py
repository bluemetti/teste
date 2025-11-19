from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.infra.sqlalchemy.config.database import get_db
from app.schemas import schemas
from app.infra.sqlalchemy.repositorios.orientador import RepositorioOrientador
from app.utils.jwt_bearer import get_current_user
from app.utils.role_checker import role_required


router = APIRouter(prefix="/orientadores",
                   tags=["Orientadores"],
                   dependencies=[Depends(get_current_user),
                                 Depends(role_required("adm"))]
                   )


@router.post("/", response_model=schemas.OrientadorResponse, status_code=status.HTTP_201_CREATED)
def criar_orientador(orientador: schemas.OrientadorCreate, db: Session = Depends(get_db)):
    repo = RepositorioOrientador(db)
    return repo.criar(orientador)


@router.get("/", response_model=list[schemas.OrientadorResponse], status_code=status.HTTP_200_OK)
def listar_orientadores(db: Session = Depends(get_db)):
    repo = RepositorioOrientador(db)
    return repo.listar()


@router.get("/{orientador_id}", response_model=schemas.OrientadorResponse, status_code=status.HTTP_200_OK)
def obter_orientador(orientador_id: int, db: Session = Depends(get_db)):
    repo = RepositorioOrientador(db)
    orientador = repo.obter(orientador_id)
    if not orientador:
        raise HTTPException(
            status_code=404, detail="Orientador não encontrado")
    return orientador


@router.put("/{orientador_id}", response_model=schemas.OrientadorResponse, status_code=status.HTTP_200_OK)
def editar_orientador(orientador_id: int, orientador: schemas.OrientadorUpdate, db: Session = Depends(get_db)):
    repo = RepositorioOrientador(db)

    if not repo.obter(orientador_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Orientador não encontrado")

    orientador_editado = repo.editar(orientador_id, orientador)
    return orientador_editado


@router.delete("/{orientador_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_orientador(orientador_id: int, db: Session = Depends(get_db)):
    repo = RepositorioOrientador(db)
    if not repo.remover(orientador_id):
        raise HTTPException(
            status_code=404, detail="Orientador não encontrado")


