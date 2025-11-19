from sqlalchemy.orm import Session, aliased
from app.schemas import schemas
from app.infra.sqlalchemy.models import models
from sqlalchemy import select, func
from datetime import datetime

class RepositorioProjeto():
    
    def __init__(self, db: Session):
        self.db = db    
    
    def criar(self, projeto: schemas.ProjetoCreate):
        db_projeto = models.Projeto(
            nome=projeto.nome,
            descricao=projeto.descricao,
            data_ini=projeto.data_ini,
            data_fim=projeto.data_fim,
            status=projeto.status,
            id_cliente_representante=projeto.id_cliente_representante
        )
        
        self.db.add(db_projeto)
        self.db.commit()
        self.db.refresh(db_projeto)
        
        return db_projeto
    
    def listar(self):
        projetos = self.db.query(models.Projeto).all()
        return projetos
    
    def obter(self, projeto_id: int):
        return self.db.query(models.Projeto).filter(models.Projeto.id_projeto == projeto_id).first()
    
    def editar(self, projeto_id: int, projeto: schemas.ProjetoUpdate):
        update_data = projeto.model_dump(exclude_unset=True)
        
        if update_data:
            self.db.query(models.Projeto)\
                .filter(models.Projeto.id_projeto == projeto_id)\
                .update(update_data)
            self.db.commit()
            
        return self.obter(projeto_id)

    def remover(self, projeto_id: int):
        projeto = self.db.query(models.Projeto).filter(models.Projeto.id_projeto == projeto_id).first()
        if projeto:
            self.db.delete(projeto)
            self.db.commit()
            return True
        return False

    def listar_projetos_dashboard(self):
        """
        Lista todos os projetos com informações consolidadas para o dashboard.
        Busca dados do semestre ATUAL para Fase e Liderança.
        Busca Orientador Técnico (tipo_id=1) e Empresa.
        Inclui descrição, status e semestre inicial (formatado).
        """
        
        # 1. Calcula o semestre atual (YYYY1 ou YYYY2)
        now = datetime.now()
        year = now.year
        month = now.month
        semestre_atual = int(f"{year}{1 if 1 <= month <= 6 else 2}")

        # 2. Aliases para joins múltiplos na tabela Usuario
        OrientadorTecnico = aliased(models.Usuario)
        AlunoLider = aliased(models.Usuario)
        ClienteRepUsuario = aliased(models.Usuario)

        # 3. Subquery para buscar o Orientador Técnico (tipo_id = 1)
        sq_orientador = select(
            models.Orientador_Projeto.id_projeto,
            OrientadorTecnico.nome.label("orientador_tecnico")
        ).join(
            OrientadorTecnico, models.Orientador_Projeto.id_usuario == OrientadorTecnico.id_usuario
        ).filter(
            models.Orientador_Projeto.id_tipo_orientador == 1 
        ).distinct(models.Orientador_Projeto.id_projeto).subquery()

        # 4. Subquery para buscar o Aluno Líder do semestre atual
        sq_lider = select(
            models.Lideranca.id_projeto,
            AlunoLider.nome.label("aluno_lider")
        ).join(
            AlunoLider, models.Lideranca.id_usuario == AlunoLider.id_usuario
        ).filter(
            models.Lideranca.semestre == semestre_atual
        ).distinct(models.Lideranca.id_projeto).subquery()

        # 5. Subquery para buscar a Fase do semestre atual
        sq_fase = select(
            models.Equipe_Projeto.id_projeto,
            models.Equipe_Projeto.fase
        ).filter(
            models.Equipe_Projeto.semestre == semestre_atual
        ).distinct(models.Equipe_Projeto.id_projeto).subquery()

        # 6. Query Principal: Busca os dados brutos, incluindo data_ini
        query_results = self.db.query(
            models.Projeto.id_projeto,
            models.Projeto.nome.label("nome_projeto"),
            models.Projeto.descricao,
            models.Projeto.status,
            models.Projeto.data_ini,                   # <-- BUSCAR DATA_INI
            sq_fase.c.fase,
            models.Empresa.nome.label("empresa_demandante"),
            sq_orientador.c.orientador_tecnico,
            sq_lider.c.aluno_lider
        ).outerjoin( # Projeto -> Cliente (Usuário)
            ClienteRepUsuario, models.Projeto.id_cliente_representante == ClienteRepUsuario.id_usuario
        ).outerjoin( # Cliente (Usuário) -> Cliente_Representante (Relação)
            models.Cliente_Representante, ClienteRepUsuario.id_usuario == models.Cliente_Representante.id_usuario
        ).outerjoin( # Cliente_Representante (Relação) -> Empresa
            models.Empresa, models.Cliente_Representante.id_empresa == models.Empresa.id_empresa
        ).outerjoin( # Projeto -> SubQuery Orientador
            sq_orientador, models.Projeto.id_projeto == sq_orientador.c.id_projeto
        ).outerjoin( # Projeto -> SubQuery Líder
            sq_lider, models.Projeto.id_projeto == sq_lider.c.id_projeto
        ).outerjoin( # Projeto -> SubQuery Fase
            sq_fase, models.Projeto.id_projeto == sq_fase.c.id_projeto
        ).distinct(models.Projeto.id_projeto).all() # Garante um resultado por projeto

        # 7. Processa os resultados para formatar a data_ini
        response_list = []
        for row in query_results:
            semestre_inicial_str = None
            if row.data_ini:
                sem = 1 if 1 <= row.data_ini.month <= 6 else 2
                semestre_inicial_str = f"{row.data_ini.year}.{sem}"
            
            response_list.append({
                "id_projeto": row.id_projeto,
                "nome_projeto": row.nome_projeto,
                "descricao": row.descricao,
                "status": row.status,
                "fase": row.fase,
                "empresa_demandante": row.empresa_demandante,
                "orientador_tecnico": row.orientador_tecnico,
                "aluno_lider": row.aluno_lider,
                "semestre_inicial": semestre_inicial_str
            })

        return response_list
    

    def get_dashboard_details(self, projeto_id: int, semestre_atual: int):
        """
        Busca os detalhes de um projeto específico para o dashboard.
        """
        
        # 1. Aliases
        OrientadorTecnico = aliased(models.Usuario)
        ClienteRepUsuario = aliased(models.Usuario)

        # 2. Subquery para Orientador Técnico (tipo_id = 1)
        sq_orientador = select(
            OrientadorTecnico.nome
        ).join(
            models.Orientador_Projeto, 
            models.Orientador_Projeto.id_usuario == OrientadorTecnico.id_usuario
        ).filter(
            models.Orientador_Projeto.id_projeto == projeto_id,
            models.Orientador_Projeto.id_tipo_orientador == 1 # 1 = Técnico
        ).limit(1).scalar_subquery()

        # 3. Subquery para Fase (do semestre atual)
        sq_fase = select(
            models.Equipe_Projeto.fase
        ).filter(
            models.Equipe_Projeto.id_projeto == projeto_id,
            models.Equipe_Projeto.semestre == semestre_atual
        ).limit(1).scalar_subquery()

        # 4. Query Principal
        projeto = self.db.query(
            models.Projeto.id_projeto,
            models.Projeto.nome.label("nome_projeto"),
            models.Projeto.descricao,
            models.Projeto.status,
            models.Projeto.data_ini,
            models.Empresa.nome.label("empresa_demandante"),
            sq_orientador.label("orientador_tecnico"),
            sq_fase.label("fase")
        ).outerjoin( # Projeto -> Cliente (Usuário)
            ClienteRepUsuario, models.Projeto.id_cliente_representante == ClienteRepUsuario.id_usuario
        ).outerjoin( # Cliente (Usuário) -> Cliente_Representante (Relação)
            models.Cliente_Representante, ClienteRepUsuario.id_usuario == models.Cliente_Representante.id_usuario
        ).outerjoin( # Cliente_Representante (Relação) -> Empresa
            models.Empresa, models.Cliente_Representante.id_empresa == models.Empresa.id_empresa
        ).filter(models.Projeto.id_projeto == projeto_id).first()

        if not projeto:
            return None
        
        # Formata o semestre_inicial em Python
        semestre_inicial_str = None
        if projeto.data_ini:
            sem = 1 if 1 <= projeto.data_ini.month <= 6 else 2
            semestre_inicial_str = f"{projeto.data_ini.year}.{sem}"

        # Constrói o dicionário de resposta
        response_data = {
            "id_projeto": projeto.id_projeto,
            "nome_projeto": projeto.nome_projeto,
            "descricao": projeto.descricao,
            "status": projeto.status,
            "orientador_tecnico": projeto.orientador_tecnico,
            "empresa_demandante": projeto.empresa_demandante,
            "fase": projeto.fase,
            "semestre_inicial": semestre_inicial_str
        }
        
        return response_data

    
    def get_dashboard_team(self, projeto_id: int, semestre_atual: int):
        """
        Busca os membros da equipe de um projeto no semestre atual,
        incluindo detalhes do aluno, feedback e status de liderança.
        """

        # 1. Encontra o ID da equipe do projeto no semestre atual
        sq_equipe_id = select(models.Equipe_Projeto.id_equipe).filter(
            models.Equipe_Projeto.id_projeto == projeto_id,
            models.Equipe_Projeto.semestre == semestre_atual
        ).limit(1).scalar_subquery()

        equipe_id = self.db.scalar(select(sq_equipe_id))

        if not equipe_id:
            return []
        
        # 2. Busca os IDs dos líderes do projeto no semestre
        lideres_ids = self.db.scalars(
            select(models.Lideranca.id_usuario)
            .filter(
                models.Lideranca.id_projeto == projeto_id,
                models.Lideranca.semestre == semestre_atual
            )
        ).all()

        # 3. Subquery para o Feedback (o feedback é por projeto, não por semestre)
        sq_feedback = select(
            models.Feedback_Projeto_Aluno.feedback
        ).filter(
            models.Feedback_Projeto_Aluno.id_projeto == projeto_id,
            models.Feedback_Projeto_Aluno.id_usuario == models.Membro_Equipe.id_usuario
        ).limit(1).scalar_subquery()

        # 4. Query Principal para os membros
        membros_query = self.db.query(
            models.Usuario.id_usuario,
            models.Usuario.nome,
            models.Usuario.email,
            models.Usuario.telefone,
            models.Aluno.curso,
            sq_feedback.label("feedback")
        ).join(
            models.Membro_Equipe, models.Usuario.id_usuario == models.Membro_Equipe.id_usuario
        ).outerjoin( # outerjoin para caso um usuário não seja aluno (embora a regra de negócio pareça exigir)
            models.Aluno, models.Usuario.id_usuario == models.Aluno.id_usuario
        ).filter(
            models.Membro_Equipe.id_equipe == equipe_id
        ).all()
        
        # 5. Monta a resposta em Python para adicionar o 'is_lider'
        response_list = []
        for membro in membros_query:
            response_list.append({
                "id_usuario": membro.id_usuario,
                "nome": membro.nome,
                "email": membro.email,
                "telefone": membro.telefone,
                "curso": membro.curso,
                "feedback": membro.feedback,
                "is_lider": (membro.id_usuario in lideres_ids)
            })
        
        return response_list