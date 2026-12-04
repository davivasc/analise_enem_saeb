# 1. Introdução

A formulação de políticas educacionais no Brasil costuma se basear em estatísticas descritivas que mostram as diferenças de notas entre alunos ricos e pobres. Sabemos que estudantes de alta renda, matriculados em escolas particulares, têm resultados melhores no Exame Nacional do Ensino Médio (ENEM) do que os alunos de escolas públicas. No entanto, apenas observar essa correlação não ajuda o Estado a tomar decisões práticas. Saber que "escolas com biblioteca têm alunos com notas maiores" não responde à pergunta real: construir uma biblioteca vai melhorar as notas, ou a biblioteca é apenas um reflexo de que a escola fica em um bairro mais rico?

Para ir além da simples correlação, utilizamos a inferência causal. Diferente de modelos que apenas preveem resultados, a modelagem causal exige um controle rigoroso para estimar o Efeito Médio de um Tratamento (ATE - *Average Treatment Effect*). Ao isolar fatores que confundem os dados, como a renda e a escolaridade da família, conseguimos medir o ganho real de uma política pública, seja ela a construção de um laboratório ou a distribuição de computadores. Com dados livres de viés, é possível calcular com precisão o retorno sobre o investimento educacional.

O objetivo deste artigo é aplicar métodos de inferência causal aos microdados do ENEM e do Censo Escolar entre 2019 e 2024. A união dessas bases de dados permite analisar não só o ambiente domiciliar do estudante (medindo o impacto da educação da mãe, da pobreza extrema e do trabalho doméstico feminino), mas também o efeito real das escolas para piorar ou melhorar essas condições. Além disso, utilizamos o fechamento das escolas durante a pandemia de COVID-19 como um experimento natural para medir, matematicamente, como o ensino público e o privado lidaram com o isolamento.

# 2. Fundamentação Teórica e Metodológica

Para que conclusões causais sejam válidas em dados observacionais (onde não podemos fazer sorteios como em um laboratório), precisamos eliminar o viés de seleção. Na educação, o maior problema metodológico é que o acesso a melhorias, como estudar em escola particular ou ter um computador, não é aleatório: ele depende da renda da família.

## 2.1. Causalidade, Correlação e Viés de Seleção

O modelo de causalidade de Rubin baseia-se na ideia de Resultados Potenciais (*Potential Outcomes*). Para um aluno $i$, existem dois resultados teóricos: $Y_i(1)$, a nota que ele tiraria se recebesse o tratamento (exemplo: acesso a um laboratório), e $Y_i(0)$, a nota se ele não recebesse. O efeito causal seria a diferença $Y_i(1) - Y_i(0)$. Como não podemos observar a mesma pessoa nos dois cenários ao mesmo tempo (Problema Fundamental da Inferência Causal), calculamos o Efeito Médio na população (ATE):

$$ ATE = E[Y_i(1) - Y_i(0)] $$

Quando calculamos a diferença de médias diretamente nos dados do ENEM, o resultado vem contaminado pelo viés de seleção:

$$ E[Y|T=1] - E[Y|T=0] = \underbrace{ATE}_{\text{Efeito Real}} + \underbrace{\{E[Y(0)|T=1] - E[Y(0)|T=0]\}}_{\text{Viés de Seleção}} $$

Esse viés ocorre porque os alunos que têm acesso ao laboratório já possuem vantagens prévias (como maior renda) em relação aos que não têm. Para encontrar o verdadeiro ATE, é obrigatório controlar a análise usando variáveis observáveis que fechem esses caminhos de confusão.

## 2.2. O Método de IPW (Inverse Probability Weighting)

Para simular um experimento justo usando os dados do INEP, adotamos a técnica de Ponderação pelo Inverso da Probabilidade (IPW). O primeiro passo é calcular o Escore de Propensão (*Propensity Score*), que é a probabilidade de o aluno receber o tratamento com base em suas características originais $X$:

$$ e(X) = P(T=1 | X) $$

Utilizamos regressões logísticas (Logit) para calcular essas probabilidades. Com isso, cada aluno recebe um peso estatístico que é inversamente proporcional à chance dele estar no grupo em que realmente está:

$$ w_i = \frac{T_i}{e(X_i)} + \frac{1 - T_i}{1 - e(X_i)} $$

