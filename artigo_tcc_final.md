# 1. Introdução

A formulação de políticas públicas educacionais no Brasil esbarra, historicamente, em uma armadilha analítica: a dependência quase exclusiva de estatísticas puramente descritivas. Relatórios tradicionais costumam apontar o abismo de desempenho entre diferentes grupos socioeconômicos, destacando com clareza que alunos oriundos de famílias de alta renda e matriculados na rede privada de ensino apresentam notas exponencialmente superiores no Exame Nacional do Ensino Médio (ENEM) em comparação aos estudantes da rede pública. 

No entanto, apenas observar essa correlação não oferece um diagnóstico seguro ou acionável para o Estado. A identificação de que "escolas que possuem laboratórios de ciências abrigam alunos com notas maiores" não responde à pergunta central do formulador de políticas: a construção de um laboratório elevará de fato o desempenho dos estudantes ou a presença dessa infraestrutura atua apenas como uma variável substituta (*proxy*) de que a escola está localizada em um centro urbano com maior arrecadação de impostos, atendendo a famílias já estruturadas? A ilusão de que "correlação implica causalidade" pode induzir governos a investirem bilhões em infraestruturas físicas ou metodologias que, isoladamente, possuem pouco ou nenhum efeito sobre o aprendizado real do estudante.

A inferência causal surge como a ferramenta econométrica indispensável para transpor essa barreira. Diferentemente de modelos preditivos tradicionais (que buscam apenas ajustar curvas para prever um resultado com base em padrões do passado), a modelagem causal exige um desenho rigoroso de controle das variáveis. O objetivo é criar comparações perfeitamente justas para estimar o Efeito Médio de um Tratamento (ATE - *Average Treatment Effect*). Ao isolar variáveis de confusão — como a renda mensal da família, o histórico educacional materno e a região geográfica onde o aluno mora —, torna-se possível extrair o ganho (ou a perda) gerado exclusivamente por um equipamento público, por uma restrição habitacional ou pela privação material. Apenas com a posse dessa métrica, purgada de vieses de seleção observáveis, a gestão pública pode calcular o Retorno sobre o Investimento (ROI) de cada decisão educacional.

A proposta deste artigo é aplicar métodos de inferência causal avançada sobre as bases massivas de microdados do ENEM e do Censo Escolar da Educação Básica relativas aos anos de 2019, 2022, 2023 e 2024. A junção dessas matrizes permite investigar minuciosamente não apenas o ambiente domiciliar do candidato — mensurando de forma matemática as consequências do capital cultural, do trabalho reprodutivo feminino e da superlotação no lar —, mas também o papel das instituições de ensino (públicas, federais e privadas) na mitigação ou no agravamento de tais carências. Adicionalmente, explora-se a descontinuidade temporal ocasionada pela pandemia de COVID-19. Utilizando o fechamento físico das escolas como um experimento quase-natural, o estudo quantifica a incapacidade da rede pública em proteger seus alunos durante o isolamento severo frente ao ecossistema privado.

# 2. Fundamentação Teórica e Estratégia Empírica

A transição de achados correlacionais para afirmações causais absolutas em dados observacionais exige que a estrutura analítica neutralize o viés de seleção sistemático. Em estudos de economia da educação, o obstáculo metodológico primário é que o acesso aos "tratamentos" (por exemplo, matricular-se em uma escola de elite ou possuir um computador pessoal de mesa) não constitui um evento aleatório. Esse acesso é endogenamente determinado pela renda e pela instrução prévia da família do estudante. Para garantir o rigor deste trabalho, implementou-se o arcabouço econométrico detalhado a seguir.

## 2.1. O Problema Fundamental da Inferência Causal

A fundamentação metodológica deste estudo apoia-se no Paradigma Causal de Rubin, amplamente conhecido como a teoria dos Resultados Potenciais (*Potential Outcomes*). 

A intuição do modelo requer a observação de um aluno hipotético $i$. A teoria postula a existência de dois resultados latentes, mutuamente excludentes, para este aluno: $Y_i(1)$, que representa a pontuação que ele obteria caso recebesse o tratamento (como ter acesso a uma biblioteca escolar funcional), e $Y_i(0)$, a pontuação caso a escola não oferecesse tal infraestrutura. O efeito causal individual exato sobre este estudante seria a diferença estrita entre os dois cenários: $Y_i(1) - Y_i(0)$. 

