-- =========================================================
-- DML COMPLETO (em ordem segura para FKs)
-- =========================================================

-- =========================================================
-- 1) Tipos de Orientador
-- =========================================================
INSERT INTO Tipo_Orientador (nome) VALUES
('Orientador de Execução Técnica'),   -- id=1
('Orientador de Gestão de Projeto');  -- id=2

-- =========================================================
-- 2) Usuários (10 Iniciais)
-- =========================================================
INSERT INTO Usuario (nome, email, telefone, senha_hash) VALUES
('Ana Silva',       'ana.silva@email.com',          '11999990001', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (1) Aluno 
('Bruno Costa',     'bruno.costa@email.com',        '11999990002', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (2) Aluno
('Carla Souza',     'carla.souza@email.com',        '11999990003', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (3) Aluno 
('Daniel Lima',     'daniel.lima@email.com',        '11999990004', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (4) Orientador
('Eduardo Alves',   'edu.alves@email.com',          '11999990005', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (5) Orientador 
('Fernanda Torres', 'fernanda.torres@email.com',    '11999990006', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (6) Orientador
('Gabriel Rocha',   'gabriel.rocha@email.com',      '11999990007', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (7) Cliente Representante 
('Helena Martins',  'helena.martins@email.com',     '11999990008', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (8) Cliente Representante
('Igor Ferreira',   'igor.ferreira@email.com',      '11999990009', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),           -- (9) Cliente Representante 
('Juliana Melo',    'juliana.melo@email.com',       '11999990010', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6');           -- (10) Cliente Representante

-- =========================================================
-- 3) Alunos
-- =========================================================
INSERT INTO Aluno (id_usuario, ra, curso) VALUES
(1, '2023001', 'Engenharia de Software'),
(2, '2023002', 'Engenharia de Produção'),
(3, '2023003', 'Ciência da Computação');

-- =========================================================
-- 4) Orientadores
-- =========================================================
INSERT INTO Orientador (id_usuario, id_tipo_orientador, departamento) VALUES
(4, 1, 'Departamento de Engenharia'),
(5, 2, 'Departamento de Administração'),
(6, 1, 'Departamento de Sistemas'),
(6, 2, 'Departamento de Sistemas');

-- =========================================================
-- 5) Empresas e Representantes
-- =========================================================
INSERT INTO Empresa (nome, cnpj, descricao) VALUES
('Empresa de Tecnologia Alpha', '12.345.678/0001-99', 'Desenvolvimento de software e soluções em TI'),
('Consultoria Beta',            '98.765.432/0001-11', 'Consultoria em gestão empresarial');

INSERT INTO Cliente_Representante (id_usuario, id_empresa) VALUES
(7, 1),
(8, 1),
(9, 2),
(10,2);

-- =========================================================
-- 6) Equipes e membros
-- =========================================================
INSERT INTO Equipe (nome) VALUES
('Equipe Alpha'),  -- id=1
('Equipe Beta'),   -- id=2
('Equipe Gamma');  -- id=3

INSERT INTO Membro_Equipe (id_equipe, id_usuario) VALUES
(1, 1), (1, 2), -- Equipe 1 (Apenas Alunos)
(2, 3),         -- Equipe 2 (Apenas Alunos)
(3, 2);         -- Equipe 3 (Apenas Alunos)

-- =========================================================
-- 7) Projetos
-- =========================================================
INSERT INTO Projeto (nome, descricao, data_ini, data_fim, status, id_cliente_representante) VALUES
('Sistema de Gestão Acadêmica', 'Gerenciar cursos e alunos', '2025-01-15', NULL, 'Ativo', 7),     -- id=1, Cliente: Gabriel Rocha
('Aplicativo de Saúde',         'App de monitoramento',      '2025-02-01', NULL, 'Ativo', 9),     -- id=2, Cliente: Igor Ferreira
('Plataforma E-commerce',       'Marketplace de empresas',   '2025-03-10', NULL, 'Ativo', 8);     -- id=3, Cliente: Helena Martins

-- =========================================================
-- 8) Feedbacks (NOVA SEÇÃO)
-- =========================================================
INSERT INTO Feedback_Projeto_Aluno (id_usuario, id_projeto, feedback) VALUES
(1, 1, 5), -- Ana Silva deu feedback 5 para o Projeto 1
(2, 1, 4), -- Bruno Costa deu feedback 4 para o Projeto 1
(3, 2, 3); -- Carla Souza deu feedback 3 para o Projeto 2

-- =========================================================
-- 9) Orientadores por Projeto
-- =========================================================
INSERT INTO Orientador_Projeto (id_projeto, id_usuario, id_tipo_orientador) VALUES
(1, 4, 1), (1, 5, 2),
(2, 6, 1), (2, 6, 2),
(3, 4, 1), (3, 5, 2);

-- =========================================================
-- 10) Equipe x Projeto por semestre (fase incluída)
-- =========================================================
INSERT INTO Equipe_Projeto (id_equipe, id_projeto, semestre, fase) VALUES
(1, 1, 20251, '1'),
(2, 2, 20251, '1'),
(3, 3, 20251, '1'),
(3, 1, 20252, '2'); -- handoff

-- =========================================================
-- 11) Liderança
-- =========================================================
INSERT INTO Lideranca (id_projeto, id_usuario, semestre) VALUES
(1, 1, 20251),
(1, 2, 20252),
(2, 3, 20251),
(3, 2, 20251);

