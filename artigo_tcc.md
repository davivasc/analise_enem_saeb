# 1. Introdução

A formulação de políticas públicas educacionais no Brasil esbarra frequentemente em uma armadilha analítica: a dependência de estatísticas puramente descritivas. Relatórios tradicionais costumam apontar o abismo de desempenho entre diferentes grupos socioeconômicos, destacando que alunos oriundos de famílias de alta renda e matriculados na rede privada de ensino apresentam notas muito superiores no Exame Nacional do Ensino Médio (ENEM) em comparação aos estudantes da rede pública. 

No entanto, apenas observar essa correlação não oferece um diagnóstico seguro para o Estado. A identificação de que "escolas que possuem laboratórios abrigam alunos com notas maiores" não responde à pergunta central: a construção de um laboratório elevará de fato o desempenho dos estudantes, ou a presença dessa infraestrutura é apenas um reflexo (*proxy*) de que a escola está localizada em um bairro com maior arrecadação de impostos e atende a famílias estruturadas? 

A ilusão da correlação pode induzir governos a investirem bilhões em infraestruturas ou metodologias que, isoladamente, possuem pouco ou nenhum efeito causal sobre o aprendizado. A inferência causal surge como a ferramenta econométrica indispensável para transpor essa barreira. Diferentemente de modelos preditivos tradicionais (que buscam apenas prever um resultado), a modelagem causal exige um desenho rigoroso de controle de variáveis. O objetivo é criar comparações justas para estimar o Efeito Médio de um Tratamento (ATE - *Average Treatment Effect*). 

Ao isolar variáveis de confusão (como a renda da família, o histórico educacional da mãe e a região onde o aluno mora), torna-se possível extrair o ganho de nota gerado exclusivamente por um equipamento público, por uma metodologia de ensino ou pela privação material (como a fome). Apenas de posse dessa métrica, limpa de vieses de seleção, o formulador de políticas públicas pode calcular o Retorno sobre o Investimento (ROI) de cada decisão.

A proposta deste artigo é aplicar métodos modernos de inferência causal sobre as bases massivas de microdados do ENEM e do Censo Escolar da Educação Básica, relativas aos anos de 2019 a 2024. A junção dessas matrizes permite investigar em detalhes não apenas o ambiente domiciliar do candidato — mensurando matematicamente as consequências do capital cultural, do trabalho reprodutivo feminino e da pobreza extrema —, mas também o papel das instituições de ensino (públicas, federais e privadas) na mitigação ou no agravamento de tais carências. Adicionalmente, explora-se a ruptura temporal ocasionada pela pandemia de COVID-19. Utilizando o fechamento global das escolas como um experimento quase-natural, o estudo quantifica, livre de ruídos estaduais, a (in)capacidade das redes pública e privada em proteger seus alunos durante o isolamento severo.

# 2. Fundamentação Teórica e Metodológica

A transição de achados puramente correlacionais para afirmações causais em dados observacionais (onde o pesquisador não pode realizar sorteios em laboratório) exige que a estrutura analítica neutralize o viés de seleção sistemático. Em estudos de economia da educação, o maior obstáculo metodológico é que o acesso aos "tratamentos" (por exemplo, matricular-se em uma escola privada ou possuir um computador pessoal em casa) não é um evento aleatório. Esse acesso é endogenamente determinado por fatores como a renda e a instrução prévia da família do estudante.

## 2.1. O Problema Fundamental da Inferência Causal

O arcabouço metodológico deste estudo apoia-se no Paradigma Causal de Rubin, conhecido como a teoria dos Resultados Potenciais (*Potential Outcomes*). 

Para entender a intuição por trás do modelo, imagine um determinado aluno $i$. A teoria postula a existência de dois resultados latentes para ele: $Y_i(1)$, que representa a nota que este aluno obteria caso recebesse o tratamento (como ter acesso a uma biblioteca escolar), e $Y_i(0)$, a nota que ele obteria caso a escola não possuísse biblioteca. O efeito causal individual exato seria a diferença matemática entre esses dois cenários paralelos: $Y_i(1) - Y_i(0)$. 

A estatística, contudo, esbarra no que chamamos de Problema Fundamental da Inferência Causal: é fisicamente impossível observar o mesmo aluno, no mesmo exame, em ambos os estados simultaneamente. Portanto, ao invés de buscar o efeito individual, a econometria avalia o Efeito Médio do Tratamento na população analisada (ATE):

$$ ATE = E[Y_i(1) - Y_i(0)] $$