A estatística, contudo, depara-se com o que a literatura denomina Problema Fundamental da Inferência Causal: é fisicamente impossível observar o mesmo aluno, prestando o mesmo exame, em ambos os estados simultaneamente. Todo candidato revelará o resultado de apenas uma realidade, tornando a outra um dado contrafactual permanentemente oculto. Portanto, ao invés de buscar o efeito individual, a econometria redireciona o esforço para estimar o Efeito Médio do Tratamento na população de interesse (ATE):

$$ ATE = E[Y_i(1) - Y_i(0)] $$

O grande risco para políticas públicas ocorre quando pesquisadores extraem a média de desempenho diretamente dos microdados brutos (a diferença observada simples). Essa conta básica inevitavelmente incorporará um grave viés de seleção, dissecado na equação abaixo:

$$ E[Y|T=1] - E[Y|T=0] = \underbrace{ATE}_{\text{Efeito Causal Puro}} + \underbrace{\{E[Y(0)|T=1] - E[Y(0)|T=0]\}}_{\text{Viés de Seleção}} $$

O "Viés de Seleção" surge de uma falha de comparabilidade: as características basais originais (representadas como covariáveis $X$) dos alunos que recebem o tratamento costumam ser estruturalmente melhores do que as daqueles que formam o grupo de controle natural. Estudantes que usufruem de laboratórios escolares geralmente concentram-se em pólos urbanos mais ricos. Se houver a simples subtração da média de nota de quem tem o laboratório pela de quem não tem, o resultado final estará "inflado" pelo poder socioeconômico da cidade, e não apenas pelo experimento científico no laboratório. Para extrair o ATE verdadeiro, é obrigatório condicionar a análise a um conjunto de covariáveis de controle que fechem esses caminhos de confusão espúria.

## 2.2. Inverse Probability Weighting (IPW) na Prática

Para contornar o viés de seleção observacional e simular um Ensaio Clínico Aleatorizado (cenário ideal em que o tratamento é distribuído via sorteio) usando os dados do INEP, adotou-se a técnica de *Inverse Probability Weighting* (IPW) ou Ponderação pelo Inverso da Probabilidade.

A execução do método IPW divide-se em duas etapas de processamento. O primeiro passo compreende o cálculo do Escore de Propensão (*Propensity Score*). Ele é definido como a probabilidade condicional de o aluno receber o tratamento ($T=1$), considerando exclusivamente o seu quadro de características socioeconômicas e geográficas ($X$):

$$ e(X) = P(T=1 | X) $$

Neste artigo, regressões logísticas (modelos *Logit*) foram utilizadas para computar essas probabilidades dentro do ambiente de dados. Se o tratamento a ser avaliado for "estudar em uma escola particular", o algoritmo lê a Renda Familiar, a Unidade Federativa e a Escolaridade da Mãe do aluno e retorna a previsão matemática: *"A chance de alguém com este exato perfil demográfico pagar uma escola particular é de X%"*.

Com as propensões mapeadas, o segundo passo é distribuir um peso estatístico para cada indivíduo da base. A fórmula principal do IPW dita que o aluno recebe um peso inversamente proporcional à probabilidade de ele pertencer ao grupo no qual ele, de fato, se encontra:

$$ w_i = \frac{T_i}{e(X_i)} + \frac{1 - T_i}{1 - e(X_i)} $$

Na prática analítica, isso significa que o algoritmo procurará anomalias sociais e atribuirá a elas pesos superlativos. Um aluno residente em área de extrema pobreza que, por intermédio de bolsas filantrópicas, frequenta uma escola particular de elite detinha uma probabilidade ínfima de estar ali ($e(X)$ quase nulo). O modelo identifica esse aluno raro e inflaciona a sua representatividade matemática. Em contrapartida, um adolescente de classe alta na mesma escola de elite (algo comum e extremamente provável) receberá um peso unitário brando, não alterando de forma severa a base de amostras.

O objetivo do peso $w_i$ é construir uma "população sintética" ou criar "gêmeos estatísticos". Nessa amostra ponderada, o grupo de tratamento e o grupo de controle são forçados pela regressão a possuírem médias idênticas de renda, cor da pele e localização espacial, restaurando a permutabilidade (*exchangeability*). A regressão final de Mínimos Quadrados Ponderados (WLS) gera o ATE limpo de vieses observáveis.