-- =========================================================
-- 12) Tipos de Encontro
-- =========================================================
INSERT INTO Tipo_Encontro (descricao, exige_tempo) VALUES
('Encontro de Instrução Geral', FALSE),
('Reunião de Acompanhamento de Projeto', FALSE),
('Apresentação Parcial', FALSE),
('Apresentação Final', FALSE),
('Reuniões de orientação técnica', TRUE),
('Reuniões com o cliente', FALSE),
('Reuniões Presenciais Obrigatórias', FALSE),
('Liderança nas reuniões de acompanhamento', FALSE);

-- =========================================================
-- 13) Encontros
-- =========================================================
INSERT INTO Encontro (data, minutos_reuniao, id_projeto, id_tipo_encontro) VALUES
('2025-02-10', NULL, 1, 1),
('2025-02-15', 90,   1, 5),
('2025-02-12', NULL, 2, 2),
('2025-02-20', 120,  2, 5),
('2025-03-01', NULL, 3, 6);

-- =========================================================
-- 14) Frequência
-- =========================================================
INSERT INTO Frequencia (id_usuario, id_encontro, presente) VALUES
(1,1,TRUE),(2,1,TRUE),(7,1,TRUE),(4,1,TRUE),(5,1,TRUE),   -- Encontro 1
(1,2,TRUE),(2,2,TRUE),(4,2,TRUE),                         -- Encontro 2
(3,3,TRUE),(9,3,TRUE),(6,3,TRUE),                         -- Encontro 3
(3,4,TRUE),(9,4,TRUE),(6,4,TRUE),                         -- Encontro 4
(2,5,TRUE),(8,5,TRUE),(4,5,TRUE);                         -- Encontro 5

-- =========================================================
-- 15) Entregas e Arquivos
-- =========================================================
INSERT INTO Projeto_Entrega (id_projeto, id_equipe, caminho_base) VALUES
(1,1,'/srv/projetos/p1/equipe1-20251'),
(2,2,'/srv/projetos/p2/equipe2-20251'),
(3,3,'/srv/projetos/p3/equipe3-20251'),
(1,3,'/srv/projetos/p1/equipe3-20252');

INSERT INTO Arquivo (nome_arquivo, caminho_relativo, tamanho_bytes, id_entrega, id_usuario) VALUES
('README.md','docs/README.md',2048,1,1),
('cronograma.xlsx','pm/cronograma.xlsx',40960,1,2),
('apresentacao_parcial.pptx','apresentacoes/app_parcial.pptx',512000,2,3),
('especificacao.pdf','docs/especificacao.pdf',256000,3,2);

