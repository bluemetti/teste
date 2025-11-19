from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.infra.sqlalchemy.config.database import get_db
from app.schemas import schemas
from app.infra.sqlalchemy.repositorios.encontro import RepositorioEncontro
from app.utils.jwt_bearer import get_current_user
from app.utils.role_checker import role_required
from app.infra.sqlalchemy.models import models

router = APIRouter(
    prefix="/encontros",
    tags=["Encontros"],
    dependencies=[Depends(get_current_user)]
)


@router.post("/", response_model=schemas.EncontroResponse, status_code=status.HTTP_201_CREATED)
def criar_encontro(encontro: schemas.EncontroCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    repo = RepositorioEncontro(db)
    user_role = current_user.get("role")

    tipo_encontro = db.query(models.Tipo_Encontro).filter(
        models.Tipo_Encontro.id_tipo_encontro == encontro.id_tipo_encontro).first()
    if not tipo_encontro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Tipo de encontro não encontrado")

    permissoes_adm = [
        "Encontro de Instrução Geral",
        "Reunião de Acompanhamento de Projeto",
        "Apresentação Parcial",
        "Apresentação Final",
        "Reuniões Presenciais Obrigatórias",
        "Liderança nas reuniões de acompanhamento",
    ]

    permissoes_aluno = [
        "Reuniões de orientação técnica",
        "Reuniões com o cliente",
    ]

    if user_role == "aluno":
        if tipo_encontro.descricao not in permissoes_aluno:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Alunos não podem registrar este tipo de encontro.")
        if encontro.anotacoes:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Alunos não podem adicionar anotações ao criar um encontro.")

    elif user_role == "adm":
        if tipo_encontro.descricao not in permissoes_adm:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Administradores não podem registrar este tipo de encontro.")
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado.")

    return repo.criar_encontro(encontro)


@router.get("/tipos", response_model=list[schemas.TipoEncontroResponse])
def listar_tipos_encontro(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    repo = RepositorioEncontro(db)
    tipos_encontro = repo.listar_tipos_encontro()
    user_role = current_user.get("role")

    if user_role == "adm":
        permissoes_adm = [
            "Encontro de Instrução Geral",
            "Reunião de Acompanhamento de Projeto",
            "Apresentação Parcial",
            "Apresentação Final",
            "Reuniões Presenciais Obrigatórias",
            "Liderança nas reuniões de acompanhamento",
        ]
        return [tipo for tipo in tipos_encontro if tipo.descricao in permissoes_adm]

    if user_role == "aluno":
        permissoes_aluno = [
            "Reuniões de orientação técnica",
            "Reuniões com o cliente",
        ]
        return [tipo for tipo in tipos_encontro if tipo.descricao in permissoes_aluno]

    return []


@router.get("/projeto/{projeto_id}", response_model=list[schemas.EncontroResponse])
def listar_encontros(projeto_id: int, db: Session = Depends(get_db)):
    return RepositorioEncontro(db).listar_encontros_por_projeto(projeto_id)


@router.put("/{encontro_id}", response_model=schemas.EncontroResponse)
def editar_encontro(encontro_id: int, encontro: schemas.EncontroUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    repo = RepositorioEncontro(db)
    db_encontro = repo.obter_encontro(encontro_id)
    if not db_encontro or not db_encontro.tipo_encontro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Encontro ou tipo de encontro não encontrado")

    user_role = current_user.get("role")
    tipo_encontro_descricao = db_encontro.tipo_encontro.descricao

    if user_role == 'aluno':
        if tipo_encontro_descricao != 'Reuniões de orientação técnica' or encontro.minutos_reuniao is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Alunos só podem registrar os minutos de reuniões de orientação técnica.")
        if encontro.anotacoes is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Alunos não podem editar anotações.")
    elif user_role != 'adm':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acesso negado.")

    return repo.editar_encontro(encontro_id, encontro)


@router.delete("/{encontro_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(role_required("adm"))])
def remover_encontro(encontro_id: int, db: Session = Depends(get_db)):
    if not RepositorioEncontro(db).remover_encontro(encontro_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Encontro não encontrado")


@router.post("/frequencia", response_model=schemas.FrequenciaResponse, status_code=status.HTTP_201_CREATED)
def registrar_frequencia(frequencia: schemas.FrequenciaCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    repo = RepositorioEncontro(db)

    encontro = repo.obter_encontro(frequencia.id_encontro)
    if not encontro or not encontro.tipo_encontro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Encontro ou tipo de encontro não encontrado")

    tipo_encontro_descricao = encontro.tipo_encontro.descricao
    user_role = current_user.get("role")

    permissoes_adm = [
        "Encontro de Instrução Geral",
        "Reunião de Acompanhamento de Projeto",
        "Apresentação Parcial",
        "Apresentação Final",
        "Reuniões Presenciais Obrigatórias",
        "Liderança nas reuniões de acompanhamento",
    ]

    permissoes_aluno = [
        "Reuniões de orientação técnica",
        "Reuniões com o cliente",
    ]

    if user_role == "adm":
        if tipo_encontro_descricao not in permissoes_adm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Admins não podem registrar frequência para o tipo de encontro: '{tipo_encontro_descricao}'"
            )
    elif user_role == "aluno":
        if tipo_encontro_descricao not in permissoes_aluno:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Alunos não podem registrar frequência para o tipo de encontro: '{tipo_encontro_descricao}'"
            )

        # Verifica se o usuário que está fazendo a requisição é membro da equipe do projeto
        is_member = db.query(models.Membro_Equipe).join(
            models.Equipe_Projeto, models.Membro_Equipe.id_equipe == models.Equipe_Projeto.id_equipe
        ).filter(
            models.Equipe_Projeto.id_projeto == encontro.id_projeto,
            models.Membro_Equipe.id_usuario == current_user.get("user_id")
        ).first()

        if not is_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Você não é membro da equipe deste projeto."
            )
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Função de usuário desconhecida ou sem permissão.")

    # Validação adicional: garante que a frequência está sendo registrada para um membro do projeto
    target_user_is_member = db.query(models.Membro_Equipe).join(
        models.Equipe_Projeto, models.Membro_Equipe.id_equipe == models.Equipe_Projeto.id_equipe
    ).filter(
        models.Equipe_Projeto.id_projeto == encontro.id_projeto,
        models.Membro_Equipe.id_usuario == frequencia.id_usuario
    ).first()

    if not target_user_is_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"O usuário com ID {frequencia.id_usuario} não pertence à equipe deste projeto."
        )

    return repo.registrar_frequencia(frequencia)


@router.get("/frequencia/{encontro_id}", response_model=list[schemas.FrequenciaResponse])
def listar_frequencia(encontro_id: int, db: Session = Depends(get_db)):
    return RepositorioEncontro(db).listar_frequencia_por_encontro(encontro_id)