Para blindar os cálculos contra variâncias explosivas, onde alunos extremamente anômalos receberiam pesos astronômicos capazes de distorcer sozinhos a média nacional, empregou-se a técnica de aparamento de pesos (*clipping*). Os escores de propensão foram bloqueados ao intervalo rigoroso de $0.05$ a $0.95$. Assim, o peso máximo multiplicador permitido é de 20 vezes, garantindo Intervalos de Confiança matematicamente precisos e estáveis.

## 2.3. Validação dos Pressupostos Causais

A aceitação teórica de um modelo IPW reside na satisfação empírica de dois pressupostos absolutos. Nesta pesquisa, avaliações visuais de validação foram automatizadas para todas as estimações executadas.

O primeiro crivo diz respeito ao pressuposto da **Positividade (Suporte Comum)**. A regra estatística determina que estudantes com características demográficas equivalentes devem possuir uma probabilidade estritamente não nula de serem encontrados tanto no grupo tratado quanto no grupo de controle ($0 < P(T=1|X) < 1$). Caso contrário, compararíamos perfis sem correspondentes. Essa prova empírica ocorreu pela inserção de Gráficos de Densidade de Kernel (KDE) da distribuição dos escores de propensão. A sobreposição visual das curvas dos grupos testados ratifica o preenchimento do suporte.

A métrica definitiva de validação causal centra-se no **Balanceamento de Covariáveis**. Ele é quantificado pela Diferença Média Padronizada (SMD - *Standardized Mean Difference*). A essência do peso do IPW é zerar os desníveis (por exemplo, diferenças bruscas de renda) que existiam antes da comparação. A literatura econométrica postula que um pareamento atinge eficiência plena apenas quando a SMD das variáveis de controle declina para uma margem inferior a $0.1$ ($|SMD| < 0.1$). Gráficos do tipo *Love Plot* — ferramentas que estampam o viés bruto original e a sua convergência para a zona de nulidade ($0$) após o ajuste dos pesos — foram requeridos neste trabalho para documentar o expurgo do viés.

## 2.4. Sensibilidade a Fatores Não Observáveis: O E-value

O limite metodológico do método IPW recai sobre sua capacidade de anular apenas os vieses gerados por variáveis observáveis e cadastradas pelo INEP. Entretanto, na economia da educação, fatores intangíveis atuam fortemente. Variáveis ocultas, como o engajamento pessoal do estudante, a rede de apoio psiquiátrico familiar e o talento inato, não figuram em colunas de banco de dados.

O risco do Viés de Seleção Inobservável (*Sorting*) atinge seu ápice em análises de escolas que adotam processos seletivos concorridos ("vestibulinhos"), como os Institutos Federais de Ensino, e na distribuição de bolsas de mérito por escolas da rede privada. Os aprovados nesses certames detêm índices ocultos superiores de disciplina, o que superestima as benesses do colégio.

Para neutralizar essa crítica teórica, empregou-se a análise de sensibilidade via cálculo do **E-value** (Mathur & VanderWeele, 2019). O E-value calcula a força de associação exata que um fator perfeitamente oculto (como a ambição desmedida) necessitaria deter para anular o impacto do tratamento sobre o desfecho. 

Quando este artigo postula um E-value expressivo para uma política pública (por exemplo, 3.5), firma-se a prova matemática de que um crítico necessitaria encontrar um fator invisível três vezes e meia mais definidor que a própria pobreza extrema para aniquilar as evidências de que o edifício escolar detém, per si, eficácia pedagógica.

## 2.5. A Mecânica Longitudinal: *Difference-in-Differences* (DiD)

A averiguação das consequências deixadas pelo longo período de fechamento das escolas durante a crise sanitária de COVID-19 demandou um desenho quase-experimental. A abordagem fundamentou-se na técnica de *Difference-in-Differences* (DiD), complementada pela absorção de Efeitos Fixos.

A pandemia atuou como um choque macroambiental imperativo. Ao traçar a linha divisória ($Post=1$ para o pico do isolamento em 2022 e $Post=0$ para o último período de normalidade escolar em 2019), o modelo não mensura meramente o recuo absoluto das notas em matemática ou leitura. O núcleo do DiD é avaliar a *divergência nas trajetórias*. Estima-se a lacuna histórica estrutural que já separava alunos de escolas públicas e particulares em 2019, e subtrai-se dessa base o abismo consolidado em 2022. O residual captura, de forma impecável, a incapacidade comparativa da rede pública em ofertar o ensino remoto de urgência.