INSERT INTO Arquivo_Log (id_arquivo, id_entrega, id_usuario, operacao, nome_arquivo, caminho_relativo) VALUES
(1,1,1,'UPLOAD','README.md','docs/README.md'),
(2,1,2,'UPLOAD','cronograma.xlsx','pm/cronograma.xlsx'),
(2,1,2,'RENAME','cronograma_v2.xlsx','pm/cronograma_v2.xlsx'),
(2,1,2,'DELETE','cronograma_v2.xlsx','pm/cronograma_v2.xlsx'),
(3,2,3,'UPLOAD','apresentacao_parcial.pptx','apresentacoes/app_parcial.pptx'),
(4,3,2,'UPLOAD','especificacao.pdf','docs/especificacao.pdf');

-- =========================================================
-- 16) Notas Individuais
-- =========================================================
INSERT INTO Nota_Individual_F1 (id_usuario, id_projeto, semestre, MIF_F1, NEP_F1, CDI_F1, CIP_F1, CIP_F1_MAX, OETI_F1, OGPI_F1, AAI_F1, ACI_F1) VALUES
(1, 1, 20251, 8.7, 8.5, 8.8, 8.6, 9.0, 8.9, 8.7, 8.8, 8.5),
(2, 1, 20251, 8.3, 8.5, 8.1, 8.0, 9.0, 8.6, 8.4, 8.5, 8.2),
(3, 2, 20251, 9.0, 8.9, 9.1, 9.0, 9.2, 9.1, 9.0, 9.2, 9.0);

INSERT INTO Nota_Individual_F2 (id_usuario, id_projeto, semestre, MIF_F2, NFEP, CDIF, CIP_F2, CIP_F2_MAX, OETI_F2, OGPI_F2, AAI_F2, ACI_F2) VALUES
(2, 1, 20252, 8.9, 9.1, 8.8, 8.7, 9.3, 9.0, 8.9, 9.0, 8.8);

-- =========================================================
-- 17) Notas de Equipe F1
-- =========================================================
INSERT INTO Nota_Equipe_F1
(id_projeto,id_equipe,semestre,APP,OET_F1,OGP_F1,A360_F1,NEP_F1,PM_Canvas,Plano_Projeto,Cronograma,EP_F1)
VALUES
(1,1,20251,8.6,8.7,8.5,8.4,8.5,8.5,8.4,8.0,8.3),
(2,2,20251,9.1,9.2,9.0,8.9,8.9,9.0,8.8,8.9,8.7),
(3,3,20251,8.3,8.4,8.2,8.1,8.1,8.2,8.1,8.0,8.0);

-- =========================================================
-- 18) Notas de Equipe F2
-- =========================================================
INSERT INTO Nota_Equipe_F2
(id_projeto,id_equipe,semestre,NEP_F1,OET_F2,OGP_F2,A360_F2,ED,SD,APF,NFEP,EP_F2,Resumo_Executivo,Caderno_de_Entregas_Final)
VALUES
(1,3,20252,9.0,9.0,8.9,8.7,8.6,8.7,8.8,9.0,8.7,8.8,8.9);

-- ================== NOSSO CASO =======================================
-- =====================================================================
-- NOVO PROJETO: SENAI CIMATEC TTG | Gabriel de Araujo Claudino
-- =========================================================