Na prática, esse modelo dá um peso maior para casos "raros" (como um aluno muito pobre na escola particular ou um aluno rico na escola pública). O resultado é a criação de uma população sintética onde os grupos de tratamento e controle são iguais em renda, gênero e perfil escolar. Em seguida, usamos uma regressão de Mínimos Quadrados Ponderados (WLS) para extrair o ATE limpo de vieses observáveis.

Para evitar que alunos com perfis muito extremos distorcessem a média, limitamos (clipping) os escores de propensão ao intervalo seguro de $0.05$ a $0.95$.

## 2.3. Validação do Modelo

A validade do IPW depende de dois pressupostos que testamos visualmente em todas as análises.

Primeiro, a **Positividade (Suporte Comum)**: alunos com as mesmas características devem ter chances reais de estar tanto no grupo tratado quanto no controle. Verificamos isso plotando curvas de densidade (KDE). Se as curvas se sobrepõem bem, o modelo é válido.

Segundo, o **Balanceamento de Covariáveis**: medido pela Diferença Média Padronizada (SMD). A literatura considera o modelo eficaz quando a diferença entre os grupos cai para menos de $0.1$ ($|SMD| < 0.1$). Utilizamos gráficos *Love Plot* em cada análise para demonstrar visualmente que o pareamento funcionou e eliminou as diferenças de renda e perfil entre os grupos.

## 2.4. Lidando com Vieses Ocultos: O E-value

O IPW só corrige problemas que estão registrados na base do INEP (renda, raça, tipo de escola). No entanto, sempre existe a dúvida sobre fatores ocultos, como a motivação pessoal ou o talento do aluno.

Para responder a críticas sobre variáveis ocultas — como no caso dos "vestibulinhos" dos Institutos Federais, que selecionam os alunos mais esforçados —, aplicamos o cálculo do **E-value** (Mathur & VanderWeele, 2019). O E-value mede o quão forte uma variável oculta (como a ambição) precisaria ser para anular completamente o efeito causal que encontramos. Isso dá segurança matemática para afirmar se o resultado da escola é real ou apenas fruto da seleção de alunos talentosos.

## 2.5. Diferenças em Diferenças (DiD)

Para medir o impacto do fechamento das escolas na pandemia, comparar apenas o ano de 2022 não é suficiente. Por isso, usamos o método de *Difference-in-Differences* (DiD) com Efeitos Fixos. A pandemia funcionou como o marco temporal ($Post=1$ para 2022 e $Post=0$ para 2019).

O modelo comparou como diferentes redes de ensino (pública e privada) sofreram o impacto no tempo, usando a seguinte regressão:

$$ Y_{it} = \beta_0 + \beta_1 Tratamento_i + \beta_2 Post_t + \beta_3 (Tratamento_i \times Post_t) + \alpha_u + \epsilon_{it} $$

O nosso interesse principal é o coeficiente $\beta_3$, que mostra o impacto real da pandemia. A variável $\alpha_u$ foi adicionada para isolar as diferenças históricas entre os Estados brasileiros (Efeitos Fixos), garantindo que fatores regionais não sujassem a análise.

# 3. Análise Exploratória

A análise descritiva inicial é fundamental para conhecer o cenário da educação antes de aplicar métodos mais complexos. 

O primeiro passo é observar as diferenças entre os tipos de escola. Gráficos de densidade (KDE) baseados nas notas do ENEM 2024 (Figura 1) mostram que as notas da rede pública estão achatadas nos valores mais baixos. Já a rede privada possui uma curva alongada para a direita, indicando a concentração das maiores notas.

![Gráfico KDE comparando a densidade de notas entre as Redes Pública e Privada no ENEM 2024](output_tcc/kde_scores.png)

Ao separar a rede pública em Municipal, Estadual e Federal, os Boxplots confirmam que os Institutos Federais têm um desempenho tão alto quanto as melhores escolas particulares, deixando claro que a rede estadual e a municipal são as que mais sofrem com notas baixas. 

Analisando a correlação entre as provas, nota-se que Linguagens e Ciências Humanas andam sempre juntas (correlação de quase 0.80), pois exigem a mesma base de leitura. A Matemática, por outro lado, é mais independente, o que a torna a melhor variável de desfecho ($Y$) para medirmos os impactos diretos de escolas e infraestrutura.

# 4. Desigualdades Socioeconômicas no Domicílio

Antes de avaliar a escola, é preciso medir o impacto da casa do estudante. As análises a seguir foram feitas com os microdados unificados do ENEM 2023, utilizando modelos em nível individual para comprovar como a desigualdade já começa na família.

## 4.1. Capital Cultural (Escolaridade Materna)

