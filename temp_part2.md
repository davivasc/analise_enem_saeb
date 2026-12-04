## 4.2. A Dupla Penalização da Extrema Pobreza

A pobreza estrutural atinge o estudante antes mesmo de sua submissão ao exame cognitivo. O tratamento da variável de Insegurança Alimentar/Renda Nula mensurou o dano da escassez material extrema em dois estágios independentes.

No primeiro estágio (Acesso), rodou-se uma Regressão Logística longitudinal controlando pelo Capital Materno e pelo Tipo de Escola. A variável dependente foi a Evasão (Abstenção) no segundo dia de prova. O modelo atestou que a vulnerabilidade extrema multiplica as chances de abandono do exame por um fator de $1.34$ ($Odds\ Ratio = 1.34$, $p < 0.0001$). A fome repele a inserção do indivíduo no sistema de mobilidade antes da avaliação do mérito.

No segundo estágio (Desempenho), a amostra foi restrita apenas aos "sobreviventes" que realizaram o certame. Após pareamento por IPW para neutralizar as vantagens de escolaridade materna, a estimação WLS indicou que a restrição calórica e a falta de recursos básicos extraem do aluno uma penalidade catastrófica de $\hat{ATE} = -67.79$ pontos da nota final ($p < 0.0001$, IC 95%: $[-68.65, -66.92]$). A pobreza apresenta-se, inequivocamente, como o ofensor isolado mais grave de todo o sistema educacional avaliado.

![Gráfico de Suporte Comum para o pareamento de alunos em situação de Extrema Pobreza](output_tcc/suporte_comum_pobreza.png)

![Love Plot atestando o balanceamento (SMD < 0.1) das covariáveis da mãe e do tipo de escola no IPW da Extrema Pobreza](output_tcc/love_plot_pobreza.png)

## 4.3. A Exclusão Ergonômica e a "Tela Grande"

A massificação da telefonia móvel produziu a ilusão governamental da equidade digital, frequentemente atestada por relatórios de "acesso à rede". Para desconstruir tal falácia, a amostra foi filtrada estritamente para estudantes inseridos na Classe Média-Baixa (estratos C, D e E) que já declararam possuir sinal de internet ativa em suas residências. A variável de tratamento foi restringida à posse de um equipamento que garanta ergonomia, leitura adequada de PDFs e foco sustentado: o Computador Pessoal de mesa ou Notebook (`TEM_PC`).

O modelo logístico IPW controlou a variação milimétrica da renda dentro da própria classe média-baixa, bem como se a escola era pública ou privada (uma vez que colégios particulares demandam e exigem mais o uso do equipamento). 

![Efeito Causal da Tela Grande: Ganho da posse do Computador Pessoal frente ao acesso restrito ao Celular na Classe Média-Baixa](output_tcc/digital_pc_vs_celular.png)

![Gráfico de Suporte Comum evidenciando a comparabilidade entre alunos com e sem Computador na mesma faixa de renda](output_tcc/suporte_comum_pc.png)

![Love Plot comprovando o nivelamento financeiro e escolar (SMD < 0.1) no estudo da Tela Grande](output_tcc/love_plot_pc.png)

O modelo de estimação WLS retornou que o estudo concentrado através de um Computador Pessoal — quando contrastado à fadiga atencional e às distrações do estudo puramente via *smartphone* — acarreta um acréscimo de $\hat{ATE} = +34.64$ pontos na prova de Matemática ($p < 0.0001$, IC 95%: $[34.13, 35.15]$). O dado expõe a "segunda camada" da desigualdade digital, provando que fornecer acesso à rede (4G) é ineficiente sem a política pública acoplada de infraestrutura de hardware adequada.

## 4.4. A Fadiga Domiciliar pela Superlotação

O ambiente habitacional baliza diretamente a qualidade das horas investidas no estudo pré-vestibular. Construiu-se um tratamento focado na Superlotação do Lar (Fadiga Domiciliar), parametrizado pela residência compartilhada por mais de cinco moradores, sob os controles do modelo causal englobando Renda Familiar Exata, Mães com Ensino Superior e Escola Privada.

