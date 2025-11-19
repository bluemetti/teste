from sqlalchemy.orm import Session
from app.schemas import schemas
from app.infra.sqlalchemy.models import models
from app.utils.security import gerar_senha, hash_senha
from app.utils.email_handler import send_email
import asyncio

class RepositorioAluno():
    
    def __init__(self, db: Session):
        self.db = db    
    
    def criar(self, aluno: schemas.AlunoCreate):
        senha_gerada = gerar_senha(8)
        senha_hash = hash_senha(senha_gerada)
        db_usuario = models.Usuario(
            nome=aluno.nome,
            email=aluno.email,
            telefone=aluno.telefone,
            senha_hash=senha_hash
        )
        
        self.db.add(db_usuario)
        self.db.commit()
        self.db.refresh(db_usuario)

        db_aluno = models.Aluno(
            id_usuario=db_usuario.id_usuario,
            ra=aluno.ra,
            curso=aluno.curso
        )
        
        self.db.add(db_aluno)
        self.db.commit()
        self.db.refresh(db_aluno)
        
        # --- LÓGICA DE ENVIO DE E-MAIL ---
        try:
            subject = "Boas-vindas ao Sistema TTG!"
            body = f"""
            <p>Olá, {aluno.nome}!</p>
            <p>Seu cadastro em nosso sistema foi realizado com sucesso.</p>
            <p>Use as credenciais abaixo para fazer o login:</p>
            <ul>
                <li><strong>E-mail:</strong> {aluno.email}</li>
                <li><strong>Senha Temporária:</strong> {senha_gerada}</li>
            </ul>
            <br>
            <p>Atenciosamente,</p>
            <p>Equipe de Desenvolvimento</p>
            """
            asyncio.run(send_email(aluno.email, subject, body))
        except Exception as e:
            print(f"Falha ao enviar e-mail de boas-vindas para {aluno.email}. Erro: {e}")

        print(f"Senha gerada para {db_usuario.email}: {senha_gerada}")
        
        return self.obter(db_aluno.id_usuario)
    
    def listar(self):
        alunos = self.db.query(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Aluno.ra,
            models.Aluno.curso
        ).join(models.Aluno, models.Usuario.id_usuario == models.Aluno.id_usuario).all()
        
        return alunos
    
    def obter(self, aluno_id: int):
        aluno = self.db.query(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Aluno.ra,
            models.Aluno.curso
        ).join(models.Aluno, models.Usuario.id_usuario == models.Aluno.id_usuario)\
         .filter(models.Usuario.id_usuario == aluno_id)\
         .first()
        
        return aluno

    def editar(self, aluno_id: int, aluno: schemas.AlunoUpdate):
        usuario_data = {
            "nome": aluno.nome,
            "email": aluno.email,
            "telefone": aluno.telefone
        }
        update_user_dict = {k: v for k, v in usuario_data.items() if v is not None}
        
        if update_user_dict:
            self.db.query(models.Usuario)\
                .filter(models.Usuario.id_usuario == aluno_id)\
                .update(update_user_dict)

        aluno_data = {
            "ra": aluno.ra,
            "curso": aluno.curso
        }
        update_aluno_dict = {k: v for k, v in aluno_data.items() if v is not None}

        if update_aluno_dict:
            self.db.query(models.Aluno)\
                .filter(models.Aluno.id_usuario == aluno_id)\
                .update(update_aluno_dict)

        self.db.commit()
        return self.obter(aluno_id)
    
    def remover(self, aluno_id: int):
        aluno = self.db.query(models.Aluno).filter(models.Aluno.id_usuario == aluno_id).first()
        if not aluno:
            return False
        
        usuario = self.db.query(models.Usuario).filter(models.Usuario.id_usuario == aluno_id).first()
        
        if usuario:
            self.db.delete(usuario)
            
        self.db.commit()
        return True

    def dar_feedback(self, aluno_id: int, feedback_data: schemas.FeedbackCreate):
        # Verifica se já existe um feedback para este aluno e projeto
        db_feedback = self.db.query(models.Feedback_Projeto_Aluno).filter(
            models.Feedback_Projeto_Aluno.id_usuario == aluno_id,
            models.Feedback_Projeto_Aluno.id_projeto == feedback_data.id_projeto
        ).first()

        if db_feedback:
            # Se existe, atualiza
            db_feedback.feedback = feedback_data.feedback
        else:
            # Se não existe, cria um novo
            db_feedback = models.Feedback_Projeto_Aluno(
                id_usuario=aluno_id,
                id_projeto=feedback_data.id_projeto,
                feedback=feedback_data.feedback
            )
            self.db.add(db_feedback)
        
        self.db.commit()
        self.db.refresh(db_feedback)
        return db_feedback

    def listar_feedbacks_por_projeto(self, projeto_id: int, semestre: int):
        """Lista todos os feedbacks de um projeto para um semestre específico."""
        feedbacks = self.db.query(
            models.Feedback_Projeto_Aluno
        ).join(
            models.Membro_Equipe,
            models.Feedback_Projeto_Aluno.id_usuario == models.Membro_Equipe.id_usuario
        ).join(
            models.Equipe_Projeto,
            models.Membro_Equipe.id_equipe == models.Equipe_Projeto.id_equipe
        ).filter(
            models.Feedback_Projeto_Aluno.id_projeto == projeto_id,
            models.Equipe_Projeto.id_projeto == projeto_id,
            models.Equipe_Projeto.semestre == semestre
        ).distinct().all()
        return feedbacks