O sucesso de um aluno depende muito do ambiente intelectual da sua casa. Mas alunos de mães com Ensino Superior também costumam ter mais dinheiro. Para evitar essa confusão, o modelo IPW pareou alunos que têm a **exata mesma renda** e estudam na **mesma rede de ensino**.

Os resultados mostram que o simples fato da mãe ter um diploma superior aumenta a nota de Matemática do candidato em $\hat{ATE} = +32.91$ pontos de forma isolada ($p < 0.0001$, IC 95%: $[32.44, 33.38]$). Isso atesta o impacto da transmissão de vocabulário e incentivo intelectual dentro de casa, independentemente do dinheiro.

## 4.2. O Custo da Extrema Pobreza e da Fome

A pobreza extrema (renda nula/insegurança alimentar) ataca o aluno em duas fases.
Primeiro, na evasão: uma Regressão Logística, controlando pelo nível da escola e escolaridade da mãe, mostrou que a miséria multiplica a chance de o aluno simplesmente faltar à prova em $1.34$ vezes ($p < 0.0001$). A fome tira o aluno da disputa antes de ela começar.

Segundo, na nota final: olhando apenas para os "sobreviventes" que conseguiram ir fazer a prova, o modelo de IPW mostra que a extrema pobreza retira $\hat{ATE} = -67.79$ pontos do aluno ($p < 0.0001$, IC 95%: $[-68.65, -66.92]$). É o maior impacto negativo encontrado no estudo.

## 4.3. Computador vs Celular: A Exclusão Digital

Hoje em dia, a maioria dos alunos tem algum tipo de acesso à internet móvel. Para avaliar a verdadeira exclusão digital, filtramos apenas alunos da Classe Média-Baixa (classes C, D e E) que relataram ter conexão em casa. A pergunta central era: qual a diferença entre ter um Computador (tela grande, teclado) e tentar estudar apenas pelo Celular?

Com os controles adequados de renda e família no WLS, descobrimos que possuir um Computador de mesa eleva a nota de Matemática em $\hat{ATE} = +34.64$ pontos ($p < 0.0001$, IC 95%: $[34.13, 35.15]$). O equipamento correto fornece ergonomia e foco, essenciais para o aluno pobre competir com qualidade.

![Efeito Causal da Tela Grande: Ganho da posse do Computador Pessoal frente ao acesso restrito ao Celular na Classe Média-Baixa](output_tcc/digital_pc_vs_celular.png)

## 4.4. O Preço de Morar em uma Casa Superlotada

O silêncio e o espaço físico em casa afetam a rotina de estudos. Pareando rigorosamente alunos com o mesmo nível financeiro, medimos o impacto de dividir a casa com mais de 5 pessoas. O modelo provou que a falta de espaço e o excesso de ruído na casa ("Fadiga Domiciliar") reduzem o desempenho em Matemática em $\hat{ATE} = -28.77$ pontos ($p < 0.0001$, IC 95%: $[-29.38, -28.16]$).

## 4.5. O Casamento Precoce e a Desigualdade de Gênero

Para testar o peso do trabalho doméstico (limpar a casa, cuidar de filhos), focamos em jovens adultos que declararam ser casados. Para que a análise fosse justa, controlamos também há quantos anos eles terminaram o ensino médio, evitando confundir o efeito do casamento com a falta de prática de estudos.

O resultado evidenciou uma penalidade cruel: ser do gênero feminino, dentro de um casamento jovem, gera uma perda causal de $\hat{ATE} = -37.11$ pontos em Matemática, comparada ao marido/homem nas exatas mesmas condições sociais ($p < 0.0001$, IC 95%: $[-42.02, -32.19]$). Isso reflete a sobrecarga mental e a dupla jornada imposta às mulheres, invisibilizadas nas estatísticas tradicionais.

# 5. Efeitos Causais das Instituições de Ensino

Nesta etapa, focamos na capacidade da escola de mudar o destino do aluno, neutralizando os benefícios familiares mencionados na seção anterior.

## 5.1. O Ganho Real da Escola Privada

Para medir o mérito das escolas privadas (base 2023), calculou-se o Escore de Propensão para comparar alunos com as mesmas faixas de Renda, Escolaridade Materna e localizados no mesmo Estado. 

Os resultados confirmaram que a escola particular entrega um bônus muito alto que vai além da seleção de alunos ricos. O ensino na rede privada garante um aumento de $\hat{ATE} = +73.07$ pontos em Matemática e incríveis $\hat{ATE} = +132.03$ pontos em Redação ($p < 0.0001$). A diferença expressiva em Redação mostra que o treinamento de escrita ativa nessas instituições é muito superior à média nacional.