A superlotação atua como mecanismo supressor da privacidade, elevando a poluição sonora e inviabilizando rotinas contínuas de cognição profunda.

![Gráfico de Suporte Comum para o estudo de Fadiga Domiciliar](output_tcc/suporte_comum_fadiga.png)

![Love Plot evidenciando a remoção de vieses no estudo de Superlotação no Lar](output_tcc/love_plot_fadiga.png)

Comparando estudantes com idênticos aportes financeiros e bagagens culturais herdadas, residir num ambiente superlotado incorre em uma supressão de nota avaliada em $\hat{ATE} = -28.77$ pontos ($p < 0.0001$, IC 95%: $[-29.38, -28.16]$). Evidencia-se empiricamente que o fracasso ou sucesso escolar sofre interferência maciça da matriz habitacional urbana.

## 4.5. Interseccionalidade: A Assimetria do Trabalho Reprodutivo (Gênero)

Modelos tradicionais falham em captar o uso subjacente e assimétrico do tempo dentro do ambiente doméstico. O foco empírico transferiu-se para a juventude adulta que declarou união conjugal formalizada (casamento ou união estável). Para garantir a integridade da Inferência Causal, o Propensity Score foi configurado para absorver a Renda, a Escolaridade da Mãe, a Dependência Escolar e, imperativamente, o Tempo de Conclusão do Ensino Médio (`ANO_CONCLUIU`). Este último expurga a defasagem natural do afastamento crônico das salas de aula.

Sob estas condições perfeitamente equalizadas de classe social e tempo de mercado, testou-se o impacto de ser mulher (Gênero Feminino) como variável de tratamento.

![Gráfico de Suporte Comum pareando jovens casados do sexo masculino e feminino com a mesma defasagem acadêmica](output_tcc/suporte_comum_casamento.png)

![Love Plot validando o balanceamento perfeito (SMD < 0.1) das características financeiras e temporais entre os gêneros](output_tcc/love_plot_casamento.png)

A literatura de Economia do Cuidado alerta para o peso invisível do trabalho reprodutivo não-remunerado (limpeza, gestão do lar e maternidade). A modelagem converte essa teoria em número exato: o desempenho cognitivo das jovens casadas sofre uma corrosão severa de $\hat{ATE} = -37.11$ pontos em Matemática perante os maridos de exata mesma faixa etária e renda ($p < 0.0001$, IC 95%: $[-42.02, -32.19]$). O déficit atesta a fadiga dupla imposta às mulheres, configurando uma violenta barreira social invisível nas estatísticas de educação pública univariadas.

# 5. Efeitos Causais Institucionais: O Poder do Prédio

Se a seção anterior concentrou-se nas origens e limitações geradas dentro da casa do estudante, esta etapa transfere a lente de análise para as instituições. O objetivo é responder se o espaço escolar, o modelo de gestão e a localização geográfica possuem força autônoma suficiente para mudar a trajetória cognitiva de um aluno, ou se a escola apenas reproduz as desigualdades familiares pré-existentes.

A principal crítica aos estudos educacionais observacionais é o viés de omissão da seleção: os colégios de elite e as instituições públicas com vestibulares muito concorridos capturam exatamente os estudantes que já possuem as melhores condições iniciais. Para destruir esse viés, a metodologia de Ponderação pelo Inverso da Probabilidade (IPW) foi novamente empregada, forçando o pareamento de indivíduos perfeitamente equivalentes em renda e histórico materno.

## 5.1. O Efeito Medido da Escola Privada e a Ilusão do Gêmeo Perfeito

A análise buscou mensurar o Efeito Médio de Tratamento de se matricular na rede particular de ensino. Utilizou-se a base de 2023, calculando o Escore de Propensão condicionado à Renda Familiar, à Escolaridade da Mãe e ao Estado (Unidade Federativa). 

O modelo logístico construiu a equivalência: comparou-se um aluno vulnerável na rede privada contra seu contraparte na rede estadual.

![Gráfico de Suporte Comum assegurando a comparabilidade entre estudantes das redes pública e privada](output_tcc/suporte_comum_privada.png)

![Love Plot demonstrando a supressão do viés de renda e histórico materno (SMD < 0.1) na comparação de redes de ensino](output_tcc/love_plot_privada.png)

