from sqlalchemy.orm import Session, joinedload
from app.schemas import schemas
from app.infra.sqlalchemy.models import models

class RepositorioEncontro():

    def __init__(self, db: Session):
        self.db = db

    def criar_encontro(self, encontro: schemas.EncontroCreate):
        db_encontro = models.Encontro(**encontro.model_dump())
        self.db.add(db_encontro)
        self.db.commit()
        self.db.refresh(db_encontro)
        return db_encontro

    def listar_encontros_por_projeto(self, projeto_id: int):
        return self.db.query(models.Encontro).filter(models.Encontro.id_projeto == projeto_id).all()

    def obter_encontro(self, encontro_id: int):
        return self.db.query(models.Encontro).options(joinedload(models.Encontro.tipo_encontro)).filter(models.Encontro.id_encontro == encontro_id).first()

    def editar_encontro(self, encontro_id: int, encontro: schemas.EncontroUpdate):
        update_data = encontro.model_dump(exclude_unset=True)
        if update_data:
            self.db.query(models.Encontro).filter(
                models.Encontro.id_encontro == encontro_id).update(update_data)
            self.db.commit()
        return self.obter_encontro(encontro_id)

    def remover_encontro(self, encontro_id: int):
        encontro = self.obter_encontro(encontro_id)
        if encontro:
            self.db.delete(encontro)
            self.db.commit()
            return True
        return False

    def registrar_frequencia(self, frequencia: schemas.FrequenciaCreate):
        db_frequencia = models.Frequencia(**frequencia.model_dump())
        self.db.add(db_frequencia)
        self.db.commit()
        self.db.refresh(db_frequencia)
        return db_frequencia

    def listar_frequencia_por_encontro(self, encontro_id: int):
        return self.db.query(models.Frequencia).filter(models.Frequencia.id_encontro == encontro_id).all()
        
    def listar_tipos_encontro(self):
        return self.db.query(models.Tipo_Encontro).all()