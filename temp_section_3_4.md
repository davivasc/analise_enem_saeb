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