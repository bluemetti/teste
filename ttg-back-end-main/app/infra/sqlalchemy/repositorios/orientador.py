from sqlalchemy.orm import Session
from app.schemas import schemas
from app.infra.sqlalchemy.models import models
from app.utils.security import gerar_senha, hash_senha
from app.utils.email_handler import send_email
import asyncio

class RepositorioOrientador():

    def __init__(self, db: Session):
        self.db = db

    def criar(self, orientador: schemas.OrientadorCreate):
        senha_gerada = gerar_senha(8)
        senha_hash = hash_senha(senha_gerada)

        db_usuario = models.Usuario(
            nome=orientador.nome,
            email=orientador.email,
            telefone=orientador.telefone,
            senha_hash=senha_hash
        )
        self.db.add(db_usuario)
        self.db.commit()
        self.db.refresh(db_usuario)

        for tipo_id in orientador.id_tipo_orientador:
            db_orientador = models.Orientador(
                id_usuario=db_usuario.id_usuario,
                id_tipo_orientador=tipo_id,
                departamento=orientador.departamento
            )
            self.db.add(db_orientador)
        
        self.db.commit()

        # --- LÓGICA DE ENVIO DE E-MAIL ---
        try:
            subject = "Credenciais de Acesso - Sistema TTG"
            body = f"""
            <p>Olá, {orientador.nome}!</p>
            <p>Você foi cadastrado como orientador em nosso sistema.</p>
            <p>Use as credenciais abaixo para fazer o login:</p>
            <ul>
                <li><strong>E-mail:</strong> {orientador.email}</li>
                <li><strong>Senha Temporária:</strong> {senha_gerada}</li>
            </ul>
            <p>Atenciosamente,</p>
            <p>Equipe de Desenvolvimento</p>
            """
            asyncio.run(send_email(orientador.email, subject, body))
        except Exception as e:
            print(f"Falha ao enviar e-mail de boas-vindas para {orientador.email}. Erro: {e}")
        # --- FIM DA LÓGICA DE E-MAIL ---

        print(f"Senha gerada para {db_usuario.email}: {senha_gerada}")

        return self.obter(db_usuario.id_usuario)

    def listar(self):
        orientadores_base = self.db.query(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Orientador.departamento,
        ).join(models.Usuario, models.Orientador.id_usuario == models.Usuario.id_usuario)\
         .group_by(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Orientador.departamento,
         ).all()

        results = []
        for orientador in orientadores_base:
            tipos_query = self.db.query(
                models.Tipo_Orientador.id_tipo_orientador,
                models.Tipo_Orientador.nome
            ).join(
                models.Orientador, models.Tipo_Orientador.id_tipo_orientador == models.Orientador.id_tipo_orientador
            ).filter(models.Orientador.id_usuario == orientador.id_usuario).all()
            
            results.append({
                "id_usuario": orientador.id_usuario,
                "nome": orientador.nome,
                "email": orientador.email,
                "telefone": orientador.telefone,
                "departamento": orientador.departamento,
                "id_tipo_orientador": [tipo[0] for tipo in tipos_query],
                "tipo_orientador": [tipo[1] for tipo in tipos_query]
            })
        return results


    def obter(self, orientador_id: int):
        orientador = self.db.query(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Orientador.departamento
        ).join(models.Usuario, models.Orientador.id_usuario == models.Usuario.id_usuario)\
         .filter(models.Usuario.id_usuario == orientador_id)\
         .first()

        if not orientador:
            return None

        tipos_query = self.db.query(
            models.Tipo_Orientador.id_tipo_orientador,
            models.Tipo_Orientador.nome
        ).join(
            models.Orientador, models.Tipo_Orientador.id_tipo_orientador == models.Orientador.id_tipo_orientador
        ).filter(models.Orientador.id_usuario == orientador_id).all()

        return {
            "id_usuario": orientador.id_usuario,
            "nome": orientador.nome,
            "email": orientador.email,
            "telefone": orientador.telefone,
            "departamento": orientador.departamento,
            "id_tipo_orientador": [tipo[0] for tipo in tipos_query],
            "tipo_orientador": [tipo[1] for tipo in tipos_query]
        }

    def editar(self, orientador_id: int, orientador: schemas.OrientadorUpdate):
        update_data = orientador.model_dump(exclude_unset=True)

        user_update_data = {}
        if 'nome' in update_data:
            user_update_data['nome'] = update_data['nome']
        if 'email' in update_data:
            user_update_data['email'] = update_data['email']
        if 'telefone' in update_data:
            user_update_data['telefone'] = update_data['telefone']
        
        if user_update_data:
            self.db.query(models.Usuario)\
                .filter(models.Usuario.id_usuario == orientador_id)\
                .update(user_update_data)

        orientador_records = self.db.query(models.Orientador).filter(models.Orientador.id_usuario == orientador_id).all()
        current_department = orientador_records[0].departamento if orientador_records else None

        if 'departamento' in update_data:
            for record in orientador_records:
                record.departamento = update_data['departamento']
            current_department = update_data['departamento']

        if 'id_tipo_orientador' in update_data and update_data['id_tipo_orientador'] is not None:
            for record in orientador_records:
                self.db.delete(record)
            
            for tipo_id in update_data['id_tipo_orientador']:
                db_orientador = models.Orientador(
                    id_usuario=orientador_id,
                    id_tipo_orientador=tipo_id,
                    departamento=current_department
                )
                self.db.add(db_orientador)

        self.db.commit()
            
        return self.obter(orientador_id)

    def remover(self, orientador_id: int):
        """Remove um Usuário e, por cascata, o Orientador associado."""
        
        usuario = self.db.query(models.Usuario).filter(models.Usuario.id_usuario == orientador_id).first()

        if not usuario:
            return False
        
        self.db.delete(usuario)
        self.db.commit()
        
        return True