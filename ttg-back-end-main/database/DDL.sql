drop database db_ttg;

create database db_ttg;

use db_ttg;

-- ================================
-- USUÁRIOS E PAPEIS
-- ================================
CREATE TABLE Usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) UNIQUE NOT NULL,
    telefone   VARCHAR(20),
    senha_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Aluno (
    id_usuario INT PRIMARY KEY,
    ra         VARCHAR(20) UNIQUE NOT NULL,
    curso      VARCHAR(100),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Tipo_Orientador (
    id_tipo_orientador INT AUTO_INCREMENT PRIMARY KEY,
    nome               VARCHAR(100) NOT NULL
);

CREATE TABLE Orientador (
    id_usuario         INT,
    id_tipo_orientador INT,
    departamento       VARCHAR(100),
    PRIMARY KEY (id_usuario, id_tipo_orientador),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_tipo_orientador) REFERENCES Tipo_Orientador(id_tipo_orientador)
);

CREATE TABLE Empresa (
    id_empresa INT AUTO_INCREMENT PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    cnpj       VARCHAR(20) UNIQUE NOT NULL,
    descricao  TEXT
);

CREATE TABLE Cliente_Representante (
    id_usuario INT,
    id_empresa INT,
    PRIMARY KEY (id_usuario, id_empresa),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_empresa) REFERENCES Empresa(id_empresa)
);

-- ================================
-- EQUIPES E PROJETOS
-- ================================
CREATE TABLE Equipe (
    id_equipe INT AUTO_INCREMENT PRIMARY KEY,
    nome      VARCHAR(100) NOT NULL
);

CREATE TABLE Projeto (
    id_projeto INT AUTO_INCREMENT PRIMARY KEY,
    nome       VARCHAR(100) NOT NULL,
    descricao  TEXT,
    data_ini   DATE,
    data_fim   DATE,
    status     ENUM('Ativo', 'Concluído', 'Cancelado') NOT NULL,
    id_cliente_representante INT NOT NULL,
    FOREIGN KEY (id_cliente_representante) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Feedback_Projeto_Aluno (
id_usuario INT,
id_projeto INT,
feedback   TINYINT,
PRIMARY KEY (id_usuario, id_projeto),
FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario) ON DELETE CASCADE,
FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto) ON DELETE CASCADE,
CONSTRAINT chk_feedback CHECK (feedback >= 0 AND feedback <= 5)
);

CREATE TABLE Membro_Equipe (
    id_equipe  INT,
    id_usuario INT,
    PRIMARY KEY (id_equipe, id_usuario),
    FOREIGN KEY (id_equipe) REFERENCES Equipe(id_equipe),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Equipe_Projeto (
    id_equipe  INT,
    id_projeto INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    fase       CHAR(1), -- Fase '1' ou Fase '2'
    PRIMARY KEY (id_equipe, id_projeto, semestre),
    FOREIGN KEY (id_equipe) REFERENCES Equipe(id_equipe),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto)
);

CREATE TABLE Lideranca (
    id_projeto INT,
    id_usuario INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    PRIMARY KEY (id_projeto, id_usuario, semestre),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Orientador_Projeto (
    id_projeto        INT,
    id_usuario        INT,
    id_tipo_orientador INT,
    PRIMARY KEY (id_projeto, id_usuario, id_tipo_orientador),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_tipo_orientador) REFERENCES Tipo_Orientador(id_tipo_orientador)
);

-- ================================
-- ENCONTROS E FREQUÊNCIA
-- ================================
CREATE TABLE Tipo_Encontro (
    id_tipo_encontro INT AUTO_INCREMENT PRIMARY KEY,
    descricao        VARCHAR(100) NOT NULL,
    exige_tempo      BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE Encontro (
    id_encontro      INT AUTO_INCREMENT PRIMARY KEY,
    `data`           DATE NOT NULL,
    minutos_reuniao  INT,
    id_projeto       INT NOT NULL,
    id_tipo_encontro INT NOT NULL,
    anotacoes        TEXT,
    id_lider         INT,
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_tipo_encontro) REFERENCES Tipo_Encontro(id_tipo_encontro),
    FOREIGN KEY (id_lider) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Frequencia (
    id_usuario  INT,
    id_encontro INT,
    presente    BOOLEAN NOT NULL,
    PRIMARY KEY (id_usuario, id_encontro),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_encontro) REFERENCES Encontro(id_encontro)
);

