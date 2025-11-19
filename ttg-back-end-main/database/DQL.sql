-- 1) Detalhamento da equipe (membros e papéis — aluno, orientadores, cliente representante, líder)
SELECT *
FROM (
    -- Alunos (que não são líderes)
    SELECT DISTINCT
        ep.id_equipe,
        e.nome           AS nome_equipe,
        ep.id_projeto,
        p.nome           AS nome_projeto,
        ep.semestre,
        ep.fase,
        u.id_usuario,
        u.nome           AS nome_usuario,
        'Aluno'          AS papel
    FROM Equipe_Projeto ep
    JOIN Equipe e         ON ep.id_equipe = e.id_equipe
    JOIN Projeto p        ON ep.id_projeto = p.id_projeto
    JOIN Membro_Equipe me ON me.id_equipe = e.id_equipe
    JOIN Aluno a          ON me.id_usuario = a.id_usuario
    JOIN Usuario u        ON a.id_usuario = u.id_usuario
    WHERE NOT EXISTS (
        SELECT 1
        FROM Lideranca l
        WHERE l.id_projeto = ep.id_projeto
          AND l.semestre   = ep.semestre
          AND l.id_usuario = u.id_usuario
    )

    UNION ALL
    -- Cliente representante (buscando do projeto)
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, 'Cliente Representante'
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Usuario u ON p.id_cliente_representante = u.id_usuario

    UNION ALL
    -- Orientadores (por projeto)
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, CONCAT('Orientador - ', t.nome)
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Orientador_Projeto op ON op.id_projeto = ep.id_projeto
    JOIN Usuario u ON op.id_usuario = u.id_usuario
    JOIN Tipo_Orientador t ON op.id_tipo_orientador = t.id_tipo_orientador

    UNION ALL
    -- Líder
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, 'Líder'
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Lideranca l ON l.id_projeto = ep.id_projeto
                    AND l.semestre = ep.semestre
    JOIN Usuario u ON l.id_usuario = u.id_usuario
) AS sub
ORDER BY sub.id_equipe, sub.id_projeto, sub.semestre, sub.papel, sub.nome_usuario;

-- Versão resumida
SELECT
  sub.id_equipe,
  sub.nome_equipe,
  sub.id_projeto,
  sub.nome_projeto,
  sub.semestre,
  sub.fase,
  GROUP_CONCAT(
      DISTINCT CONCAT(sub.nome_usuario, ' (', sub.papel, ')')
      ORDER BY sub.papel, sub.nome_usuario
      SEPARATOR '; '
  ) AS integrantes
FROM (
    -- Alunos (que não são líderes)
    SELECT DISTINCT
        ep.id_equipe, e.nome AS nome_equipe, ep.id_projeto, p.nome AS nome_projeto,
        ep.semestre, ep.fase,
        u.id_usuario, u.nome AS nome_usuario, 'Aluno' AS papel
    FROM Equipe_Projeto ep
    JOIN Equipe e         ON ep.id_equipe = e.id_equipe
    JOIN Projeto p        ON ep.id_projeto = p.id_projeto
    JOIN Membro_Equipe me ON me.id_equipe = e.id_equipe
    JOIN Aluno a          ON me.id_usuario = a.id_usuario
    JOIN Usuario u        ON a.id_usuario = u.id_usuario
    WHERE NOT EXISTS (
        SELECT 1
        FROM Lideranca l
        WHERE l.id_projeto = ep.id_projeto
          AND l.semestre   = ep.semestre
          AND l.id_usuario = u.id_usuario
    )

    UNION ALL
    -- Cliente representante (buscando do projeto)
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, 'Cliente Representante'
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Usuario u ON p.id_cliente_representante = u.id_usuario

    UNION ALL
    -- Orientadores
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, CONCAT('Orientador - ', t.nome)
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Orientador_Projeto op ON op.id_projeto = ep.id_projeto
    JOIN Usuario u ON op.id_usuario = u.id_usuario
    JOIN Tipo_Orientador t ON op.id_tipo_orientador = t.id_tipo_orientador

    UNION ALL
    -- Líder
    SELECT DISTINCT
        ep.id_equipe, e.nome, ep.id_projeto, p.nome, ep.semestre, ep.fase,
        u.id_usuario, u.nome, 'Líder'
    FROM Equipe_Projeto ep
    JOIN Equipe e ON ep.id_equipe = e.id_equipe
    JOIN Projeto p ON ep.id_projeto = p.id_projeto
    JOIN Lideranca l ON l.id_projeto = ep.id_projeto
                    AND l.semestre = ep.semestre
    JOIN Usuario u ON l.id_usuario = u.id_usuario
) AS sub
GROUP BY sub.id_equipe, sub.id_projeto, sub.semestre, sub.fase,
         sub.nome_equipe, sub.nome_projeto
ORDER BY sub.id_equipe, sub.id_projeto, sub.semestre;


