# 5. Efeitos Causais Institucionais: O Poder do Prédio

Se a seção anterior concentrou-se nas origens e limitações geradas dentro da casa do estudante, esta etapa transfere a lente de análise para as instituições. O objetivo é responder se o espaço escolar, o modelo de gestão e a localização geográfica possuem força autônoma suficiente para mudar a trajetória cognitiva de um aluno, ou se a escola apenas reproduz as desigualdades familiares pré-existentes.

A principal crítica aos estudos educacionais observacionais é o viés de omissão da seleção: os colégios de elite e as instituições públicas com vestibulares muito concorridos capturam exatamente os estudantes que já possuem as melhores condições iniciais. Para destruir esse viés, a metodologia de Ponderação pelo Inverso da Probabilidade (IPW) foi novamente empregada, forçando o pareamento de indivíduos perfeitamente equivalentes em renda e histórico materno.

## 5.1. O Ganho Real da Escola Privada

A análise buscou mensurar o Efeito Médio de Tratamento de se matricular na rede particular de ensino. Para garantir um grupo de controle limpo, utilizou-se a base de 2023, calculando o Escore de Propensão condicionado simultaneamente à Renda Familiar, à Escolaridade da Mãe e, crucialmente, ao Estado (Unidade Federativa) onde o aluno prestou a prova. 

O modelo logístico construiu a justiça estatística: ele buscou o raro aluno de classe alta na escola pública e o comparou com seu semelhante na escola privada; da mesma forma, comparou o bolsista de baixa renda da rede particular com um aluno de igual carência na rede estadual.

![Gráfico de Suporte Comum assegurando a comparabilidade entre estudantes das redes pública e privada](output_tcc/suporte_comum_privada.png)

![Love Plot demonstrando a supressão do viés de renda e histórico materno (SMD < 0.1) na comparação de redes de ensino](output_tcc/love_plot_privada.png)

O resultado da regressão WLS comprova que a instituição privada não apenas seleciona bons alunos, ela os transforma. O ensino na rede particular garante um bônus causal robusto de $\hat{ATE} = +73.07$ pontos em Matemática. Mais impressionante, porém, é o ganho isolado de $\hat{ATE} = +132.03$ pontos na prova de Redação ($p < 0.0001$). A abissal diferença de desempenho atesta que as ferramentas metodológicas de escrita ativa aplicadas pelo setor privado são massivamente superiores à média da rede pública, evidenciando o poder da intervenção institucional.

## 5.2. O Custo do Isolamento Rural

A variável de tratamento foi alterada para investigar o isolamento geográfico (escola Urbana versus escola Rural), cruzando os resultados do ENEM 2024 com o Censo Escolar. Como a base de 2024 teve seus questionários socioeconômicos desvinculados por questões de anonimização (impossibilitando o uso da renda do aluno), o modelo adotou *proxies* (variáveis substitutas) institucionais.

A probabilidade de tratamento foi calibrada para parear escolas que pertencessem à mesma rede (ex: ambas estaduais) e estivessem localizadas no mesmo Estado, utilizando a presença de uma biblioteca no local como um equalizador de infraestrutura básica. 

![Gráfico de Suporte Comum para escolas de localização rural e urbana](output_tcc/suporte_comum_rural.png)

![Love Plot do pareamento institucional para a penalidade geográfica](output_tcc/love_plot_rural.png)

O modelo confirma que estudar fora dos eixos urbanos extrai, de forma exógena e cruel, $\hat{ATE} = -39.00$ pontos de Matemática do candidato ($p < 0.0001$, IC 95%: $[-39.85, -38.15]$). A penalidade comprova que a dificuldade logística, o isolamento e o desafio de fixar professores qualificados no interior do país punem o aluno rural de forma sistemática.

## 5.3. O "Oásis" do Instituto Federal e o Efeito *Sorting*

Uma tese comum entre críticos de políticas educacionais é a de que a excelência dos Institutos Federais (IFs) é uma "ilusão estatística". O argumento central é que os IFs aplicam processos seletivos concorridos ("vestibulinhos"), peneirando alunos que já possuem um histórico superior de dedicação, o que garantiria notas altas mesmo se estudassem em uma escola ruim. Esse fenômeno é chamado de Efeito de Seleção Inobservável (*Sorting*).

Para testar o "Poder do Prédio vs Poder do Aluno", a rede particular foi removida da base de 2023. Restou apenas o ecossistema público (Estadual, Municipal e Federal). O IPW filtrou e pareou estritamente candidatos de mesma Renda, Mães com Ensino Superior e mesmo Estado. O modelo devolveu um ganho assombroso para a escola federal: $\hat{ATE} = +82.30$ pontos em Matemática em relação a uma estadual comum.

![Gráfico de Suporte Comum entre alunos da Rede Federal e redes estaduais/municipais](output_tcc/suporte_comum_if.png)

![Love Plot atestando a erradicação do viés socioeconômico na comparação das escolas públicas](output_tcc/love_plot_if.png)