O grande perigo ocorre quando pesquisadores extraem a média de desempenho diretamente dos microdados brutos (a diferença observada simples). Essa conta básica sempre incorporará um grave viés de seleção, conforme demonstrado na decomposição abaixo:

$$ E[Y|T=1] - E[Y|T=0] = \underbrace{ATE}_{\text{Efeito Causal Puro}} + \underbrace{\{E[Y(0)|T=1] - E[Y(0)|T=0]\}}_{\text{Viés de Seleção}} $$

O "Viés de Seleção" ocorre simplesmente porque as características originais (representadas por $X$) dos alunos que recebem o tratamento costumam ser estruturalmente melhores do que as daqueles que formam o grupo de controle. Quem tem biblioteca em casa geralmente já possui mais renda. Se subtrairmos diretamente a nota de quem tem biblioteca da nota de quem não tem, o resultado estará inflado pelo dinheiro, e não apenas pelo hábito da leitura. Para isolar o ATE verdadeiro (o ganho puro da biblioteca), torna-se obrigatório condicionar a análise a um conjunto observável de variáveis de controle (covariáveis) que "fechem" esses caminhos de confusão.

## 2.2. Inverse Probability Weighting (IPW) na Prática

Para criar comparações justas e simular um Ensaio Clínico Aleatorizado (onde o tratamento é dado por sorteio) usando a base observacional do INEP, este estudo adotou a técnica de *Inverse Probability Weighting* (IPW), ou Ponderação pelo Inverso da Probabilidade.

O método IPW funciona em duas etapas. O primeiro passo é calcular o Escore de Propensão (*Propensity Score*). Esse escore nada mais é do que a probabilidade condicional de o indivíduo receber o tratamento, dadas as suas características socioeconômicas originais ($X$):

$$ e(X) = P(T=1 | X) $$

Neste artigo, regressões logísticas (modelos *Logit* via biblioteca `statsmodels` em Python) foram utilizadas para computar essas probabilidades. Se o tratamento é "estudar em uma escola particular", o algoritmo avalia a Renda, o Estado e a Escolaridade da Mãe do aluno e diz: *"A chance de alguém com esse exato perfil estar em uma escola particular é de X%"*.

Com os escores de propensão em mãos, o segundo passo é distribuir um peso estatístico para cada aluno. A genialidade da fórmula do IPW é que o aluno recebe um peso inversamente proporcional à probabilidade de ele estar no grupo em que, de fato, ele está:

$$ w_i = \frac{T_i}{e(X_i)} + \frac{1 - T_i}{1 - e(X_i)} $$

Na prática, isso significa que o algoritmo vai procurar anomalias na sociedade e lhes dar um peso gigante. Um aluno de extrema pobreza que, por algum motivo (bolsa, sorte), está matriculado em uma escola particular de elite tinha uma probabilidade baixíssima de estar lá. O modelo identifica esse aluno e multiplica a representatividade dele por 10, por exemplo. Em contrapartida, um aluno rico na escola particular (algo muito comum e provável) receberá um peso próximo a 1, não alterando muito a amostra.

O resultado prático da aplicação desses pesos ($w_i$) é a construção de uma "população sintética" ou "gêmeos estatísticos". Nessa nova população, os grupos de tratamento e controle são matematicamente forçados a terem a mesma renda, a mesma cor e as mesmas origens familiares, garantindo a permutabilidade (*exchangeability*). A regressão final de Mínimos Quadrados Ponderados (WLS) gera o ATE totalmente limpo do viés de confusão observável.

Para proteger as regressões de flutuações severas causadas por pesos explosivos (casos em que o aluno é tão atípico que seu peso seria multiplicado por 100, distorcendo toda a média nacional), aplicou-se a técnica de restrição de pesos (*clipping*). Os escores de propensão foram rigidamente limitados ao intervalo de $0.05$ a $0.95$. Com isso, o peso máximo permitido para qualquer observação é de 20x, garantindo a estabilidade e a variância correta dos intervalos de confiança.

## 2.3. Verificação de Pressupostos Causais

A credibilidade técnica de qualquer modelo IPW depende da satisfação empírica de dois pressupostos inegociáveis. Para garantir o rigor deste artigo, avaliações numéricas e visuais dessas premissas foram automatizadas em todas as análises realizadas no caderno de códigos (*Jupyter Notebook*).

