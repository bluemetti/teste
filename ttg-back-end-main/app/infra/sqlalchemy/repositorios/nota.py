from sqlalchemy.orm import Session
from app.schemas import schemas
from app.infra.sqlalchemy.models import models

class RepositorioNota():

    def __init__(self, db: Session):
        self.db = db

    # --- Métodos Upsert ---
    def upsert_nota_individual_f1(self, nota_data: dict):
        pk = {
            "id_usuario": nota_data.get("id_usuario"),
            "id_projeto": nota_data.get("id_projeto"),
            "semestre": nota_data.get("semestre")
        }
        db_nota = self.db.query(models.Nota_Individual_F1).filter_by(**pk).first()

        if db_nota:
            for key, value in nota_data.items():
                setattr(db_nota, key, value)
        else:
            db_nota = models.Nota_Individual_F1(**nota_data)
            self.db.add(db_nota)
        return db_nota

    def upsert_nota_individual_f2(self, nota_data: dict):
        pk = {
            "id_usuario": nota_data.get("id_usuario"),
            "id_projeto": nota_data.get("id_projeto"),
            "semestre": nota_data.get("semestre")
        }
        db_nota = self.db.query(models.Nota_Individual_F2).filter_by(**pk).first()

        if db_nota:
            for key, value in nota_data.items():
                setattr(db_nota, key, value)
        else:
            db_nota = models.Nota_Individual_F2(**nota_data)
            self.db.add(db_nota)
        return db_nota

    def upsert_nota_equipe_f1(self, nota_data: dict):
        pk = {
            "id_equipe": nota_data.get("id_equipe"),
            "id_projeto": nota_data.get("id_projeto"),
            "semestre": nota_data.get("semestre")
        }
        db_nota = self.db.query(models.Nota_Equipe_F1).filter_by(**pk).first()
        if db_nota:
            for key, value in nota_data.items():
                setattr(db_nota, key, value)
        else:
            db_nota = models.Nota_Equipe_F1(**nota_data)
            self.db.add(db_nota)
        return db_nota

    def upsert_nota_equipe_f2(self, nota_data: dict):
        pk = {
            "id_equipe": nota_data.get("id_equipe"),
            "id_projeto": nota_data.get("id_projeto"),
            "semestre": nota_data.get("semestre")
        }
        db_nota = self.db.query(models.Nota_Equipe_F2).filter_by(**pk).first()
        if db_nota:
            for key, value in nota_data.items():
                setattr(db_nota, key, value)
        else:
            db_nota = models.Nota_Equipe_F2(**nota_data)
            self.db.add(db_nota)
        return db_nota

    # --- Nota Individual F1 (CRUD) ---
    def criar_nota_individual_f1(self, nota: schemas.NotaIndividualF1Create):
        db_nota = models.Nota_Individual_F1(**nota.model_dump())
        self.db.add(db_nota)
        self.db.commit()
        self.db.refresh(db_nota)
        return db_nota

    def obter_nota_individual_f1(self, id_projeto: int, id_usuario: int, semestre: int):
        return self.db.query(models.Nota_Individual_F1).filter_by(id_projeto=id_projeto, id_usuario=id_usuario, semestre=semestre).first()

    def listar_notas_individuais_f1_por_aluno(self, id_aluno: int):
        return self.db.query(models.Nota_Individual_F1).filter(models.Nota_Individual_F1.id_usuario == id_aluno).all()

    def editar_nota_individual_f1(self, id_projeto: int, id_usuario: int, semestre: int, nota: schemas.NotaIndividualF1Create):
        update_data = nota.model_dump(exclude_unset=True)
        if update_data:
            self.db.query(models.Nota_Individual_F1).filter_by(
                id_projeto=id_projeto, id_usuario=id_usuario, semestre=semestre
            ).update(update_data)
            self.db.commit()
        return self.obter_nota_individual_f1(id_projeto, id_usuario, semestre)

    def remover_nota_individual_f1(self, id_projeto: int, id_usuario: int, semestre: int):
        nota = self.obter_nota_individual_f1(id_projeto, id_usuario, semestre)
        if nota:
            self.db.delete(nota)
            self.db.commit()
            return True
        return False

    # --- Nota Individual F2 (CRUD) ---
    def criar_nota_individual_f2(self, nota: schemas.NotaIndividualF2Create):
        db_nota = models.Nota_Individual_F2(**nota.model_dump())
        self.db.add(db_nota)
        self.db.commit()
        self.db.refresh(db_nota)
        return db_nota

    def obter_nota_individual_f2(self, id_projeto: int, id_usuario: int, semestre: int):
        return self.db.query(models.Nota_Individual_F2).filter_by(id_projeto=id_projeto, id_usuario=id_usuario, semestre=semestre).first()

    def listar_notas_individuais_f2_por_aluno(self, id_aluno: int):
        return self.db.query(models.Nota_Individual_F2).filter(models.Nota_Individual_F2.id_usuario == id_aluno).all()

    def editar_nota_individual_f2(self, id_projeto: int, id_usuario: int, semestre: int, nota: schemas.NotaIndividualF2Create):
        update_data = nota.model_dump(exclude_unset=True)
        if update_data:
            self.db.query(models.Nota_Individual_F2).filter_by(
                id_projeto=id_projeto, id_usuario=id_usuario, semestre=semestre
            ).update(update_data)
            self.db.commit()
        return self.obter_nota_individual_f2(id_projeto, id_usuario, semestre)

    def remover_nota_individual_f2(self, id_projeto: int, id_usuario: int, semestre: int):
        nota = self.obter_nota_individual_f2(id_projeto, id_usuario, semestre)
        if nota:
            self.db.delete(nota)
            self.db.commit()
            return True
        return False

    # --- Nota Equipe F1 (CRUD) ---
    def criar_nota_equipe_f1(self, nota: schemas.NotaEquipeF1Create):
        db_nota = models.Nota_Equipe_F1(**nota.model_dump())
        self.db.add(db_nota)
        self.db.commit()
        self.db.refresh(db_nota)
        return db_nota

    def obter_nota_equipe_f1(self, id_projeto: int, id_equipe: int, semestre: int):
        return self.db.query(models.Nota_Equipe_F1).filter_by(id_projeto=id_projeto, id_equipe=id_equipe, semestre=semestre).first()

    def editar_nota_equipe_f1(self, id_projeto: int, id_equipe: int, semestre: int, nota: schemas.NotaEquipeF1Create):
        update_data = nota.model_dump(exclude_unset=True)
        if update_data:
            self.db.query(models.Nota_Equipe_F1).filter_by(
                id_projeto=id_projeto, id_equipe=id_equipe, semestre=semestre
            ).update(update_data)
            self.db.commit()
        return self.obter_nota_equipe_f1(id_projeto, id_equipe, semestre)

    def remover_nota_equipe_f1(self, id_projeto: int, id_equipe: int, semestre: int):
        nota = self.obter_nota_equipe_f1(id_projeto, id_equipe, semestre)
        if nota:
            self.db.delete(nota)
            self.db.commit()
            return True
        return False

    # --- Nota Equipe F2 (CRUD) ---
    def criar_nota_equipe_f2(self, nota: schemas.NotaEquipeF2Create):
        db_nota = models.Nota_Equipe_F2(**nota.model_dump())
        self.db.add(db_nota)
        self.db.commit()
        self.db.refresh(db_nota)
        return db_nota

    def obter_nota_equipe_f2(self, id_projeto: int, id_equipe: int, semestre: int):
        return self.db.query(models.Nota_Equipe_F2).filter_by(id_projeto=id_projeto, id_equipe=id_equipe, semestre=semestre).first()

    def editar_nota_equipe_f2(self, id_projeto: int, id_equipe: int, semestre: int, nota: schemas.NotaEquipeF2Create):
        update_data = nota.model_dump(exclude_unset=True)
        if update_data:
            self.db.query(models.Nota_Equipe_F2).filter_by(
                id_projeto=id_projeto, id_equipe=id_equipe, semestre=semestre
            ).update(update_data)
            self.db.commit()
        return self.obter_nota_equipe_f2(id_projeto, id_equipe, semestre)

    def remover_nota_equipe_f2(self, id_projeto: int, id_equipe: int, semestre: int):
        nota = self.obter_nota_equipe_f2(id_projeto, id_equipe, semestre)
        if nota:
            self.db.delete(nota)
            self.db.commit()
            return True
        return False
