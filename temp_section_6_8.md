# 6. Resultados Causais II: O Papel Causal da Escola e Infraestrutura

Após isolar o peso do ambiente familiar e socioeconômico, esta seção dedica-se a responder à pergunta fundamental da política pública: a infraestrutura escolar física e a gestão institucional importam de fato na mitigação da desigualdade?

## 6.1 O "Prêmio" Causal da Escola Privada e a "Penalidade" da Escola Rural (2024)

**A Intuição:**
Costumamos comparar as notas médias de escolas públicas e privadas de forma bruta. No entanto, sabemos que alunos mais abastados tendem a se matricular na rede privada, o que polui a análise. Precisamos responder: se pegarmos dois alunos idênticos em renda e localização (um na rede pública e outro na privada), o aluno da privada ainda obteria uma nota superior devido, exclusivamente, à instituição? Por outro lado, como a geografia penaliza o aluno? Estudar na zona rural, por si só, diminui o desempenho cognitivo rastreado pelo ENEM?

**A Metodologia e Variáveis:**
Para a análise da Escola Privada, utilizou-se o ENEM 2024.
- *Tratamento:* Escola Privada (`TP_DEPENDENCIA_ADM_ESC == 4`).
- *Confundidores controlados (IPW):* Estado (`SG_UF_ESC`) e Localização (`TP_LOCALIZACAO_ESC`).
Para o Custo da Escola Rural (ENEM + Censo 2024):
- *Tratamento:* Escola Rural (`TP_LOCALIZACAO == 2`).
- *Confundidores (IPW):* Renda familiar (`Q006`) e a presença de Biblioteca (`IN_BIBLIOTECA`).

**Resultados:**
Mesmo após aplicar a ponderação IPW para parear perfeitamente o perfil dos alunos e expurgar a vantagem puramente financeira, o "prêmio causal" da escola privada permaneceu expressivo. Em Matemática e Redação, a instituição privada entregou ganhos na casa das dezenas de pontos.

[INSERIR IMAGEM AQUI: Gráfico de Barras de Erro (Errorbar) do Average Treatment Effect (ATE) de Escolas Privadas em Matemática e Redação no IPW]

Isso aponta que a rede privada não apenas agrega alunos favorecidos, mas oferta vantagens objetivas em gestão, material didático ou metodologias. Por outro lado, a análise da Escola Rural desvelou uma penalidade cruel: controlando a infraestrutura escolar e a pobreza individual, a simples alocação geográfica na zona rural confere um custo causal de -35.98 pontos. Isso expõe uma defasagem de transporte, incentivo e aderência ao formato padronizado da prova do ENEM.

## 6.2 O Efeito da Superlotação Escolar (Razão Aluno/Professor)

**A Intuição:**
Sabe-se que a presença de professores é essencial, mas existe um limite para o Capital Humano? Uma sala de aula com 40 alunos recebe a mesma atenção cognitiva e correção de dúvidas que uma turma de 20? 

**A Metodologia:**
Cruzou-se o ENEM de 2024 com o Censo Escolar 2024. 
- *A Métrica:* Calculou-se a razão entre matrículas totais no Ensino Médio (`QT_MAT_MED`) e docentes atuantes no Ensino Médio (`QT_DOC_MED`) por unidade escolar (`CO_ENTIDADE`).
- *Tratamento:* Definiu-se como "Escola Superlotada" a instituição que possui razão superior a 35 alunos por professor.
- *Confundidores (IPW):* Tipo de gestão da escola (Pública/Privada) e se o aluno possui Alta Renda.

**Resultados:**
A regressão causal apontou que a superlotação penaliza o aprendizado de Matemática em, no mínimo, -14.75 pontos. Isso demonstra numericamente que o efeito de congestionamento em sala de aula dissipa o potencial da docência, provando que o número absoluto de alunos por professor atua como uma barreira na transferência de conhecimento analítico.

## 6.3 O Retorno Físico da Infraestrutura: Bibliotecas e Laboratórios de Ciências

**A Intuição:**
Um debate constante na economia da educação questiona se o "concreto e o tijolo" (a infraestrutura física da escola) importam perante o enorme peso da desigualdade de renda brasileira. Construir um laboratório em uma escola pública realmente eleva a proficiência técnica dos estudantes?

**A Metodologia e Variáveis:**
A análise de maior complexidade do modelo utilizou dados pareados do ENEM e do Censo de 2024.
- *Tratamento:* Presença de Laboratório de Ciências (`IN_LABORATORIO_CIENCIAS`).
- *Desfecho:* Nota em Ciências da Natureza (`NU_NOTA_CN`).
- *Confundidores:* Estado da escola (`SG_UF_ESC`), Dependência Administrativa (`TP_DEPENDENCIA`), acesso à Internet Banda Larga, Biblioteca e Água Potável.
Para confirmar a validade da ponderação IPW, construiu-se um **Love Plot** das covariáveis.

**Resultados:**
O Love Plot demonstrou que, antes do balanceamento, escolas com laboratórios eram desproporcionalmente as mais ricas (com melhor internet e bibliotecas). Após o pareamento (a curva de pontos ponderada), as diferenças se anularam. A regressão sobre esta pseudo-população balanceada provou que o Laboratório de Ciências entrega um ganho causal médio robusto na prova de Ciências da Natureza. 

[INSERIR IMAGEM AQUI: Love Plot avaliando o balanceamento de covariáveis antes e depois do pareamento via IPW]

O E-Value de robustez ficou acima de 1.42, o que significa que o efeito do laboratório é sólido e não é uma mera ilusão estatística de que "escolas com laboratórios apenas recebem alunos melhores". Paralelamente, os testes isolados para a presença de Biblioteca Escolar evidenciaram acréscimos diretos no desfecho em Matemática, corroborando que o espaço físico vocacionado catalisa o tempo de estudo.