-- 1. NOVOS USUÁRIOS (Alunos e Professores/Cliente)
INSERT INTO Usuario (nome, email, telefone, senha_hash) VALUES
-- ALUNOS (Serão membros da Equipe 4)
('Davi Mattos Blumetti', 'davi.blumetti@aln.senaicimatec.edu.br', '(71) 99945-6673',            '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (11) LIDER F1 
('Enzo Bacelar Conte Gebauer', 'enzo.gebauer@aln.senaicimatec.edu.br', '(71) 98116-2591',       '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (12) ALUNO F1
('Filipe Lorenzo Arraes Melo Alves', 'filipe.alves@aln.senaicimatec.edu.br', '(71) 99323-5659', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (13) ALUNO F1 e F2 
('Gabriel de Araujo Claudino', 'gabriel.claudino@aln.senaicimatec.edu.br', '(71) 99942-9987',   '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (14) LIDER F2
('Pedro Mariotti de Moura', 'pedro.moura@aln.senaicimatec.edu.br', '(71) 99964-2217',           '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (15) ALUNO F1 e F2 
('Henrique Barros', 'henrique.correia@aln.senaicimatec.edu.br', '(71) 98116-2591',              '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (16) ALUNO F2
-- PROFESSORES / ORIENTADORES / CLIENTE
('Prof. Edson Mota da Cruz', 'edson.mota@fieb.org.br', '(71) 99985-0569',                       '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (17) OET 
('Prof. Guilherme Oliveira de Souza', 'guilhermeos@fieb.org.br', '(71) 98810-3078',             '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (18) OGP e Cliente
('Prof. Michell Thompson Ferreira Santiago', 'michell.santiago@fieb.org.br', '(71) 99142-8900', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6');       -- (19) OGP

-- 2. DETALHE DOS ALUNOS
INSERT INTO Aluno (id_usuario, ra, curso) VALUES
(11, '2025004', 'Engenharia de Computação'),
(12, '2025005', 'Engenharia de Computação'),
(13, '2025006', 'Engenharia de Computação'),
(14, '2025007', 'Engenharia de Computação'),
(15, '2025008', 'Engenharia de Computação'),
(16, '2025009', 'Engenharia de Computação');

-- 3. DETALHE DOS ORIENTADORES
INSERT INTO Orientador (id_usuario, id_tipo_orientador, departamento) VALUES
(17, 1, 'Departamento de Sistemas'), -- Edson Mota (OET)
(18, 2, 'Departamento de Gestão'),   -- Guilherme Souza (OGP)
(19, 2, 'Departamento de Gestão');   -- Michell Santiago (OGP)

-- 4. NOVA EMPRESA E CLIENTE REPRESENTANTE
INSERT INTO Empresa (nome, cnpj, descricao) VALUES
('Universidade SENAI CIMATEC', '03.795.071/0001-16', 'Instituição de ensino e pesquisa tecnológica focada em inovação e desenvolvimento.');

INSERT INTO Cliente_Representante (id_usuario, id_empresa) VALUES
(18, 3); -- O cliente (Guilherme Souza, ID 18) representa a nova empresa (ID 3)

-- 5. NOVO PROJETO
INSERT INTO Projeto (nome, descricao, data_ini, data_fim, status, id_cliente_representante) VALUES
('SENAI CIMATEC TTG | Gabriel de Araujo Claudino',
'Projeto para a trilha tecnico gestor',
'2025-02-12',
'2025-12-10',
'Ativo',
18); -- ID do projeto será 4, Cliente: Prof. Guilherme Oliveira de Souza

-- 6. FEEDBACKS DO NOVO PROJETO
INSERT INTO Feedback_Projeto_Aluno (id_usuario, id_projeto, feedback) VALUES
(11, 4, 5),
(12, 4, 4),
(13, 4, 5),
(14, 4, 5),
(15, 4, 4),
(16, 4, 5);

-- 7. NOVA EQUIPE
INSERT INTO Equipe (nome) VALUES
('Equipe TTG 2025'); -- ID da equipe será 4

-- 8. MEMBROS DA EQUIPE
INSERT INTO Membro_Equipe (id_equipe, id_usuario) VALUES
(4, 11), (4, 12), (4, 13), (4, 14), (4, 15), (4, 16); -- Apenas Alunos

-- 9. ORIENTADORES NO PROJETO
INSERT INTO Orientador_Projeto (id_projeto, id_usuario, id_tipo_orientador) VALUES
(4, 17, 1), -- Edson Mota (OET)
(4, 18, 2), -- Guilherme Souza (OGP)
(4, 19, 2); -- Michell Santiago (OGP)

-- 10. EQUIPE NO PROJETO POR SEMESTRE/FASE
INSERT INTO Equipe_Projeto (id_equipe, id_projeto, semestre, fase) VALUES
(4, 4, 20251, '1'), -- FASE 1
(4, 4, 20252, '2'); -- FASE 2

-- 11. LIDERANÇA POR SEMESTRE/FASE
INSERT INTO Lideranca (id_projeto, id_usuario, semestre) VALUES
(4, 11, 20251), -- Davi (LÍDER FASE 1)
(4, 14, 20252); -- Gabriel (LÍDER FASE 2)


-- =========================================================
-- INSERTS PARA NOVO PROJETO E EQUIPE (SEMESTRE 20252, FASE 1)
-- =========================================================

-- 1. NOVOS USUÁRIOS (Alunos, Orientadores, Cliente)
INSERT INTO Usuario (nome, email, telefone, senha_hash) VALUES
-- ALUNOS (Serão membros da Equipe 5)
('Mariana Oliveira', 'mariana.oliveira@aln.senaicimatec.edu.br', '(71) 99988-7766', '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (20) LIDER F1 (20252)
('Lucas Pereira', 'lucas.pereira@aln.senaicimatec.edu.br', '(71) 99977-6655',       '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (21) ALUNO
('Beatriz Santos', 'beatriz.santos@aln.senaicimatec.edu.br', '(71) 99966-5544',    '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (22) ALUNO
-- ORIENTADORES E CLIENTE
('Prof. Ricardo Farias', 'ricardo.farias@fieb.org.br', '(71) 99955-4433',            '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (23) OET
('Prof. Laura Azevedo', 'laura.azevedo@fieb.org.br', '(71) 99944-3322',             '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6'),       -- (24) OGP
('Sr. Roberto Neves', 'roberto.neves@email.com', '(71) 99933-2211',                  '$2a$12$XS08nFf.dpz6nBf2G7AQWeTDm2lsvvWQsTm2Z185xkxpZFVPrycl6');       -- (25) Cliente

-- 2. NOVA EMPRESA
INSERT INTO Empresa (nome, cnpj, descricao) VALUES
('Inovatech Soluções', '33.444.555/0001-66', 'Empresa de consultoria e desenvolvimento de soluções de software inovadoras.');

-- 3. NOVO CLIENTE REPRESENTANTE
INSERT INTO Cliente_Representante (id_usuario, id_empresa) VALUES
(25, 4); -- Roberto Neves (ID 25) representa a nova empresa Inovatech Soluções (ID 4)

-- 4. DETALHE DOS NOVOS ALUNOS
INSERT INTO Aluno (id_usuario, ra, curso) VALUES
(20, '2025010', 'Engenharia de Software'),
(21, '2025011', 'Engenharia de Software'),
(22, '2025012', 'Ciência da Computação');

-- 5. DETALHE DOS NOVOS ORIENTADORES
INSERT INTO Orientador (id_usuario, id_tipo_orientador, departamento) VALUES
(23, 1, 'Departamento de Engenharia de Software'), -- Ricardo Farias (OET)
(24, 2, 'Departamento de Gestão de Projetos');   -- Laura Azevedo (OGP)

-- 6. NOVA EQUIPE
INSERT INTO Equipe (nome) VALUES
('Equipe Delta'); -- ID da equipe será 5

-- 7. MEMBROS DA NOVA EQUIPE
INSERT INTO Membro_Equipe (id_equipe, id_usuario) VALUES
(5, 20), (5, 21), (5, 22); -- Alunos na Equipe Delta

-- 8. NOVO PROJETO
INSERT INTO Projeto (nome, descricao, data_ini, data_fim, status, id_cliente_representante) VALUES
('Plataforma de Análise de Dados',
'Desenvolvimento de uma plataforma web para visualização e análise de dados de mercado.',
'2025-08-01',
NULL,
'Ativo',
25); -- ID do projeto será 5, Cliente: Sr. Roberto Neves

-- 9. VINCULANDO EQUIPE AO PROJETO NO SEMESTRE ATUAL (FASE 1)
INSERT INTO Equipe_Projeto (id_equipe, id_projeto, semestre, fase) VALUES
(5, 5, 20252, '1'); -- Equipe Delta no Projeto "Plataforma de Análise de Dados"

-- 10. ORIENTADORES NO NOVO PROJETO
INSERT INTO Orientador_Projeto (id_projeto, id_usuario, id_tipo_orientador) VALUES
(5, 23, 1), -- Ricardo Farias (OET)
(5, 24, 2); -- Laura Azevedo (OGP)

-- 11. LIDERANÇA DA EQUIPE NO SEMESTRE
INSERT INTO Lideranca (id_projeto, id_usuario, semestre) VALUES
(5, 20, 20252); -- Mariana Oliveira (LÍDER FASE 1 - 20252)