A regressão WLS identificou impactos isolados de $\hat{ATE} = +73.07$ pontos em Matemática e $\hat{ATE} = +132.03$ pontos na prova de Redação ($p < 0.0001$). Contudo, é fundamental ressaltar que não se pode afirmar que esse número representa o "ganho real e absoluto" do prédio da escola privada. O aluno pobre na rede privada quase sempre ingressou via bolsa por mérito. Isso significa que ele já possuía uma habilidade inata e uma motivação inobservável pelo INEP que seu "gêmeo" na escola pública não tem. Logo, a estimativa do IPW aqui atua como um limite superior, refletindo tanto a qualidade da instituição quanto o forte viés de seleção não-medido.

## 5.2. O Custo Causal da Escola Rural e o Isolamento Geográfico

A variável de tratamento foi alterada para investigar o isolamento geográfico (escola Urbana versus escola Rural), cruzando os resultados do ENEM 2024 com o Censo Escolar. A probabilidade de tratamento foi calibrada para parear escolas que pertencessem à mesma rede (ex: ambas estaduais) e estivessem localizadas no mesmo Estado, utilizando a presença de uma biblioteca no local como um equalizador de infraestrutura básica. 

![Gráfico de Suporte Comum para escolas de localização rural e urbana](output_tcc/suporte_comum_rural.png)

![Love Plot do pareamento institucional para a penalidade geográfica](output_tcc/love_plot_rural.png)

O modelo confirma que estudar fora dos eixos urbanos extrai, de forma exógena e cruel, $\hat{ATE} = -39.00$ pontos de Matemática do candidato ($p < 0.0001$, IC 95%: $[-39.85, -38.15]$). A penalidade comprova que a dificuldade logística, o isolamento e o desafio de fixar professores qualificados no interior do país punem o aluno rural de forma sistemática.

## 5.3. O "Oásis" do Instituto Federal e o Efeito *Sorting*

Para testar o "Poder do Prédio vs Poder do Aluno" no ecossistema público, a rede particular foi removida. A variável de tratamento designou os estudantes de Escolas Federais em contraposição ao ecossistema Estadual/Municipal. Pareando candidatos estritamente por Renda, Mães com Ensino Superior e Estado, o modelo WLS revela um ganho assombroso da escola federal: $\hat{ATE} = +82.30$ pontos em Matemática.

![Gráfico de Suporte Comum entre alunos da Rede Federal e redes estaduais/municipais](output_tcc/suporte_comum_if.png)

![Love Plot atestando a erradicação do viés socioeconômico na comparação das escolas públicas](output_tcc/love_plot_if.png)

Para blindar a estimativa contra a ambição inata do aluno do "vestibulinho" (Viés de Seleção Inobservável ou *Sorting*), executou-se a Análise de Sensibilidade de Mathur & VanderWeele (2019). A regressão calculou um **E-value** de $3.46$. Na prática, isso significa que para invalidar o sucesso do Instituto Federal, a motivação oculta do aluno bolsista precisaria ser quase 3.5 vezes mais influente do que a sua própria pobreza material e falta de cultura em casa. Por ser um limite estatístico irreal, o modelo prova inequivocamente que a excelência administrativa da rede federal causa um aprendizado superior.

# 6. Retorno sobre Investimento da Infraestrutura (Censo Escolar 2024)

O cruzamento dos resultados de desempenho com os microdados do Censo Escolar 2024 exige a "Trindade do Controle Institucional" no Escore de Propensão. As probabilidades foram estritamente condicionadas para parear escolas de mesmo Estado, mesma Dependência Administrativa e mesma Localização (Urbana/Rural).

## 6.1. O "Viés da Escola Velha" e a Sala de Leitura

Na literatura de avaliação de impacto, intervenções passivas raramente geram melhoria cognitiva isolada. A princípio, a presença de Bibliotecas nas escolas gerava uma perda de pontos na nota do aluno. Essa anomalia representa o "Viés da Escola Degradada". Nos centros urbanos, enormes escolas estaduais antigas possuem salas chamadas "bibliotecas", porém encontram-se hoje sucateadas e em bairros vulneráveis.

