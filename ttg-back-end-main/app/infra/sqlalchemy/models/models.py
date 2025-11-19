from sqlalchemy import Column, Integer, String, ForeignKey, Enum, Date, TEXT, CHAR, DECIMAL, Boolean
from sqlalchemy.orm import relationship
from app.infra.sqlalchemy.config.database import Base

class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    telefone = Column(String(20))
    senha_hash = Column(String(255), nullable=False)
    
    aluno = relationship("Aluno", back_populates="usuario", uselist=False, cascade="all, delete-orphan")
    cliente_representantes = relationship("Cliente_Representante", back_populates="usuario", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback_Projeto_Aluno", back_populates="usuario", cascade="all, delete-orphan")
    orientadores = relationship("Orientador", back_populates="usuario", cascade="all, delete-orphan")


class Empresa(Base):
    __tablename__ = "empresa"
    
    id_empresa = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    cnpj = Column(String(255), nullable=False)
    descricao = Column(String(455), nullable=False)

    clientes_representantes = relationship("Cliente_Representante", back_populates="empresa", cascade="all, delete-orphan")

class Aluno(Base):
    __tablename__ = "aluno"

    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario'), primary_key=True)
    ra = Column(String(20), unique=True, nullable=False)
    curso = Column(String(100))
    
    usuario = relationship("Usuario", back_populates="aluno")

class Projeto(Base):
    __tablename__ = "projeto"

    id_projeto = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(TEXT)
    data_ini = Column(Date)
    data_fim = Column(Date)
    status = Column(Enum('Ativo', 'Concluído', 'Cancelado'), nullable=False)
    id_cliente_representante = Column(Integer, ForeignKey("usuario.id_usuario"))
    
    feedbacks = relationship("Feedback_Projeto_Aluno", back_populates="projeto", cascade="all, delete-orphan")

class Feedback_Projeto_Aluno(Base):
    __tablename__ = "feedback_projeto_aluno"

    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)
    id_projeto = Column(Integer, ForeignKey("projeto.id_projeto"), primary_key=True)
    feedback = Column(Integer) # TINYINT é mapeado para Integer no SQLAlchemy

    usuario = relationship("Usuario", back_populates="feedbacks")
    projeto = relationship("Projeto", back_populates="feedbacks")


class Cliente_Representante(Base):
    __tablename__ = "cliente_representante"

    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)
    id_empresa = Column(Integer, ForeignKey("empresa.id_empresa"), primary_key=True)

    usuario = relationship("Usuario", back_populates="cliente_representantes")
    empresa = relationship("Empresa", back_populates="clientes_representantes")

class Tipo_Orientador(Base):
    __tablename__ = "tipo_orientador"

    id_tipo_orientador = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)

    orientadores = relationship("Orientador", back_populates="tipo_orientador")

class Orientador(Base):
    __tablename__ = "orientador"

    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)
    id_tipo_orientador = Column(Integer, ForeignKey("tipo_orientador.id_tipo_orientador"), primary_key=True)
    departamento = Column(String(100))

    usuario = relationship("Usuario", back_populates="orientadores")
    tipo_orientador = relationship("Tipo_Orientador", back_populates="orientadores")

class Equipe(Base):
    __tablename__ = "equipe"

    id_equipe = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)

class Membro_Equipe(Base):
    __tablename__ = "membro_equipe"

    id_equipe = Column(Integer, ForeignKey("equipe.id_equipe"), primary_key=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)

class Equipe_Projeto(Base):
    __tablename__ = "equipe_projeto"

    id_equipe = Column(Integer, ForeignKey("equipe.id_equipe"), primary_key=True)
    id_projeto = Column(Integer, ForeignKey("projeto.id_projeto"), primary_key=True)
    semestre = Column(Integer, primary_key=True)
    fase = Column(CHAR(1))

class Lideranca(Base):
    __tablename__ = "lideranca"

    id_projeto = Column(Integer, ForeignKey("projeto.id_projeto"), primary_key=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)
    semestre = Column(Integer, primary_key=True)

class Orientador_Projeto(Base):
    __tablename__ = "orientador_projeto"

    id_projeto = Column(Integer, ForeignKey("projeto.id_projeto"), primary_key=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), primary_key=True)
    id_tipo_orientador = Column(Integer, ForeignKey("tipo_orientador.id_tipo_orientador"), primary_key=True)

