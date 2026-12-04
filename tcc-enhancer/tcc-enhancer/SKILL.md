---
name: tcc-enhancer
description: Aprimora o documento tcc.tex com fundamentação teórica de inferência causal (IPW), detalhamento das análises do SAEB 2023 e referências bibliográficas, mantendo o tom acadêmico.
---

# TCC Enhancer

Esta skill fornece o fluxo e as diretrizes exatas para reescrever e aprimorar o documento `tcc.tex`, focando especificamente na qualidade da fundamentação teórica de econometria, detalhamento das análises do SAEB 2023 e rigor bibliográfico.

## Diretrizes de Escrita e Aprimoramento

- **Tom Acadêmico:** Mantenha estritamente o tom da escrita existente no documento `tcc.tex`. O texto deve ser objetivo, acadêmico e sem "vícios de linguagem de IA" (como superlativos desnecessários ou conclusões genéricas).
- **Aprofundamento da Fundamentação Teórica:**
  - Explique detalhadamente o conceito de **Inferência Causal** em estudos observacionais.
  - Aprofunde de forma exaustiva a explicação sobre o método **IPW (Inverse Probability Weighting)** e o uso de *Propensity Score Matching (PSM)*.
  - Forneça exemplos claros na educação e explique os pressupostos matemáticos/conceituais fundamentais (ex: Positividade / Suporte Comum, e condicionalidade ignorável).
- **Detalhamento Causal das Análises:**
  - Explique de forma estruturada cada uma das análises realizadas.
  - **Crucial:** Ressalte explicitamente quais foram as **variáveis de controle (confounders)** utilizadas em cada modelo e apresente a justificativa sociológica/econômica para essa escolha (como o controle de viés de seleção e portas dos fundos).
  - Apresente as conclusões de cada modelo.
- **Integração com o SAEB 2023:**
  - Incorpore obrigatoriamente os resultados extraídos do arquivo `Analise_Causal_SAEB_2023_Real_executed.ipynb`.
  - Reforce os Efeitos Causais Estimados (ATE) com seus p-valores e intervalos de confiança reais.
- **Referências Bibliográficas:**
  - Adicione e cite referências clássicas e modernas que se relacionem ao artigo.
  - Para a parte metodológica, cite referências de Inferência Causal (ex: Pearl, Imbens, Rubin, Rosenbaum).
  - Para a parte de Educação, cite referenciais de econometria da educação (ex: Soares, Barros, Heckman).

## Fluxo de Uso
1. Leia o arquivo `tcc.tex` para diagnosticar as seções que precisam de aprimoramento (ex: Metodologia, Resultados, Referências).
2. Extraia os dados e conclusões de `Analise_Causal_SAEB_2023_Real_executed.ipynb`.
3. Edite o `tcc.tex` utilizando o `replace` para reescrever as seções de forma extremamente detalhada, aderindo aos requisitos acima.