-- ================================
-- ENTREGAS E ARQUIVOS
-- ================================
CREATE TABLE Projeto_Entrega (
    id_entrega   INT AUTO_INCREMENT PRIMARY KEY,
    id_projeto   INT NOT NULL,
    id_equipe    INT NOT NULL,
    caminho_base VARCHAR(255) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_equipe) REFERENCES Equipe(id_equipe)
);

CREATE TABLE Arquivo (
    id_arquivo       INT AUTO_INCREMENT PRIMARY KEY,
    nome_arquivo     VARCHAR(255) NOT NULL,
    caminho_relativo VARCHAR(255) NOT NULL,
    tamanho_bytes    BIGINT,
    data_upload      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_entrega       INT NOT NULL,
    id_usuario       INT NOT NULL,
    FOREIGN KEY (id_entrega) REFERENCES Projeto_Entrega(id_entrega),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
);

CREATE TABLE Arquivo_Log (
    id_log           INT AUTO_INCREMENT PRIMARY KEY,
    id_arquivo       INT NULL,
    id_entrega       INT NOT NULL,
    id_usuario       INT NOT NULL,
    operacao         ENUM('UPLOAD', 'DELETE', 'RENAME') NOT NULL,
    nome_arquivo     VARCHAR(255),
    caminho_relativo VARCHAR(255),
    data_operacao    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_arquivo) REFERENCES Arquivo(id_arquivo) ON DELETE SET NULL,
    FOREIGN KEY (id_entrega) REFERENCES Projeto_Entrega(id_entrega),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario)
);

-- ================================
-- NOTAS
-- ================================
CREATE TABLE Nota_Individual_F1 (
    id_usuario INT,
    id_projeto INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    MIF_F1      DECIMAL(5,2),
    NEP_F1     DECIMAL(5,2),
    CDI_F1     DECIMAL(5,2),
    CIP_F1     DECIMAL(5,2),
    CIP_F1_MAX DECIMAL(5,2),
    OETI_F1    DECIMAL(5,2),
    OGPI_F1    DECIMAL(5,2),
    AAI_F1     DECIMAL(5,2),
    ACI_F1     DECIMAL(5,2),
    PRIMARY KEY (id_usuario, id_projeto, semestre),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto)
);

CREATE TABLE Nota_Individual_F2 (
    id_usuario INT,
    id_projeto INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    MIF_F2      DECIMAL(5,2),
    NFEP     DECIMAL(5,2),
    CDIF     DECIMAL(5,2),
    CIP_F2     DECIMAL(5,2),
    CIP_F2_MAX DECIMAL(5,2),
    OETI_F2    DECIMAL(5,2),
    OGPI_F2    DECIMAL(5,2),
    AAI_F2     DECIMAL(5,2),
    ACI_F2     DECIMAL(5,2),
    PRIMARY KEY (id_usuario, id_projeto, semestre),
    FOREIGN KEY (id_usuario) REFERENCES Usuario(id_usuario),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto)
);

CREATE TABLE Nota_Equipe_F1 (
    id_projeto INT,
    id_equipe  INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    APP           DECIMAL(5,2),
    OET_F1        DECIMAL(5,2),
    OGP_F1        DECIMAL(5,2),
    A360_F1       DECIMAL(5,2),
    NEP_F1        DECIMAL(5,2),
    PM_Canvas     DECIMAL(5,2),
    Plano_Projeto DECIMAL(5,2),
    Cronograma    DECIMAL(5,2),
    EP_F1         DECIMAL(5,2),
    PRIMARY KEY (id_projeto, id_equipe, semestre),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_equipe) REFERENCES Equipe(id_equipe)
);

CREATE TABLE Nota_Equipe_F2 (
    id_projeto INT,
    id_equipe  INT,
    semestre   INT, -- exemplo: 20211, 20212, 20221, 20222
    NEP_F1     DECIMAL(5,2),
    OET_F2     DECIMAL(5,2),
    OGP_F2     DECIMAL(5,2),
    A360_F2    DECIMAL(5,2),
    ED         DECIMAL(5,2),
    SD         DECIMAL(5,2),
    APF        DECIMAL(5,2),
    NFEP       DECIMAL(5,2),
    EP_F2      DECIMAL(5,2),
    Resumo_Executivo              DECIMAL(5,2),
    Caderno_de_Entregas_Final     DECIMAL(5,2),
    PRIMARY KEY (id_projeto, id_equipe, semestre),
    FOREIGN KEY (id_projeto) REFERENCES Projeto(id_projeto),
    FOREIGN KEY (id_equipe) REFERENCES Equipe(id_equipe)
);