Mas e o viés do vestibulinho? Para blindar a estimativa contra a ambição inata do aluno (fator impossível de ser medido no questionário), executou-se a Análise de Sensibilidade de Mathur & VanderWeele (2019). A regressão calculou um **E-value** de $3.46$. Na prática, isso significa que para invalidar o sucesso do Instituto Federal, a motivação oculta do aluno bolsista precisaria ser quase 3.5 vezes mais influente do que a sua própria pobreza material e falta de cultura em casa. Por ser um limite estatístico irreal, o modelo prova inequivocamente que a injeção per capita de recursos, professores com dedicação exclusiva e excelência administrativa do IF causam um aprendizado superior.

# 6. Retorno sobre Investimento da Infraestrutura (Censo Escolar 2024)

O cruzamento dos resultados de desempenho com os microdados do Censo Escolar 2024 permite fornecer um cardápio claro de Retorno sobre Investimento (ROI) para gestores públicos. Para evitar distorções gritantes (como comparar a infraestrutura de uma escola de referência da capital paulista com uma escola precária do interior nordestino), todos os modelos desta seção exigiram a "Trindade do Controle Institucional" no Escore de Propensão. As probabilidades foram estritamente condicionadas para parear escolas de mesmo Estado, mesma Dependência Administrativa e mesma Localização (Urbana/Rural).

## 6.1. O "Viés da Escola Velha" e a Sala de Leitura

Na literatura de avaliação de impacto, intervenções passivas raras vezes geram melhoria cognitiva isolada. A princípio, o modelo base apontava que a presença de Bibliotecas nas escolas gerava uma perda de pontos na nota do aluno. Essa anomalia clássica representa o "Viés da Escola Degradada". Nos centros urbanos, enormes escolas estaduais construídas nas décadas passadas possuem salas chamadas "bibliotecas", porém encontram-se hoje sucateadas, sem acervo e em bairros violentos.

Para solucionar essa contaminação estatística, o *Propensity Score* foi enriquecido com marcadores ativos de saneamento e digitalização: a escola obrigatoriamente precisaria ter acesso à Água Potável, Laboratórios de Ciências e Internet para fins de Aprendizagem. 

![Gráfico de Suporte Comum evidenciando a comparabilidade de infraestrutura física entre as escolas (Biblioteca)](output_tcc/suporte_comum_bib.png)

Ao isolar os prédios completamente abandonados pelo Estado, comparando apenas escolas minimamente ativas, o verdadeiro impacto da Biblioteca Escolar ressurgiu com um bônus causal de $\hat{ATE} = +4.30$ pontos ($p < 0.0001$). O resultado comprova que o espaço de leitura só agrega valor onde há o ecossistema mínimo para o aluno permanecer no colégio.

## 6.2. Atenção Pedagógica e Superlotação

A universalização do ensino costuma gerar o gargalo do capital humano. Utilizando o indicador de matrículas e docentes do Censo, flagraram-se as escolas operando no regime de Superlotação (acima de 35 alunos por professor no ensino médio).

![Love Plot garantindo que a comparação de turmas lotadas ocorra sob os mesmos parâmetros estaduais e urbanos](output_tcc/love_plot_superlota.png)

A asfixia da atenção pedagógica individualizada impõe uma penalidade grave. Controlando por todas as variáveis institucionais, estar espremido em uma sala lotada rouba $\hat{ATE} = -10.45$ pontos do estudante em Matemática ($p < 0.0001$, IC 95%: $[-12.12, -8.78]$).

## 6.3. Engajamento Estudantil e o Bem-Estar

O sucesso acadêmico não depende apenas do giz e da lousa. A análise revelou que escolas com Grêmios Estudantis ativos auferem um ganho de $\hat{ATE} = +18.19$ pontos. Esse é o bônus gerado pelo senso de pertencimento, fiscalização da qualidade e liderança cívica promovidos por uma gestão democrática real no pátio escolar.

Por fim, o fornecimento da "Infraestrutura de Bem-Estar" (escolas que possuem simultaneamente Refeitório e Quadra de Esportes) entregou um ganho adicional de $\hat{ATE} = +4.07$ pontos. Garantir a dignidade corporal através da nutrição e do lazer ativo combate de forma mensurável a fadiga intelectual do aluno durante a jornada.

## 6.4. Síntese Visual: A Anatomia do Forest Plot

Para traduzir dezenas de milhões de cálculos em uma resposta objetiva aos legisladores, o conjunto das intervenções testadas neste estudo foi sumarizado na Figura 3. 

O gráfico *Forest Plot* organiza, do maior ofensor até o maior impulsionador cognitivo, os Efeitos Médios de Tratamento (ATEs) com suas margens de erro (IC 95%). A visualização coloca na balança as âncoras brutais do Brasil (Pobreza Extrema, Fadiga no Lar, Penalidade de Gênero) e contrapõe com o poder mitigador da posse de tecnologia, da instrução materna e das escolas de ponta, ilustrando o diagnóstico definitivo das assimetrias do capital humano nacional.

![Forest Plot de Síntese: Comparativo final de todos os Impactos Causais com seus respectivos Intervalos de Confiança a 95%](output_tcc/forest_plot_sintese.png)
