# 1. Introdução

A formulação de políticas públicas educacionais no Brasil baseia-se, com frequência, em estatísticas descritivas que delineiam o abismo de desempenho entre diferentes recortes socioeconômicos. Sabidamente, alunos oriundos de famílias de alta renda e matriculados na rede privada de ensino apresentam resultados consistentemente superiores no Exame Nacional do Ensino Médio (ENEM) em comparação aos estudantes da rede pública. Contudo, a mera correlação entre essas variáveis não oferece uma diretriz acionável para o Estado. A identificação de que "escolas com biblioteca possuem notas maiores" falha em responder se a construção de uma nova biblioteca elevará o desempenho dos alunos ou se, inversamente, a presença da biblioteca atua apenas como uma variável substituta (*proxy*) para escolas inseridas em bairros historicamente mais ricos e estruturados.

A inferência causal surge como a ferramenta econométrica necessária para transpor a barreira da correlação. Diferentemente de modelos preditivos que buscam maximizar o ajuste aos dados, a modelagem causal exige a imposição de um desenho rigoroso de controle para estimar o Efeito Médio de um Tratamento (ATE - *Average Treatment Effect*). Ao isolar variáveis de confusão (como o background familiar do estudante), torna-se possível extrair o ganho marginal gerado exclusivamente por um equipamento público, por uma metodologia de ensino ou pela privação material. Apenas com posse dessa métrica livre de viés o formulador de políticas pode calcular o Retorno sobre o Investimento (ROI) de alocações orçamentárias concorrentes.

A proposta deste artigo é aplicar métodos de inferência causal sobre as bases de microdados do ENEM e do Censo Escolar da Educação Básica relativas aos anos de 2019 a 2024. A junção dessas matrizes em larga escala permite escrutinar não apenas o ambiente domiciliar do candidato — mensurando as consequências do capital cultural, do trabalho reprodutivo feminino e da extrema pobreza —, mas também o papel das instituições de ensino na mitigação ou no agravamento de tais carências. Adicionalmente, explora-se a ruptura temporal ocasionada pela pandemia de COVID-19, tratando o fechamento global das escolas como um experimento quase-natural para quantificar a resiliência das redes pública e privada diante do isolamento severo.

# 2. Fundamentação Teórica e Metodológica

Para que a transição de achados correlacionais para alegações causais seja válida em dados observacionais, a estrutura analítica deve neutralizar o viés de seleção sistemático. Nos estudos de economia da educação, o maior ofensor metodológico reside no fato de que o acesso aos "tratamentos" (ex: estudar em uma escola privada ou possuir um computador pessoal) não ocorre de maneira aleatória, sendo endogenamente determinado pela renda e instrução familiar.

## 2.1. Causalidade versus Correlação e o Viés de Seleção

O Paradigma Causal de Rubin baseia-se na teoria dos Resultados Potenciais (*Potential Outcomes*). Para um dado aluno $i$, postula-se a existência de dois resultados latentes: $Y_i(1)$, a nota que ele obteria se recebesse o tratamento (ex: acesso a um laboratório), e $Y_i(0)$, a nota caso não o recebesse. O efeito causal individual seria a diferença estrita $Y_i(1) - Y_i(0)$. Como a estatística sofre do Problema Fundamental da Inferência Causal — onde é impossível observar o mesmo indivíduo em ambos os estados simultaneamente —, avalia-se o Efeito Médio do Tratamento na população (ATE):

$$ ATE = E[Y_i(1) - Y_i(0)] $$

Quando se extrai a média de desempenho diretamente dos microdados do ENEM (a diferença observada simples), a equação incorpora um viés de seleção:

$$ E[Y|T=1] - E[Y|T=0] = \underbrace{ATE}_{\text{Efeito Real}} + \underbrace{\{E[Y(0)|T=1] - E[Y(0)|T=0]\}}_{\text{Viés de Seleção}} $$

O viés de seleção ocorre porque as características basais ($X$) dos alunos que recebem o tratamento são estruturalmente divergentes daquelas dos alunos no grupo de controle. Para isolar o ATE verdadeiro, torna-se mandatório condicionar a análise a um conjunto observável de covariáveis que encerre os caminhos de confusão apontados por um Grafo Acíclico Direcionado (DAG).

## 2.2. Inverse Probability Weighting (IPW) e o Ponderamento de Amostras