O primeiro pressuposto é o da **Positividade (Suporte Comum)**. Ele dita que alunos com as mesmas características de base devem ter uma probabilidade maior que zero (e menor que 100%) de serem encontrados tanto no grupo de tratamento quanto no grupo de controle ($0 < P(T=1|X) < 1$). Caso contrário, a comparação é inviável. Na análise, essa verificação ocorreu pela plotagem das funções de Densidade de Kernel (KDE) dos escores de propensão. Se as curvas dos grupos tratados e não-tratados se sobrepõem de forma satisfatória no gráfico, prova-se que o algoritmo conseguiu encontrar correspondentes válidos nas duas pontas sociais.

A métrica suprema de sucesso da análise causal, entretanto, reside no **Balanceamento de Covariáveis**. Ele é mensurado através da Diferença Média Padronizada (SMD - *Standardized Mean Difference*). O objetivo do peso criado pelo IPW é justamente zerar as diferenças financeiras e culturais entre os grupos antes da medição final da nota. A literatura econométrica estabelece que a ponderação atinge eficácia plena quando a SMD de todas as variáveis de controle (Renda, Mãe, etc.) despenca para a faixa estreita de $|SMD| < 0.1$. Gráficos do tipo *Love Plot* (um painel que exibe a diferença bruta original e a diferença final empurrada para zero) foram exigidos no escopo da pesquisa para validar e atestar a ausência de viés prévio em todas as aferições.

## 2.4. Sensibilidade e Vieses Ocultos (O Cálculo do E-value)

Como visto, o IPW é uma ferramenta cirúrgica para anular o viés proveniente de variáveis observáveis contidas nos questionários do INEP (renda familiar, gênero, escolaridade materna, dependência administrativa da escola). No entanto, o "calcanhar de Aquiles" de estudos observacionais em economia da educação é o desafio crônico das variáveis inobserváveis. Fatores como a motivação inata do estudante, sua disciplina pessoal, talento não-mensurado ou a rede de apoio emocional em casa não constam na base de dados governamental.

Para antecipar e responder a críticas sobre o Viés de Seleção Inobservável — um fenômeno especialmente presente no ingresso via "vestibulinhos" nos Institutos Federais ou nas bolsas por mérito na rede particular —, este trabalho aplicou o cálculo do **E-value**, método desenvolvido em Harvard por Mathur & VanderWeele (2019). 

O E-value mensura quantitativamente a resiliência de um modelo. Ele responde de forma direta à seguinte dúvida: *qual deveria ser a força de associação entre um fator totalmente oculto (ex: o esforço do aluno), o tratamento e o resultado, para que a estimativa causal encontrada perdesse sua significância estatística e fosse anulada?* Ao relatar um E-value alto (por exemplo, 3.5), o pesquisador blinda matematicamente a sua análise, comprovando que um crítico precisaria encontrar uma variável oculta três vezes e meia mais influente do que a própria renda familiar para invalidar o resultado da política pública.

## 2.5. A Mecânica do Difference-in-Differences (DiD)

A mensuração do impacto exógeno gerado pela pandemia baseou-se na técnica quase-experimental de *Difference-in-Differences* (DiD) incorporando Efeitos Fixos. A pandemia de COVID-19 operou como um choque temporal externo, marcando o calendário ($Post=1$ para os dados de 2022 e $Post=0$ para a linha de base de normalidade em 2019). 

A genialidade do modelo DiD reside no fato de que ele não compara apenas quem teve aula online com quem teve aula presencial. Ele compara a *diferença da diferença*: ele avalia o espaço histórico que separava a escola pública da privada em 2019, e subtrai desse valor a distância encontrada em 2022. O resultado captura o impacto puro da externalidade (a interrupção das aulas físicas).

A regressão base do modelo DiD com controles geográficos estabeleceu-se pela seguinte formulação:

$$ Y_{it} = \beta_0 + \beta_1 Tratamento_i + \beta_2 Post_t + \beta_3 (Tratamento_i \times Post_t) + \alpha_u + \epsilon_{it} $$

Nessa equação, o estimador de interesse causal é o coeficiente interativo $\beta_3$, que captura o "choque" divergente gerado pela pandemia sobre o grupo vulnerável. A inserção do termo $\alpha_u$ absorve as variâncias estruturais (Efeitos Fixos) referentes às Unidades Federativas (os 27 Estados Brasileiros). Ao condicionar a regressão pelo termo `C(SG_UF_ESC)`, purga-se a heterogeneidade macro-geográfica, garantindo que a diferença nas datas de reabertura das escolas de São Paulo ou do Amazonas não criem distorções no coeficiente nacional do fechamento escolar.