## 5.2. O Isolamento da Escola Rural

Cruzando o ENEM 2024 com o Censo Escolar, comparamos escolas rurais e urbanas. Controlando o perfil das escolas (mesmo Estado e presença de biblioteca), o modelo mostrou que a escola na zona rural reduz a nota do aluno em $\hat{ATE} = -39.00$ pontos de Matemática ($p < 0.0001$, IC 95%: $[-39.85, -38.15]$). Essa perda reflete os longos deslocamentos e a dificuldade de manter bons professores no interior do país.

## 5.3. O Desempenho do Instituto Federal

Para avaliar a rede Federal sem o viés de escolas de elite, a amostra excluiu totalmente as escolas particulares. Comparou-se alunos dos Institutos Federais com alunos das redes Estaduais, mantendo as mesmas rendas e níveis de educação materna.

O ganho de estudar em uma escola federal foi de $\hat{ATE} = +82.30$ pontos em Matemática. Como os Institutos fazem processos seletivos ("vestibulinhos"), calculamos o *E-value* para verificar se esse ganho poderia ser apenas esforço inato do aluno. O E-value resultou em $3.46$. Isso significa que a motivação inobservável precisaria ser quase 3.5 vezes mais forte que a própria renda para anular esse resultado. Portanto, confirma-se matematicamente a excelência da infraestrutura e dos professores da rede federal.

# 6. O Impacto da Infraestrutura Escolar

Com a união dos dados do ENEM e Censo Escolar de 2024, mensuramos o efeito da construção de espaços escolares. Para evitar comparar prédios em capitais ricas com os de municípios pobres, todos os modelos controlaram a região usando a tripla exigência: mesmo Estado, mesma Dependência Administrativa e mesma Geografia (Urbana/Rural).

## 6.1. O Viés da Escola Velha vs Bibliotecas e Laboratórios

A princípio, o modelo apontou que a presença de Bibliotecas gerava perda de nota. Ao investigar o motivo, ficou claro que a biblioteca atua como sinalizador de "escolas antigas e degradadas" nos centros urbanos, que têm a sala de leitura no prédio, mas estão estruturalmente abandonadas.

Ao corrigirmos o modelo incluindo controles básicos de qualidade (como a escola ter água potável e internet), o impacto real apareceu: a Biblioteca Escolar proporciona um bônus de $\hat{ATE} = +4.30$ pontos ($p < 0.0001$). O Laboratório de Ciências, ambiente prático por natureza, mostrou-se ainda mais eficiente, rendendo $\hat{ATE} = +6.07$ pontos em Ciências da Natureza.

## 6.2. Superlotação e Engajamento

Salas de aula com mais de 35 alunos por professor retiram a atenção individualizada, provocando uma perda de $\hat{ATE} = -10.45$ pontos em Matemática ($p < 0.0001$, IC 95%: $[-12.12, -8.78]$). 

Por outro lado, escolas que possuem um Grêmio Estudantil ativo garantem um acréscimo de $\hat{ATE} = +18.19$ pontos, indicando que o engajamento e a cobrança dos alunos ajudam a melhorar o clima acadêmico. Reforçando o bem-estar, a presença conjunta de quadra de esportes e refeitório confere um aumento de $\hat{ATE} = +4.07$ pontos, ajudando a combater a fadiga e a fome no ambiente escolar.

## 6.3. Síntese Visual: Forest Plot

A Figura 2 resume os Efeitos Causais de todas essas políticas e limitações. O gráfico "Forest Plot" contrasta as principais alavancas de pontuação (Ensino Superior da Mãe, PC em casa, Institutos Federais) com os ofensores sociais severos (Pobreza Extrema e Superlotação do Lar). As barras de erro representam o Intervalo de Confiança a 95%, provando a alta precisão das estimativas calculadas.

![Forest Plot de Síntese: Comparativo de Impactos Causais e seus Intervalos de Confiança (P-values < 0.0001)](output_tcc/forest_plot_sintese.png)

# 7. O Impacto da Pandemia de COVID-19 (2019 vs 2022)

Para medir exatamente quanto o aprendizado recuou com o fechamento das escolas, aplicamos o método de *Difference-in-Differences* (DiD), unindo os dados do último ano normal (2019) com o auge da crise remota (2022) e utilizando Efeitos Fixos por Estado para maior precisão.

