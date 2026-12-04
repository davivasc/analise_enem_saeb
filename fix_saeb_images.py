import re

with open("tcc.tex", "r", encoding="utf-8") as f:
    content = f.read()

# Substituir seção "O Efeito Residual Cognitivo da Educação Infantil"
old_infantil = """Mesmo avaliando a proficiência quase uma década após a saída do maternal, os ganhos formativos cimentam de forma inextirpável a trajetória do aluno. A educação escolar infante acoplou uma margem estrutural positiva aferida rigorosamente na base de um \\textbf{ATE de +6,15 pontos} de Proficiência em Matemática (IC 95\\%: [5.94, 6.36]), consolidando que a alocação estatal nos primórdios da vida reverte defasagens futuras de forma contundente."""

new_infantil = """Para ratificar a aderência metodológica, a Figura~\\ref{fig:saeb_sup_infantil} exibe a zona de Suporte Comum, enquanto o \textit{Love Plot} na Figura~\\ref{fig:saeb_love_infantil} denota a equalização severa da variável financeira e de escolaridade materna para ambas as coortes. 

\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_suporte_comum_educacao_infantil.png}
    \\caption{Suporte Comum (SAEB): Sobreposição das curvas de probabilidade atestando a presença de alunos de mesmo perfil em ambos os grupos de ingresso infantil.}
    \\label{fig:saeb_sup_infantil}
\\end{figure}

\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_love_plot_educacao_infantil.png}
    \\caption{Love Plot (SAEB): Com o SMD rigorosamente ajustado ($< 0.1$), o algoritmo pulverizou a ilusão de que a vantagem da creche era um subproduto de mães com maior capital econômico.}
    \\label{fig:saeb_love_infantil}
\\end{figure}

Mesmo avaliando a proficiência quase uma década após a saída do maternal, os ganhos formativos cimentam de forma inextirpável a trajetória do aluno. A educação escolar infante acoplou uma margem estrutural positiva aferida rigorosamente na base de um \\textbf{ATE de +6,15 pontos} de Proficiência em Matemática (IC 95\\%: [5.94, 6.36]), consolidando que a alocação estatal nos primórdios da vida reverte defasagens futuras de forma contundente."""

content = content.replace(old_infantil, new_infantil)

# Substituir seção "O Impacto Penalizador e Exaustivo do Trabalho Adolescente"
old_trabalho = """Equalizadas as parcelas socioeconômicas e os contrapontos de gênero mediante IPW, a exaustão neurológica, mental e temporal da força de trabalho transpareceu na supressão abissal dos resultados matemáticos. Operar a subsistência durante os cronogramas letivos incutiu a perda dramática do capital acumulado da ordem de \\textbf{ATE = -9,58 pontos} de aproveitamento SAEB (IC 95\\%: [-9.77, -9.40]). Políticas intervencionistas que não contornem a necessidade biológica imediata da transferência de renda despontam como ineficazes ao tentar elevar as proficiências globais."""

new_trabalho = """\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_suporte_comum_trabalho_adolescente.png}
    \\caption{Suporte Comum (SAEB): Área de positividade no pareamento do fardo laboral intersecionado ao gênero.}
    \\label{fig:saeb_sup_trab}
\\end{figure}

\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_love_plot_trabalho_adolescente.png}
    \\caption{Love Plot (SAEB): Neutralização perfeita dos vieses de pobreza extrema e sexo, isolando a carga física e mental da empregabilidade infantil.}
    \\label{fig:saeb_love_trab}
\\end{figure}

Equalizadas as parcelas socioeconômicas e os contrapontos de gênero mediante o cômputo da variância robusta (Figuras~\\ref{fig:saeb_sup_trab} e \\ref{fig:saeb_love_trab}), a exaustão neurológica, mental e temporal da força de trabalho transpareceu na supressão abissal dos resultados matemáticos. Operar a subsistência durante os cronogramas letivos incutiu a perda dramática do capital acumulado da ordem de \\textbf{ATE = -9,58 pontos} de aproveitamento SAEB (IC 95\\%: [-9.77, -9.40]). Políticas intervencionistas que não contornem a necessidade biológica imediata da transferência de renda despontam como ineficazes ao tentar elevar as proficiências globais."""

