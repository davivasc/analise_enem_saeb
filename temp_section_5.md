# 5. Inferência Causal Institucional: Escolas Privadas, Rurais e Federais

Se a seção anterior concentrou-se nos "privilégios de origem" (focados no lar do estudante), esta etapa desloca a lente analítica para a instituição. A premissa central é que o espaço escolar, sua gestão, financiamento e localização geográfica desempenham papéis autônomos na modelagem cognitiva do candidato.

A principal crítica a estudos observacionais de qualidade escolar é a omissão da seleção: colégios de elite ou com processos seletivos concorridos capturam os estudantes com as melhores condições iniciais. Para contornar esta endogeneidade, o método IPW foi empregado com rigorosos condicionamentos.

## 5.1. O Prêmio Sistêmico da Escola Privada

Para mensurar o Efeito Médio do Tratamento de se matricular em uma instituição da rede privada, utilizou-se a base unificada de 2023. O Escore de Propensão foi calculado inserindo-se na regressão logística tanto a Renda Numérica quanto o Capital Cultural Materno, com a inclusão de Efeitos Fixos estaduais (`C(SG_UF_ESC)`) para expurgar a heterogeneidade macroeconômica.

O modelo logístico construiu a equivalência: comparou-se um aluno rico em uma escola pública contra seu "gêmeo" rico na escola privada; assim como um estudante vulnerável (bolsista) na rede privada contra seu contraparte na rede estadual. A regressão WLS identificou impactos causais substanciais e estritamente significativos ($p < 0.0001$). O ensino na rede privada garante um bônus isolado de $\hat{ATE} = +73.07$ pontos em Matemática e estratosféricos $\hat{ATE} = +132.03$ pontos na prova de Redação. A discrepância entre as competências atesta que o método privado confere ferramentas de técnica de escrita massivamente superiores à média da rede pública, evidenciando que as instituições transformam o aluno para além de sua origem familiar.

## 5.2. O Custo Causal da Escola Rural e o Isolamento Geográfico

A variável de tratamento foi alterada para a localização geográfica da unidade de ensino (Urbana versus Rural), cruzando os resultados do ENEM 2024 com a matriz do Censo Escolar. Dada a impossibilidade de *linkage* com os questionários socioeconômicos de 2024 em nível individual, o modelo IPW adotou variáveis substitutas (*proxies* institucionais).

A probabilidade de tratamento foi calibrada pela Dependência Administrativa, Unidade Federativa e pela presença de uma Biblioteca (como marcador de infraestrutura basal). Após o balanceamento, o modelo WLS atesta que estudar fora dos eixos urbanos extrai, de forma exógena, $\hat{ATE} = -39.00$ pontos de Matemática do candidato ($p < 0.0001$, IC 95%: $[-39.85, -38.15]$). Esta penalidade geográfica comprova a fragilidade da alocação de docentes qualificados e as falhas logísticas das redes interioranas.

## 5.3. O "Oásis" do Instituto Federal e o Efeito de Seleção Inobservável

Uma tese sociológica recorrente diminui a eficácia dos Institutos Federais (IFs) ao argumentar que seus resultados de excelência derivam inteiramente de processos seletivos ("vestibulinhos") que barram alunos defasados. Para testar o "Poder do Prédio vs Poder do Aluno", a amostra excluiu integralmente as escolas da rede privada. 

A variável de tratamento designou os estudantes de Escolas Federais em contraposição ao ecossistema Estadual e Municipal. Pareando candidatos estritamente por Renda, Mães com Ensino Superior e Estado (base 2023), o modelo WLS revela um ganho assombroso da escola federal: $\hat{ATE} = +82.30$ pontos em Matemática. 

Reconhece-se, todavia, o Viés de Seleção Inobservável (*Sorting*): o aluno aprovado em um vestibulinho tende a deter engajamento e ambição ocultos superiores ao do seu contraparte que não prestou a prova. Para blindar a estimativa contra este viés não mensurável pelo INEP, acionou-se a Análise de Sensibilidade de Mathur & VanderWeele (2019). O cálculo apresentou um *E-value* de $3.46$. Sob a métrica econométrica, isto sinaliza que, para a hipótese de excelência do IF ser nula (ou seja, explicada apenas pelo esforço do aluno), este engajamento inobservável precisaria aumentar as chances de o candidato obter alta performance acadêmica e simultaneamente ingressar no IF em mais de $3.46$ vezes, superando exponencialmente o peso somado do capital cultural materno e da renda monetária do domicílio. O modelo matematicamente chancela que o financiamento per capita, o regime de dedicação exclusiva dos docentes e a infraestrutura da rede federal causam, independentemente da genialidade individual, acréscimos formidáveis no aprendizado.