-- 2) Frequência dos membros de uma equipe em encontros
SELECT 
    e.nome AS equipe,
    u.nome AS membro,
    en.data AS data_encontro,
    te.descricao AS tipo_encontro,
    f.presente
FROM Frequencia f
JOIN Usuario u ON f.id_usuario = u.id_usuario
JOIN Encontro en ON f.id_encontro = en.id_encontro
JOIN Tipo_Encontro te ON en.id_tipo_encontro = te.id_tipo_encontro
JOIN Projeto p ON en.id_projeto = p.id_projeto
JOIN Equipe_Projeto ep ON p.id_projeto = ep.id_projeto
JOIN Equipe e ON ep.id_equipe = e.id_equipe
WHERE e.id_equipe = 1  -- escolha a equipe
ORDER BY en.data, u.nome;


-- 3) Projetos ativos e seus líderes
SELECT 
    p.id_projeto,
    p.nome AS nome_projeto,
    u.nome AS lider,
    l.semestre
FROM Projeto p
JOIN Lideranca l ON p.id_projeto = l.id_projeto
JOIN Usuario u ON l.id_usuario = u.id_usuario
WHERE p.status = 'Ativo'
ORDER BY p.nome;


-- 4) Todas as Notas individuais de um aluno (Fase 1 e Fase 2)
SELECT 
    u.nome AS aluno,
    p.nome AS projeto,
    ni1.semestre,
    'Fase 1' as fase,
    ni1.MIF_F1,
    ni1.NEP_F1,
    ni1.CDI_F1,
    ni1.CIP_F1,
    ni1.CIP_F1_MAX,
    ni1.OETI_F1,
    ni1.OGPI_F1,
    ni1.AAI_F1,
    ni1.ACI_F1
FROM Nota_Individual_F1 ni1
JOIN Usuario u ON ni1.id_usuario = u.id_usuario
JOIN Projeto p ON ni1.id_projeto = p.id_projeto
WHERE u.id_usuario = 1 -- escolha o aluno

UNION ALL

SELECT 
    u.nome AS aluno,
    p.nome AS projeto,
    ni2.semestre,
    'Fase 2' as fase,
    ni2.MIF_F2,
    ni2.NFEP,
    ni2.CDIF,
    ni2.CIP_F2,
    ni2.CIP_F2_MAX,
    ni2.OETI_F2,
    ni2.OGPI_F2,
    ni2.AAI_F2,
    ni2.ACI_F2
FROM Nota_Individual_F2 ni2
JOIN Usuario u ON ni2.id_usuario = u.id_usuario
JOIN Projeto p ON ni2.id_projeto = p.id_projeto
WHERE u.id_usuario = 1 -- escolha o aluno
ORDER BY semestre, projeto;

-- 5) As notas da equipe no projeto na fase 1
SELECT 
    e.nome AS equipe,
    p.nome AS projeto,
    nef.semestre,
    nef.APP,
    nef.OET_F1,
    nef.OGP_F1,
    nef.A360_F1,
    nef.NEP_F1,
    nef.PM_Canvas,
    nef.Plano_Projeto,
    nef.Cronograma,
    nef.EP_F1
FROM Nota_Equipe_F1 nef
JOIN Equipe e ON nef.id_equipe = e.id_equipe
JOIN Projeto p ON nef.id_projeto = p.id_projeto
ORDER BY nef.semestre, e.nome;


-- 6) As notas da equipe no projeto na fase 2
SELECT 
    e.nome AS equipe,
    p.nome AS projeto,
    nef.semestre,
    nef.NEP_F1,
    nef.OET_F2,
    nef.OGP_F2,
    nef.A360_F2,
    nef.ED,
    nef.SD,
    nef.APF,
    nef.NFEP,
    nef.EP_F2,
    nef.Resumo_Executivo,
    nef.Caderno_de_Entregas_Final
FROM Nota_Equipe_F2 nef
JOIN Equipe e ON nef.id_equipe = e.id_equipe
JOIN Projeto p ON nef.id_projeto = p.id_projeto
ORDER BY nef.semestre, e.nome;


-- 7) Lista de Orientadores e seus projetos
SELECT 
    p.nome AS projeto,
    u.nome AS orientador,
    t.nome AS tipo_orientador
FROM Orientador_Projeto op
JOIN Projeto p ON op.id_projeto = p.id_projeto
JOIN Usuario u ON op.id_usuario = u.id_usuario
JOIN Tipo_Orientador t ON op.id_tipo_orientador = t.id_tipo_orientador
ORDER BY p.nome, tipo_orientador;


-- =========================================================
-- PERFIL - VISÃO DO ALUNO
-- =========================================================
-- 8) Dados básicos do aluno e feedback dado por ele sobre os projetos
SELECT 
    u.nome,
    a.ra,
    u.email,
    u.telefone,
    p.nome AS nome_projeto,
    fp.feedback