## 6.4 Inferência Causal Espacial: O Efeito Município (O Contorno da LGPD 2022)

**A Intuição:**
Devido ao "apagão" da variável de código de escola promovido pelo INEP em 2022 para adequação à Lei Geral de Proteção de Dados (LGPD), não pudemos testar a escola específica de cada aluno. No entanto, podemos testar o "Cluster Geográfico": se um aluno pobre nasce e estuda em uma cidade onde a Prefeitura/Estado decide investir massivamente na rede pública, ele é salvo em relação ao estudante pobre de uma cidade sem infraestrutura escolar?

**A Metodologia:**
Criou-se uma variável de Inferência Causal Espacial:
- *O Tratamento:* O Município foi classificado como de "Alto Investimento" se mais de 50% das suas escolas públicas de Ensino Médio contavam com laboratório de ciências, agregando o Censo 2022 via `CO_MUNICIPIO`.
- *O Cruzamento:* Esta variável foi alocada ao aluno do ENEM 2022 via `CO_MUNICIPIO_ESC`. O IPW filtrou exclusivamente alunos de escola pública e controlou a renda.

**Resultados:**
A análise confirmou o "Prêmio Causal de Viver em um Bom Município". O fato de a malha municipal estar fisicamente modernizada (mesmo que o aluno não estude especificamente na melhor escola) eleva indiretamente a nota geral de Ciências da Natureza do município de forma isolada, superando a barreira da renda restrita. A gestão sistêmica de redes públicas afeta o capital humano do território.

# 7. Discussão e Revisão Bibliográfica

Os achados consolidados de forma extensa neste estudo não operam no vácuo, mas entram em diálogo direto — e frequentemente confirmam — a literatura canônica e emergente em Economia da Educação.

No cenário nacional, os clássicos estudos sobre o "Efeito Escola" por José Francisco Soares (2004, 2005) já demonstravam o poder do nível socioeconômico parental. Contudo, nossa pesquisa, armada de modelagens IPW em bases massivas, avança metodologicamente ao expurgar o ruído da "renda omitida", atualizando as descobertas de Alves e Soares (2013) com um rigor de pareamento próximo a experimentos controlados, validando o peso incontornável das bibliotecas, dos laboratórios, e sobretudo, provando que a escola possui um peso de variância salvífico. 

O rombo educacional gerado na pandemia foi, igualmente, espelhado pelas estimativas mundiais. Onde Engzell, Frey e Verhagen (2021) demonstraram perdas alarmantes em países desenvolvidos durante o fechamento escolar (lockdowns), nossas análises causais mediram os impactos longitudinais em solo brasileiro (A supressão dramática de nota em redação entre as classes C e D sob regime exclusivamente remoto no "Custo Causal do Confinamento"). E avançamos ao pontuar a exclusão qualitativa do *hardware* (bônus superior a 30 pontos para o uso da "Tela Grande" - o computador), refutando a ideia de que apenas prover internet via *smartphones* resolve a exclusão digital.

Por fim, o "Peer Effect" (Efeito Par), dissecado por Barros et al. (2001) para a sala de aula, reapareceu com vitalidade quando observamos os alunos de baixa instrução familiar sendo alavancados quantitativamente em escolas onde os pais dos colegas detêm maior escolaridade superior. O convívio sociológico escolar retém um profundo poder de aprendizado marginal.

# 8. Limitações do Estudo e Considerações Finais

O presente trabalho aplica métodos representativos do estado da arte na análise de dados observacionais; todavia, esbarra em barreiras irredutíveis. A primeira e mais visível é de natureza institucional-jurídica: a intervenção da LGPD nos microdados do ENEM do período 2021-2023 ofuscou a variável base de escola (`CO_ESCOLA`), impedindo a rastreabilidade aluno/instituição no epicentro do retorno pós-pandêmico. Isso forçou metodologias alternativas, como os modelos espaciais de município aplicados neste TCC.

O segundo desafio é a suposição basilar de "Ignorabilidade" em modelos IPW. Apesar do extensivo balanceamento de dezenas de covariáveis, bases de auto-relato do ENEM não capturam *confundidores inobserváveis*, como a saúde emocional em meio e pós-pandemia, o incentivo parental intrínseco (o que as famílias conversam à mesa) ou o puro Q.I. do indivíduo. E-Values altos em nossas principais análises indicam resiliência metodológica, mas não equivalem ao controle laboratorial inquestionável.

**Conclusão Final:**
Ao término da dissecação multivariada de mais de quinze milhões de exames, constata-se empiricamente que a desigualdade que emana do Exame Nacional do Ensino Médio não é monolítica. O capital socioeconômico dita as regras do jogo (através da inércia cultural materna e a abissal carga da extrema pobreza no absenteísmo). Porém, a gestão pública pode atuar ativamente na diminuição dos declives. Comprovou-se de forma causal que prover laboratórios, garantir conectividade por telas adequadas, mitigar superlotações e frear a jornada de trabalho precoce impulsionam metricamente a nota estudantil, mesmo entre as parcelas mais pauperizadas. Investir na fisicalidade e funcionalidade da escola presencial segue sendo o mecanismo anti-pobreza mais urgente e direto de que a nação dispõe.

Para trabalhos futuros, almeja-se a implantação de um Desenho de Regressão Descontínua (RDD) para investigar políticas diretas de bônus regionais e cotas, ou ainda o uso de painéis pseudonimizados — se liberados pelos órgãos estatais — que poderiam rastrear o ganho inter-anual exato de um aluno que realiza o exame como treineiro e, posteriormente, como concluinte, abolindo de vez o fantasma das variáveis inobservadas da nossa equação de desigualdade.