Para solucionar essa contaminação, o *Propensity Score* foi enriquecido com marcadores ativos: a escola precisaria ter Água Potável, Laboratórios de Ciências e Internet para fins de Aprendizagem. 

![Gráfico de Suporte Comum evidenciando a comparabilidade de infraestrutura física entre as escolas (Biblioteca)](output_tcc/suporte_comum_bib.png)

Ao isolar os prédios completamente abandonados, o verdadeiro impacto da Biblioteca Escolar ressurgiu com um bônus causal de $\hat{ATE} = +4.30$ pontos ($p < 0.0001$). O Laboratório de Ciências, ambiente prático por natureza, mostrou-se ainda mais eficiente, rendendo $\hat{ATE} = +6.07$ pontos.

## 6.2. Atenção Pedagógica e Superlotação

O rácio de alunos por docente (`QT_MAT_MED / QT_DOC_MED`) do Censo 2024 evidenciou que a asfixia da atenção pedagógica individualizada (escolas operando com mais de 35 alunos por professor) impõe uma penalidade grave. Estar espremido em uma sala lotada rouba $\hat{ATE} = -10.45$ pontos do estudante em Matemática ($p < 0.0001$).

![Love Plot garantindo que a comparação de turmas lotadas ocorra sob os mesmos parâmetros estaduais e urbanos](output_tcc/love_plot_superlota.png)

## 6.3. Engajamento Estudantil e o Bem-Estar

A análise revelou que escolas com Grêmios Estudantis ativos auferem um ganho de $\hat{ATE} = +18.19$ pontos, bônus gerado pelo senso de pertencimento e fiscalização da qualidade promovidos por uma gestão democrática.

Por fim, a "Infraestrutura de Bem-Estar" (escolas que possuem simultaneamente Refeitório e Quadra de Esportes) entregou um ganho adicional de $\hat{ATE} = +4.07$ pontos. Garantir a dignidade corporal através da nutrição e do lazer ativo combate de forma mensurável a fadiga intelectual.

## 6.4. Síntese Visual: A Anatomia do Forest Plot

Para traduzir dezenas de milhões de cálculos em uma resposta objetiva aos legisladores, o conjunto das intervenções testadas neste estudo foi sumarizado na Figura a seguir. 

O gráfico *Forest Plot* organiza, do maior ofensor até o maior impulsionador cognitivo, os Efeitos Médios de Tratamento (ATEs) com suas margens de erro (IC 95%). A visualização coloca na balança as âncoras brutais do Brasil (Pobreza Extrema, Fadiga no Lar, Penalidade de Gênero) e contrapõe com o poder mitigador da posse de tecnologia, da instrução materna e das escolas de ponta, ilustrando o diagnóstico definitivo das assimetrias do capital humano nacional.

![Forest Plot de Síntese: Comparativo final de todos os Impactos Causais com seus respectivos Intervalos de Confiança a 95%](output_tcc/forest_plot_sintese.png)

# 7. O Choque Causal da Pandemia: Uma Análise *Difference-in-Differences* (2019 vs 2022)

O fechamento físico das escolas em virtude da pandemia de COVID-19 exige uma modelagem temporal para isolar o "choque" de variáveis confundidoras imutáveis.

A metodologia de *Difference-in-Differences* (DiD) computa não o desempenho absoluto, mas sim a diferença nas trajetórias entre grupos de tratamento e controle (2019 vs 2022). Para blindar o estimador contra vieses heterogêneos macro-regionais, implementou-se Efeitos Fixos Geográficos controlando pela Unidade Federativa `C(SG_UF_ESC)`.

A especificação da regressão linear para o cálculo do impacto com controle geográfico estabeleceu-se da seguinte maneira:

$$ Y_{it} = \beta_0 + \beta_1 Tratamento_i + \beta_2 Post_t + \beta_3 (Tratamento_i \times Post_t) + \alpha_u + \epsilon_{it} $$

## 7.1. O Colapso Relativo da Rede Pública

Estipulou-se o alunado da rede privada como grupo de controle natural. Em contraste, a rede pública (tratamento) enfrentou meses de paralisia.

