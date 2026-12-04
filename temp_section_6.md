# 6. Retorno sobre Investimento (ROI) e Infraestrutura Escolar

A integração dos resultados do ENEM com o Censo Escolar 2024 permite uma formulação direta de retorno sobre o investimento governamental. A ausência de variáveis socioeconômicas individuais nesta base impôs a adoção da "Trindade do Controle Institucional" nos modelos logísticos de IPW: as probabilidades foram condicionadas pela Dependência Administrativa `C(TP_DEPENDENCIA)`, Unidade Federativa `C(SG_UF_ESC)` e Geografia `C(TP_LOCALIZACAO)`. Este delineamento previne vieses que distorcem as inferências, impedindo, por exemplo, que a infraestrutura de uma escola de referência na capital paulista seja comparada à de uma unidade municipal no sertão nordestino.

## 6.1. O "Viés da Escola Velha" e a Biblioteca Escolar

A literatura causal pontua que instalações passivas raramente alavancam sozinhas a cognição. Uma regressão IPW primária apontou que a presença de bibliotecas infligia um "dano" aparente no desempenho. Este efeito negativo atuava como um *Proxy de Degradação Espacial*: grandes escolas construídas nas décadas passadas em centros urbanos hoje degradados possuem as salas físicas de leitura, porém desprovidas de acervo renovado e imersas em vulnerabilidade social. 

Para sanar este Viés de Variável Omitida Espacial, a fórmula do *Propensity Score* foi enriquecida com controles rigorosos de infraestrutura básica (`IN_AGUA_POTAVEL`, `IN_INTERNET_APRENDIZAGEM`). Isolando escolas sucateadas e comparando instituições pareadas em insumos essenciais, a Biblioteca Escolar reverteu para um bônus causal verídico de $\hat{ATE} = +4.30$ pontos ($p < 0.0001$). Paralelamente, o Laboratório de Ciências, exigindo uso instrumental ativo, demonstrou consistência metodológica, entregando acréscimos diretos de $\hat{ATE} = +6.07$ pontos em Ciências da Natureza.

## 6.2. Atenção Pedagógica: O Fator Superlotação

A expansão do acesso à educação frequentemente esbarra no limite da alocação do capital humano. O rácio de alunos por docente (`QT_MAT_MED / QT_DOC_MED`) foi utilizado para flagrar as instituições que operam no regime de Superlotação (acima de 35 alunos por professor). O estrangulamento da atenção individualizada, sob a ótica causal expurgada dos efeitos de rede e localidade, impõe uma penalidade contundente de $\hat{ATE} = -10.45$ pontos na prova de Matemática ($p < 0.0001$, IC 95%: $[-12.12, -8.78]$).

## 6.3. Engajamento e Bem-Estar

Políticas não baseadas em sala de aula também afetam o processamento cognitivo. A gestão democrática da unidade através da presença ativa de um Grêmio Estudantil gerou um dos maiores retornos de infraestrutura invisível do estudo: $\hat{ATE} = +18.19$ pontos. O número chancela a hipótese de que o engajamento e a fiscalização estudantil refletem-se intimamente na cobrança por melhorias e no sentimento de pertencimento ao ambiente acadêmico. Por fim, a Infraestrutura de Bem-Estar — mapeada pela presença simultânea de Quadra Esportiva e Refeitório — confere adicionais $\hat{ATE} = +4.07$ pontos, demonstrando que a dignidade da nutrição e do corpo atenuam a fadiga escolar em alunos de mesmas redes de ensino.

## 6.4. Síntese Visual: O *Forest Plot* de Impactos Causais

A totalidade dos efeitos causais gerados neste estudo encontra-se resumida na Figura 2. O gráfico "Forest Plot" consolida os ATEs com seus respectivos Intervalos de Confiança a 95%. Ele contrapõe visualmente as âncoras propulsoras da cognição (Capital Cultural Materno, Telas Grandes, Rede Privada) contra os abismos estruturais do Brasil (Extrema Pobreza, Fadiga Domiciliar e Superlotação), ofertando aos legisladores um mapa numérico taxativo de prioridades orçamentárias e sociais.

![Forest Plot de Síntese: Comparativo de Impactos Causais e seus Intervalos de Confiança (P-values < 0.0001)](output_tcc/forest_plot_sintese.png)