FROM Aluno a
JOIN Usuario u ON a.id_usuario = u.id_usuario
LEFT JOIN Feedback_Projeto_Aluno fp ON a.id_usuario = fp.id_usuario
LEFT JOIN Projeto p ON fp.id_projeto = p.id_projeto
WHERE a.id_usuario = 1; -- :id_usuario


-- 9) Projetos em que o aluno participou
SELECT DISTINCT
    p.nome AS projeto,
    p.status,
    ot.nome AS orientador_tecnico,
    ep.semestre
FROM Membro_Equipe me
JOIN Equipe_Projeto ep     ON me.id_equipe = ep.id_equipe
JOIN Projeto p             ON ep.id_projeto = p.id_projeto
JOIN Orientador_Projeto op ON op.id_projeto = p.id_projeto
JOIN Tipo_Orientador t     ON op.id_tipo_orientador = t.id_tipo_orientador
JOIN Usuario ot            ON op.id_usuario = ot.id_usuario
WHERE me.id_usuario = 1 -- :id_usuario
  AND t.nome LIKE '%Execução%'  -- pega só orientador técnico
ORDER BY ep.semestre, p.nome;


-- 10) Frequências do semestre atual
-- Presença em encontros presenciais (Instrução Geral, Apresentação etc.)
SELECT 
    'Encontros Presenciais' AS tipo,
    SUM(CASE WHEN f.presente THEN 1 ELSE 0 END) AS presencas,
    COUNT(*) AS total
FROM Frequencia f
JOIN Encontro en ON f.id_encontro = en.id_encontro
JOIN Tipo_Encontro te ON en.id_tipo_encontro = te.id_tipo_encontro
JOIN Projeto p ON en.id_projeto = p.id_projeto
JOIN Equipe_Projeto ep ON ep.id_projeto = p.id_projeto
WHERE f.id_usuario = 1 -- :id_usuario
  AND ep.semestre = 20251 -- :semestre_atual
  AND te.descricao IN ('Instrução Geral','Apresentação Parcial','Apresentação Final')

UNION ALL
-- Acompanhamento
SELECT 
    'Reuniões de Acompanhamento',
    SUM(CASE WHEN f.presente THEN 1 ELSE 0 END),
    COUNT(*)
FROM Frequencia f
JOIN Encontro en ON f.id_encontro = en.id_encontro
JOIN Tipo_Encontro te ON en.id_tipo_encontro = te.id_tipo_encontro
JOIN Projeto p ON en.id_projeto = p.id_projeto
JOIN Equipe_Projeto ep ON ep.id_projeto = p.id_projeto
WHERE f.id_usuario = 1 -- :id_usuario
  AND ep.semestre = 20251 -- :semestre_atual
  AND te.descricao = 'Acompanhamento de Projeto'

UNION ALL
-- Orientação Técnica
SELECT 
    'Reuniões com Orientador Técnico',
    SUM(CASE WHEN f.presente THEN 1 ELSE 0 END),
    COUNT(*)
FROM Frequencia f
JOIN Encontro en ON f.id_encontro = en.id_encontro
JOIN Tipo_Encontro te ON en.id_tipo_encontro = te.id_tipo_encontro
JOIN Projeto p ON en.id_projeto = p.id_projeto
JOIN Equipe_Projeto ep ON ep.id_projeto = p.id_projeto
WHERE f.id_usuario = 1 -- :id_usuario
  AND ep.semestre = 20251 -- :semestre_atual
  AND te.descricao = 'Orientação Técnica'

UNION ALL
-- Reuniões com Cliente
SELECT 
    'Reuniões com Cliente',
    SUM(CASE WHEN f.presente THEN 1 ELSE 0 END),
    COUNT(*)
FROM Frequencia f
JOIN Encontro en ON f.id_encontro = en.id_encontro
JOIN Tipo_Encontro te ON en.id_tipo_encontro = te.id_tipo_encontro
JOIN Projeto p ON en.id_projeto = p.id_projeto
JOIN Equipe_Projeto ep ON ep.id_projeto = p.id_projeto
WHERE f.id_usuario = 1 -- :id_usuario
  AND ep.semestre = 20251 -- :semestre_atual
  AND te.descricao = 'Reunião com Empresa';


-- 11) Notas individuais do semestre atual
SELECT 
    p.nome AS projeto,
    ni.semestre,
    ni.MIF,
    ni.NFEP,
    ni.CDIF,
    ni.CIP,
    ni.CIP_MAX,
    ni.OETI,
    ni.OGPI,
    ni.AAI,
    ni.ACI
FROM Nota_Individual ni
JOIN Projeto p ON ni.id_projeto = p.id_projeto
WHERE ni.id_usuario = 1 -- :id_usuario
  AND ni.semestre = 20251; -- :semestre_atual


-- ================================