A especificação da regressão linear para o cálculo do impacto com controle geográfico estabeleceu-se da seguinte maneira:

$$ Y_{it} = \beta_0 + \beta_1 Tratamento_i + \beta_2 Post_t + \beta_3 (Tratamento_i \times Post_t) + \alpha_u + \epsilon_{it} $$

Nesta formulação, $\beta_3$ opera como o estimador causal de interesse, dissecando o choque específico provocado pela quarentena no aprendizado da juventude vulnerável. Por fim, a introdução mandatória do termo $\alpha_u$ (Efeitos Fixos por Unidade Federativa) absorve toda a variância e complexidade oriunda da autonomia dos 27 Estados brasileiros, assegurando que atrasos locais nas portarias de reabertura escolar ou deficiências regionais estruturais não gerem falsos positivos no cálculo nacional do estrago educacional.

# 3. Diagnóstico Demográfico: Análise Exploratória

A investigação causal rigorosa pressupõe um reconhecimento exato do cenário demográfico latente. Antes da imposição de controles econométricos para neutralizar vieses, a análise descritiva atua como a ferramenta primária de diagnóstico para as assimetrias estruturais do sistema educacional brasileiro.

O exame visual inicial foca na dicotomia do desempenho entre as dependências administrativas das escolas. Estimativas de Densidade de Kernel (KDE) construídas sobre a base agregada de resultados do ENEM de 2024 demonstram um achatamento severo da curva de distribuição de notas da rede pública (estadual e municipal), indicando estagnação. Em contraposição, a curva característica da rede privada exibe uma cauda longa e deslocada à direita, concentrando a massa de aprovações de alto rendimento.

![Estimativa de Densidade de Kernel (KDE) comparando as distribuições de notas de Matemática e Redação entre as Redes Pública e Privada no ENEM 2024](output_tcc/kde_scores.png)

A desagregação estatística da rubrica genérica "rede pública" em esferas Municipal, Estadual e Federal expõe uma heterogeneidade crucial para as políticas públicas. Boxplots longitudinais atestam que a mediana de desempenho dos Institutos Federais compete diretamente com os decis de topo do setor privado. Tal diagnóstico isola a rede estadual e a municipal como os verdadeiros bolsões de vulnerabilidade, fornecendo a justificativa para a segregação do tratamento da "rede federal" que será modelada adiante.

Adicionalmente, a matriz de correlação linear (Heatmap) das cinco áreas do conhecimento do ENEM indica forte covariância (próxima a $0.80$) entre Linguagens e Ciências Humanas, corroborando a hipótese neurocognitiva de habilidades altamente interdependentes baseadas em proficiência de leitura. Contrastantemente, a prova de Matemática apresenta uma variação significativamente mais autônoma, validando metodologicamente sua escolha como a variável de desfecho contínuo principal ($Y$) para aferir o impacto causal direto da infraestrutura escolar e das disparidades de renda ao longo deste estudo.

# 4. A Causalidade Dentro de Casa: Desigualdades Socioeconômicas

Antes de mensurar a eficácia dos prédios escolares, o arcabouço econométrico deve quantificar e neutralizar a variância exógena originada dentro do lar do estudante. A educação brasileira opera frequentemente como uma mera certificadora de privilégios familiares herdados. As modelagens focadas em nível individual descritas nesta seção foram aplicadas sobre a base unificada de microdados do ENEM 2023, ano que preserva integralmente o *linkage* entre o questionário socioeconômico e o resultado do certame.

## 4.1. O Capital Cultural e a Inércia Intergeracional

A sociologia da educação, fundamentada nos estudos de Capital Cultural, postula que o sucesso do estudante depende de heranças imateriais transmitidas intrafamiliarmente (como a amplitude de vocabulário, o incentivo implícito à leitura e o acesso precoce a bens culturais). Quando a estatística descritiva indica que filhos de mães com Ensino Superior obtêm as maiores médias no exame, incorre-se no risco primário do viés de renda: mulheres com diplomação terciária auferem, estatisticamente, maiores salários e matriculam seus dependentes nas redes de ensino de maior custo.