Para simular um Ensaio Clínico Aleatorizado (RCT) usando a base observacional do INEP, este estudo adotou a técnica de *Inverse Probability Weighting* (IPW). O processo inicia-se com a estimação do Escores de Propensão (*Propensity Score*), definido como a probabilidade condicional de o indivíduo receber o tratamento dadas suas características pré-tratamento $X$:

$$ e(X) = P(T=1 | X) $$

A regressão logística (Logit) foi empregada para computar tais probabilidades. Com os escores em mãos, cada observação recebe um peso inversamente proporcional à probabilidade de ter recebido o tratamento que, de fato, recebeu:

$$ w_i = \frac{T_i}{e(X_i)} + \frac{1 - T_i}{1 - e(X_i)} $$

Ao aplicar o peso $w_i$ sobre as amostras, o modelo inflaciona estatisticamente a importância dos "indivíduos improváveis" — como o aluno de extrema pobreza matriculado em uma escola da rede privada ou o aluno rico no ensino estadual. O resultado prático é a construção de uma pseudo-população onde o Tratamento ($T$) e as Covariáveis ($X$) tornam-se ortogonais, garantindo a permutabilidade (*exchangeability*). A regressão final de Mínimos Quadrados Ponderados (WLS) gera, portanto, o ATE expurgado do viés de confusão observável.

Para proteger as médias de flutuações severas causadas por pesos explosivos de *outliers*, aplicou-se a restrição de *clipping* simétrico aos escores de propensão, limitando-os ao intervalo de $0.05$ a $0.95$. 

## 2.3. Validação dos Pressupostos Causais

A credibilidade do modelo IPW depende da satisfação empírica de dois pressupostos inegociáveis, cujas avaliações visuais integram os resultados desta pesquisa.

O pressuposto da **Positividade (Suporte Comum)** dita que alunos com as mesmas características devem ter probabilidade não-nula de estarem tanto no grupo de tratamento quanto no controle ($0 < P(T=1|X) < 1$). Na análise, essa verificação ocorreu pela sobreposição das funções de Densidade de Kernel (KDE) dos escores de propensão. Se as curvas dos grupos tratados e não-tratados não se sobrepõem adequadamente, o modelo perde validade externa.

A métrica principal de sucesso do pareamento foi o **Balanceamento de Covariáveis**, medido através da Diferença Média Padronizada (SMD). A literatura estabelece que a ponderação atinge eficácia plena quando a SMD das variáveis de controle restringe-se à faixa $|SMD| < 0.1$. Gráficos do tipo *Love Plot* acompanham as regressões do estudo para documentar o achatamento do viés pré e pós-ajuste de peso.

## 2.4. Sensibilidade e o E-value

O IPW anula apenas o viés proveniente de variáveis observáveis contidas na base do INEP (renda, gênero, escolaridade da mãe). Modelos em economia da educação enfrentam o desafio crônico das variáveis inobserváveis (como motivação inata do aluno, suporte emocional e talento não-mensurado). 

Para responder às potenciais críticas de Viés de Seleção Inobservável — especialmente no ingresso via "vestibulinhos" nos Institutos Federais —, este trabalho aplicou o cálculo do **E-value** (Mathur & VanderWeele, 2019). O E-value mensura quantitativamente qual deveria ser a força de associação entre um fator omitido, o tratamento e o resultado, para que a estimativa causal do ATE perdesse sua significância e fosse arrastada a zero. A métrica confere um grau de resiliência matemática às conclusões institucionais obtidas no estudo.

## 2.5. Difference-in-Differences (DiD)

A mensuração do impacto exógeno gerado pela pandemia baseou-se na técnica de *Difference-in-Differences* (DiD) incorporando Efeitos Fixos. A pandemia de COVID-19 operou como o fator de tempo ($Post=1$ para 2022 e $Post=0$ para a linha de base em 2019). Diferentes grupos (ex: escola pública e escola privada) sofreram o tratamento de forma assimétrica.

A regressão base do modelo de DiD com efeitos fixos geográficos estabeleceu-se como:

$$ Y_{it} = \beta_0 + \beta_1 Tratamento_i + \beta_2 Post_t + \beta_3 (Tratamento_i \times Post_t) + \alpha_u + \epsilon_{it} $$

O estimador de interesse causal é o coeficiente interativo $\beta_3$, que captura o "choque" divergente gerado pela interrupção das atividades de ensino. A inserção do termo $\alpha_u$ absorve as variâncias estruturais imóveis no tempo (Efeitos Fixos) referentes às Unidades Federativas, purgando a heterogeneidade macro-geográfica do modelo.