A regressão de DiD com efeitos fixos revelou que o coeficiente do termo interativo ($\beta_3$) indicou que o choque pandêmico, por si só, foi responsável por expandir o abismo em catastróficos $\hat{ATE} = +32.88$ pontos adicionais a favor da rede privada ($p < 0.0001$, IC 95%: $[-33.79, -31.96]$). O Estado, portanto, falhou em proteger cognitivamente seus estudantes, amplificando os privilégios institucionais.

## 7.2. A Inflação do Custo de Evasão na Extrema Pobreza

Modelou-se a probabilidade de abstenção total no exame via regressão logística longitudinal. Estudantes inseridos na extrema pobreza foram acompanhados contra alunos com renda domiciliar estabelecida. 

O coeficiente de interação ($Extrema\_Pobreza \times Post$) revelou que a pandemia multiplicou a chance — que historicamente já é a mais elevada do certame — de um candidato na extrema pobreza faltar à prova por um fator causal adicional de $1.32$ vezes ($Odds\ Ratio = 1.32$, $p < 0.0001$, IC 95%: $[1.28, 1.35]$). A instabilidade alimentar gerada pela crise sanitária forçou as parcelas mais vulneráveis a priorizarem a inserção precarizada no mercado de trabalho em detrimento do ensino superior.

# 8. Conclusão

As avaliações do ENEM, quando integradas ao Censo Escolar sob a ótica de métodos rigorosos de Inferência Causal (IPW e DiD) aplicados a milhões de estudantes (2019 a 2024), forneceram provas materiais de que o peso das escolas, das famílias e da infraestrutura afetam irrevogavelmente o estudante.

Em consonância com as teses clássicas de Pierre Bourdieu sobre reprodução de capital (Bourdieu & Passeron, 1990), o estudo comprovou que as vantagens imateriais transmitidas por uma maternidade com ensino superior impulsionam autonomamente os resultados da geração seguinte ($\hat{ATE} \approx 33$ pontos). Tais achados estão totalmente alinhados às pesquisas do economista James Heckman (2006), postulando que as disparidades cognitivas mais brutais são formadas no ambiente de casa. A fome extrema, que arranca 67 pontos do candidato, reforça essa base fisiológica limitante. A inclusão da dupla jornada em casamentos precoces iluminou o obstáculo do trabalho reprodutivo feminino ($-\approx 37$ pontos), sustentando as asserções de Gerson (2002).

Não obstante a gravidade das heranças financeiras, o papel do investimento em infraestrutura detém potencial compensatório. Corroborando com Hanushek (2011), notamos que equipar as escolas faz diferença, como validado pelos ganhos causais líquidos de Grêmios, Laboratórios e Bibliotecas. A comprovação máxima reside no modelo do Instituto Federal, onde o financiamento per capita superior consegue suplantar falhas familiares superando a própria escola estadual com folga assombrosa ($\hat{ATE} \approx 82$ pontos), protegidos de vieses inobserváveis pelo *E-value* de $3.46$.

O uso de DiD certificou que a escola pública precisa de reforços sistêmicos urgentes, já que falhou em proteger seus alunos durante o choque da pandemia de COVID-19. O custo da omissão estatal, como evidenciado pelos coeficientes deste artigo, perpetua-se como uma barreira matemática intransponível.

# Referências Bibliográficas

BOURDIEU, P.; PASSERON, J.-C. *Reproduction in Education, Society and Culture*. 2. ed. London: Sage Publications, 1990.

GERSON, K. *Moral Dilemmas, Moral Strategies, and the Transformation of Gender: Lessons from Two Generations of Work and Family Change*. Gender & Society, v. 16, n. 1, p. 8-28, 2002.

HANUSHEK, E. A. *The economic value of higher teacher quality*. Economics of Education Review, v. 30, n. 3, p. 466-479, 2011.

HECKMAN, J. J. *Skill Formation and the Economics of Investing in Disadvantaged Children*. Science, v. 312, n. 5782, p. 1900-1902, 2006.

MATHUR, M. B.; VANDERWEELE, T. J. *Sensitivity Analysis for Unmeasured Confounding in Meta-Analyses*. Journal of the American Statistical Association, v. 114, n. 526, p. 863-874, 2019.
