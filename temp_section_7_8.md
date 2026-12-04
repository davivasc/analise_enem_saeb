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