class Nota_Individual_F1(Base):
    __tablename__ = 'nota_individual_f1'
    
    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario'), primary_key=True)
    id_projeto = Column(Integer, ForeignKey('projeto.id_projeto'), primary_key=True)
    semestre = Column(Integer, primary_key=True)
    MIF_F1 = Column(DECIMAL(5, 2))
    NEP_F1 = Column(DECIMAL(5, 2))
    CDI_F1 = Column(DECIMAL(5, 2))
    CIP_F1 = Column(DECIMAL(5, 2))
    CIP_F1_MAX = Column(DECIMAL(5, 2))
    OETI_F1 = Column(DECIMAL(5, 2))
    OGPI_F1 = Column(DECIMAL(5, 2))
    AAI_F1 = Column(DECIMAL(5, 2))
    ACI_F1 = Column(DECIMAL(5, 2))
    
    usuario = relationship("Usuario")
    projeto = relationship("Projeto")

class Nota_Individual_F2(Base):
    __tablename__ = 'nota_individual_f2'
    
    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario'), primary_key=True)
    id_projeto = Column(Integer, ForeignKey('projeto.id_projeto'), primary_key=True)
    semestre = Column(Integer, primary_key=True)
    MIF_F2 = Column(DECIMAL(5, 2))
    NFEP = Column(DECIMAL(5, 2))
    CDIF = Column(DECIMAL(5, 2))
    CIP_F2 = Column(DECIMAL(5, 2))
    CIP_F2_MAX = Column(DECIMAL(5, 2))
    OETI_F2 = Column(DECIMAL(5, 2))
    OGPI_F2 = Column(DECIMAL(5, 2))
    AAI_F2 = Column(DECIMAL(5, 2))
    ACI_F2 = Column(DECIMAL(5, 2))
    
    usuario = relationship("Usuario")
    projeto = relationship("Projeto")

class Nota_Equipe_F1(Base):
    __tablename__ = 'nota_equipe_f1'
    
    id_projeto = Column(Integer, ForeignKey('projeto.id_projeto'), primary_key=True)
    id_equipe = Column(Integer, ForeignKey('equipe.id_equipe'), primary_key=True)
    semestre = Column(Integer, primary_key=True)
    APP = Column(DECIMAL(5, 2))
    OET_F1 = Column(DECIMAL(5, 2))
    OGP_F1 = Column(DECIMAL(5, 2))
    A360_F1 = Column(DECIMAL(5, 2))
    NEP_F1 = Column(DECIMAL(5, 2))
    PM_Canvas = Column(DECIMAL(5, 2))
    Plano_Projeto = Column(DECIMAL(5, 2))
    Cronograma = Column(DECIMAL(5, 2))
    EP_F1 = Column(DECIMAL(5, 2))
    
    equipe = relationship("Equipe")
    projeto = relationship("Projeto")

class Nota_Equipe_F2(Base):
    __tablename__ = 'nota_equipe_f2'
    
    id_projeto = Column(Integer, ForeignKey('projeto.id_projeto'), primary_key=True)
    id_equipe = Column(Integer, ForeignKey('equipe.id_equipe'), primary_key=True)
    semestre = Column(Integer, primary_key=True)
    NEP_F1 = Column(DECIMAL(5, 2))
    OET_F2 = Column(DECIMAL(5, 2))
    OGP_F2 = Column(DECIMAL(5, 2))
    A360_F2 = Column(DECIMAL(5, 2))
    ED = Column(DECIMAL(5, 2))
    SD = Column(DECIMAL(5, 2))
    APF = Column(DECIMAL(5, 2))
    NFEP = Column(DECIMAL(5, 2))
    EP_F2 = Column(DECIMAL(5, 2))
    Resumo_Executivo = Column(DECIMAL(5, 2))
    Caderno_de_Entregas_Final = Column(DECIMAL(5, 2))
    
    equipe = relationship("Equipe")
    projeto = relationship("Projeto")

class Tipo_Encontro(Base):
    __tablename__ = 'tipo_encontro'

    id_tipo_encontro = Column(Integer, primary_key=True, index=True)
    descricao = Column(String(100), nullable=False)
    exige_tempo = Column(Boolean, nullable=False, default=False)

class Encontro(Base):
    __tablename__ = 'encontro'

    id_encontro = Column(Integer, primary_key=True, index=True)
    data = Column(Date, nullable=False)
    minutos_reuniao = Column(Integer)
    id_projeto = Column(Integer, ForeignKey('projeto.id_projeto'), nullable=False)
    id_tipo_encontro = Column(Integer, ForeignKey('tipo_encontro.id_tipo_encontro'), nullable=False)
    anotacoes = Column(TEXT)
    id_lider = Column(Integer, ForeignKey('usuario.id_usuario'))

    projeto = relationship("Projeto")
    tipo_encontro = relationship("Tipo_Encontro")
    lider = relationship("Usuario")

class Frequencia(Base):
    __tablename__ = 'frequencia'

    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario'), primary_key=True)
    id_encontro = Column(Integer, ForeignKey('encontro.id_encontro'), primary_key=True)
    presente = Column(Boolean, nullable=False)

    usuario = relationship("Usuario")
    encontro = relationship("Encontro")