## 7.1. O Aprofundamento da Desigualdade Escolar

Em 2019, a diferença média de nota entre a escola pública e a particular já era favorável à rede privada em cerca de 125 pontos. O coeficiente de interação do nosso modelo mostrou que, por ter conseguido se adaptar ao ensino online rapidamente, a rede particular aumentou essa distância contra a rede pública em mais $\hat{ATE} = +32.88$ pontos extras ($p < 0.0001$, IC 95%: $[-33.79, -31.96]$). O Estado, portanto, não conseguiu proteger o aprendizado dos seus alunos, e a pandemia acelerou drasticamente a desigualdade escolar.

## 7.2. A Evasão Escolar dos Mais Vulneráveis

Com o aumento do desemprego e a inflação na pandemia, a escola perdeu prioridade. Usando regressão logística, o modelo confirmou que a necessidade imediata de trabalhar afetou diretamente as classes C, D e E. Para os alunos inseridos na extrema pobreza (renda nula), a pandemia multiplicou a chance de faltarem à prova em $1.32$ vezes ($Odds\ Ratio = 1.32$, $p < 0.0001$). A instabilidade sanitária limpou das salas de aula os candidatos que mais precisavam do ensino superior para garantir mobilidade social.

# 8. Conclusão

As avaliações do ENEM, quando integradas ao Censo Escolar, oferecem um mapa muito claro da estrutura da desigualdade brasileira. Ao aplicar os métodos modernos de Inferência Causal (IPW e DiD) sobre milhões de estudantes (2019 a 2024), este trabalho evitou conclusões rasas baseadas em simples médias e conseguiu isolar, em pontos de nota, o peso das escolas, das famílias e da infraestrutura pública.

Os resultados comprovam a teoria da reprodução do capital de Pierre Bourdieu (Bourdieu & Passeron, 1990): a herança cultural de uma mãe com ensino superior impulsiona a nota do jovem em mais de 30 pontos, blindando-o contra desvantagens financeiras. Tais achados estão totalmente alinhados às pesquisas do economista e Nobel James Heckman (2006), que insiste que as disparidades cognitivas mais brutais são formadas no ambiente de casa, antes de as intervenções do colégio acontecerem. A fome extrema, que arranca 67 pontos do candidato, reforça essa base fisiológica limitante da aprendizagem.

Entudo, o artigo fornece provas concretas de que o Estado pode atuar de forma reparadora. Refletindo o pensamento de Hanushek (2011) sobre o investimento eficaz, notamos que equipar as escolas faz diferença. Laboratórios, Bibliotecas e Grêmios impulsionam resultados. Mais ainda, a rede do Instituto Federal prova que o ensino público, quando dotado de professores de dedicação exclusiva e orçamentos condizentes, consegue suplantar falhas familiares com um bônus causal de mais de 80 pontos (verificado inclusive pelo alto E-value contra viés de seleção).

A análise também trouxe à luz questões contemporâneas, como a dupla jornada não-remunerada sobre mulheres em casamentos precoces, comprovando a teoria do uso assimétrico do tempo proposta por Gerson (2002). O uso de DiD certificou que a escola pública precisa de reforços sistêmicos urgentes, já que falhou em proteger seus alunos durante o choque da pandemia de COVID-19. As políticas educacionais para o Brasil não podem se limitar apenas ao âmbito do professor e da sala de aula; elas dependem de projetos habitacionais que resolvam a superlotação no lar, garantia de segurança alimentar e distribuição ergonômica de tecnologia para mitigar desníveis tão estruturais.

# Referências Bibliográficas

BOURDIEU, P.; PASSERON, J.-C. *Reproduction in Education, Society and Culture*. 2. ed. London: Sage Publications, 1990.

GERSON, K. *Moral Dilemmas, Moral Strategies, and the Transformation of Gender: Lessons from Two Generations of Work and Family Change*. Gender & Society, v. 16, n. 1, p. 8-28, 2002.

HANUSHEK, E. A. *The economic value of higher teacher quality*. Economics of Education Review, v. 30, n. 3, p. 466-479, 2011.

HECKMAN, J. J. *Skill Formation and the Economics of Investing in Disadvantaged Children*. Science, v. 312, n. 5782, p. 1900-1902, 2006.

MATHUR, M. B.; VANDERWEELE, T. J. *Sensitivity Analysis for Unmeasured Confounding in Meta-Analyses*. Journal of the American Statistical Association, v. 114, n. 526, p. 863-874, 2019.