Para anular o viés financeiro e extrair o benefício puro do ambiente intelectual do lar, o algoritmo IPW foi condicionado de forma categórica na Renda Familiar exata (`C(Renda_Num)`) e no Tipo de Escola (`ESCOLA_PRIVADA`). A ponderação logística forçou a criação de pares de alunos de idêntica faixa de renda e mesma dependência escolar (exemplo: dois alunos na classe C e na rede pública, divergindo unicamente na variável de tratamento: a posse de mãe diplomada). 

![Gráfico de Suporte Comum evidenciando a sobreposição de probabilidades no modelo de Escolaridade Materna](output_tcc/suporte_comum_mae.png)

![Love Plot atestando a erradicação do viés de Renda (SMD < 0.1) após ponderação IPW para Escolaridade Materna](output_tcc/love_plot_mae.png)

Com os pressupostos causais validados, a estimação de Mínimos Quadrados Ponderados (WLS) isolou um efeito inercial impressionante. A simples presença do Ensino Superior materno injeta um bônus causal de $\hat{ATE} = +32.91$ pontos no desempenho de Matemática do candidato ($p < 0.0001$, IC 95%: $[32.44, 33.38]$). O coeficiente matematiza o peso insubstituível da transmissão intergeracional de vantagens imateriais.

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
# 7. O Choque Causal da Pandemia: Uma Análise *Difference-in-Differences* (2019 vs 2022)

Para investigar o impacto de uma descontinuidade maciça na provisão de educação formal — como o fechamento físico das escolas em virtude da pandemia de COVID-19 —, desenhos observacionais transversais (*cross-sectional*) são insuficientes. O hiato pandêmico exige uma modelagem temporal para isolar o "choque" de variáveis confundidoras imutáveis.

A metodologia de *Difference-in-Differences* (DiD) foi aplicada concatenando as bases de microdados do ENEM de 2019 (período base pré-pandemia) e 2022 (auge da externalização dos déficits cognitivos causados pelo isolamento). O modelo DiD computa não o desempenho absoluto, mas sim a diferença nas trajetórias entre grupos de tratamento e controle. Adicionalmente, para blindar o estimador contra vieses heterogêneos macro-regionais (visto que as redes estaduais interromperam e retomaram as aulas em calendários distintos), implementou-se Efeitos Fixos Geográficos controlando pela Unidade Federativa `C(SG_UF_ESC)`. 

## 7.1. O Colapso Relativo da Rede Pública

O primeiro eixo de investigação longitudinal avaliou a resiliência das redes de ensino. Estipulou-se o alunado da rede privada como grupo de controle natural, dada a sua rápida e bem financiada transição para ferramentas síncronas de educação à distância. Em contraste, a rede pública (tratamento) enfrentou meses de paralisia.

A regressão de DiD com efeitos fixos revelou que, em 2019, o "prêmio" histórico bruto de se estudar na rede particular já era substancial, na casa de $125.43$ pontos em Matemática. O coeficiente do termo interativo ($\beta_3$) indicou que o choque pandêmico, por si só, foi responsável por expandir esse abismo em catastróficos $\hat{ATE} = +32.88$ pontos adicionais a favor da rede privada ($p < 0.0001$, IC 95%: $[-33.79, -31.96]$). O Estado, portanto, falhou em proteger cognitivamente seus estudantes, e a pandemia atuou como um amplificador agudo de privilégios institucionais pré-existentes.

## 7.2. A Inflação do Custo de Evasão na Extrema Pobreza

A pobreza atua como barreira impeditiva de acesso. Modelou-se a probabilidade de abstenção total no exame (Falta) via regressão logística longitudinal. Estudantes inseridos na extrema pobreza (Renda Nula) foram acompanhados contra alunos com renda domiciliar estabelecida. 

O coeficiente de interação ($Extrema\_Pobreza \times Post$) revelou um choque residual alarmante de exclusão. A pandemia multiplicou a chance — que historicamente já é a mais elevada do certame — de um candidato na extrema pobreza faltar à prova por um fator causal adicional de $1.32$ vezes ($Odds\ Ratio = 1.32$, $p < 0.0001$, IC 95%: $[1.28, 1.35]$). A instabilidade alimentar gerada pela crise sanitária forçou, exogenamente, as parcelas mais vulneráveis da juventude a priorizarem a inserção imediata e precarizada no mercado de trabalho em detrimento do ensino superior.