content = content.replace(old_trabalho, new_trabalho)


# Substituir seção "Acesso à Tecnologia e o Precipício da Exclusão Digital"
old_tec = """A retenção do equipamento computacional de mesa ou portátil imputou um acréscimo retumbante e perene no cômputo da prova de proficiência matemática com saldo formidável de \\textbf{ATE de +8,12 pontos} (IC 95\\%: [7.83, 8.40]), superando por margem significativa até mesmo os incentivos advindos da própria educação da infância materna; chancelando o déficit digital como um fosso ativo que aparta a alfabetização moderna dos discentes públicos na atualidade."""

new_tec = """\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_suporte_comum_acesso_a_computador.png}
    \\caption{Suporte Comum (SAEB): Validação do contrafactual digital dentro da base financeira estrita da amostra inferior.}
    \\label{fig:saeb_sup_pc}
\\end{figure}

\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_love_plot_acesso_a_computador.png}
    \\caption{Love Plot (SAEB): Correção do desbalanceamento atroz do \textit{Index} socioeconômico (INSE) relativo à aquisição de bens duráveis.}
    \\label{fig:saeb_love_pc}
\\end{figure}

Como demonstrado pela blindagem dos *confounders* nas Figuras~\\ref{fig:saeb_sup_pc} e \\ref{fig:saeb_love_pc}, a retenção do equipamento computacional de mesa ou portátil imputou um acréscimo retumbante e perene no cômputo da prova de proficiência matemática com saldo formidável de \\textbf{ATE de +8,12 pontos} (IC 95\\%: [7.83, 8.40]), superando por margem significativa até mesmo os incentivos advindos da própria educação infantil. Isso chancela o déficit digital como um fosso ativo que aparta a alfabetização e as aptidões lógicas modernas dos discentes da rede pública na atualidade."""

content = content.replace(old_tec, new_tec)


# Substituir seção "A Adequação Vocacional na Formação Docente Institucional"
old_docente = """Neutralizados os privilégios dos grandes centros urbanos via reponderação do *Propensity Score*, demonstrou-se o resgate analítico cristalino dos postulados de excelência docente. Abstraídas as benesses socioeconômicas naturais dos alunos, a qualificação profissional em disciplina adequada infundiu a absorção acadêmica no ganho inconfundível de \\textbf{ATE fixado em +3,39 pontos} institucionais na média das turmas de 9º ano (IC 95\\%: [3.10, 3.68]). Um efeito de natureza coletiva e escalável (Hanushek, 2011)."""

new_docente = """\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_suporte_comum_formacao_docente_adequada.png}
    \\caption{Suporte Comum (SAEB): O mapeamento institucional em turmas guarnecidas ou desguarnecidas de mestres licenciados na alçada exata.}
    \\label{fig:saeb_sup_prof}
\\end{figure}

\\begin{figure}[H]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{output_tcc/saeb_love_plot_formacao_docente_adequada.png}
    \\caption{Love Plot (SAEB): Destruição do ruído metropolitano e financeiro que atrai professores qualificados a redutos confortáveis.}
    \\label{fig:saeb_love_prof}
\\end{figure}

Neutralizados os privilégios topográficos e econômicos dos grandes centros urbanos via reponderação do \textit{Propensity Score} (consoante atestado pelos gráficos~\\ref{fig:saeb_sup_prof} e \\ref{fig:saeb_love_prof}), demonstrou-se o resgate analítico cristalino dos postulados de excelência docente. Abstraídas as benesses socioeconômicas naturais dos alunos, a qualificação profissional em disciplina adequada infundiu a absorção acadêmica no ganho inconfundível de \\textbf{ATE fixado em +3,39 pontos} institucionais na média das turmas de 9º ano (IC 95\\%: [3.10, 3.68]). Um efeito de natureza coletiva e escalável (Hanushek, 2011)."""

content = content.replace(old_docente, new_docente)

with open("tcc.tex", "w", encoding="utf-8") as f:
    f.write(content)