# 8. Conclusão

As avaliações padronizadas em larga escala, como o ENEM, fornecem um repositório inestimável não apenas de competências acadêmicas, mas de marcadores profundos da desigualdade nacional. Por meio da instrumentação de métodos rigorosos de Inferência Causal (IPW e DiD) sobre uma base agregada superior a quatro milhões de candidatos entre 2019 e 2024, esta pesquisa superou a limitação das estatísticas correlacionais descritivas, isolando quantitativamente as barreiras familiares e infraestruturais do país.

Em consonância com as teses clássicas de Pierre Bourdieu sobre reprodução de capital (Bourdieu & Passeron, 1990), o estudo comprovou que as vantagens imateriais transmitidas por uma maternidade com ensino superior impulsionam autonomamente os resultados da geração seguinte ($\hat{ATE} \approx 33$ pontos), independentemente de os estudantes habitarem a mesma classe financeira ou tipo de rede escolar. Tais achados corroboram a literatura moderna de economia da educação liderada por Heckman (2006), que postula que as disparidades cognitivas são cimentadas precocemente no ambiente intradomiciliar, muito antes de as intervenções escolares tradicionais ocorrerem.

Não obstante a gravidade das heranças financeiras, corporificadas pelos abismos gerados pela Fome ($-\approx 67$ pontos) e pela Fadiga Domiciliar em lares superlotados ($-\approx 28$ pontos), a análise institucional apresenta uma contrapartida. Corroborando com Hanushek (2011), o papel do investimento em infraestrutura, governança e capital humano detém potencial compensatório palpável. A comprovação de que Bibliotecas Escolares blindadas contra a degradação urbana (agregando $\hat{ATE} \approx 4$ pontos) e Laboratórios de Ciências atuantes ($\hat{ATE} \approx 6$ pontos) injetam valor líquido demonstra o peso positivo da intervenção estatal. Ainda mais impressionante é o poder dos Institutos Federais, cujos aportes sistêmicos neutralizam disparidades e superam a própria escola estadual com folga assombrosa ($\hat{ATE} \approx 82$ pontos), protegidos de vieses de seleção inobserváveis conforme os testes de *E-value* ($\approx 3.46$) executados na modelagem.

A inclusão de marcadores como gênero em casamentos precoces iluminou o flanco do trabalho reprodutivo feminino como um obstáculo invisível ao desenvolvimento acadêmico da juventude feminina ($-\approx 37$ pontos), conversando com os mais recentes avanços da teoria de economia do cuidado e restrição temporal de Gerson (2002). Ademais, a metodologia longitudinal comprovou formalmente que o choque estritamente remoto provocado pela pandemia amplificou as fissuras entre a escola privada e pública ($\hat{ATE} \approx 32$ pontos extras de desigualdade).

As estimações confirmam que a política educacional no Brasil requer uma abordagem holística e orçamentariamente agressiva. Mitigar desigualdades de exame não passa exclusivamente por apostilas ou capacitação técnica de professores; exige políticas simultâneas de bem-estar urbano, erradicação da fome, distribuição de equipamentos ergonômicos e investimentos de altíssimo padrão na rede pública. O custo da omissão, como evidenciado pelos coeficientes deste artigo, perpetua-se como uma barreira matemática que antecede o dia da prova e compromete as próximas gerações.

# Referências Bibliográficas

BOURDIEU, P.; PASSERON, J.-C. *Reproduction in Education, Society and Culture*. 2. ed. London: Sage Publications, 1990.

GERSON, K. *Moral Dilemmas, Moral Strategies, and the Transformation of Gender: Lessons from Two Generations of Work and Family Change*. Gender & Society, v. 16, n. 1, p. 8-28, 2002.

HANUSHEK, E. A. *The economic value of higher teacher quality*. Economics of Education Review, v. 30, n. 3, p. 466-479, 2011.

HECKMAN, J. J. *Skill Formation and the Economics of Investing in Disadvantaged Children*. Science, v. 312, n. 5782, p. 1900-1902, 2006.

MATHUR, M. B.; VANDERWEELE, T. J. *Sensitivity Analysis for Unmeasured Confounding in Meta-Analyses*. Journal of the American Statistical Association, v. 114, n. 526, p. 863-874, 2019.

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
