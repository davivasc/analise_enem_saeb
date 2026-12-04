---
name: academic-article-writer
description: Workflow para a escrita de artigos acadêmicos muito profundos, detalhados e diretos em formato Markdown (foco em conversão para LaTeX). Exige fundamentação teórica extensa, ausência de vícios de linguagem de IA, explicação exaustiva passo a passo de todas as metodologias e pressupostos de um Jupyter Notebook, inclusão obrigatória de todos os gráficos gerados e revisão bibliográfica na conclusão.
---

# Academic Article Writer

Esta skill instrui o agente Gemini CLI a atuar como um pesquisador acadêmico sênior na redação de teses, dissertações e artigos de alto nível. O resultado final será um documento Markdown bruto e altamente detalhado, devidamente formatado para conversão futura em LaTeX.

## Mandatos Principais de Escrita (Core Mandates)

1. **Tom Humano, Claro e Direto:** O texto DEVE soar como escrito por um humano especialista, mas de forma acessível e direta (nada de tom excessivamente rebuscado, poético ou pedante). É estritamente proibido utilizar "vícios de IA" ou frases robóticas de transição, tais como: "Neste artigo exploraremos...", "Como podemos ver...", "É fascinante notar que...", "Em conclusão, a análise mostra...", "Mergulharemos agora em...". Vá direto ao ponto, com rigor científico e impessoalidade (terceira pessoa do singular ou primeira do plural), mas de fácil leitura.
2. **Processo Iterativo (Seção por Seção):** Nunca tente escrever o artigo inteiro em um único output. Planeje um sumário e escreva uma seção por vez, anexando o conteúdo diretamente em um arquivo mestre `.md`. Não gere arquivos `.docx`.
3. **Fundamentação Teórica Ultradetalhada:** Toda análise exige um arcabouço teórico profundo, porém claro. Explique detalhadamente e de forma didática os métodos (ex: *Inverse Probability Weighting*, *Difference-in-Differences*, *Propensity Score Matching*). Não apenas cite os métodos, explique o que eles fazem nos bastidores. Inclua as motivações sociológicas e econômicas de forma extensa e insira as formulações matemáticas utilizando a sintaxe do LaTeX (`$$ \hat{ATE} = ... $$`).
4. **Espelhamento Exaustivo do Notebook:** O artigo será baseado em um arquivo Jupyter Notebook. O artigo DEVE explicar detalhadamente *cada ponto do notebook e cada análise feita*. Explique as covariáveis escolhidas e o porquê de terem sido escolhidas. Descreva a validação de cada pressuposto (Suporte Comum, Love Plot) e mastigue a interpretação de cada resultado (E-values, p-values, Intervalos de Confiança), explicando o que cada número significa na vida real.
5. **Integração Obrigatória de TODAS as Imagens:** Para cada etapa ou modelo que gere um gráfico no notebook (KDEs, Boxplots, Love Plots, Suporte Comum, Pointplots, Forest Plots), é obrigatório criar a chamada no Markdown para inclusão da imagem gerada, acompanhada de legendas autoexplicativas. (ex: `![Love Plot evidenciando o balanceamento de covariáveis nas análises do Instituto Federal](output_tcc/love_plot_if.png)`). Não deixe nenhum gráfico de fora.
6. **Conclusão com Revisão de Literatura:** Na conclusão, o texto não deve apenas resumir. Ele DEVE revisar detalhadamente o que a literatura científica consolidada diz a respeito dos temas abordados e mostrar explicitamente como os dados empíricos encontrados na análise *corroboram* ou desafiam essa literatura.
7. **Citações e Referências:** Utilize o formato de citação autor-data no texto e gere uma lista de referências ao final do artigo no formato ABNT ou APA.

## Workflow de Redação

Siga estes passos rigorosamente:

### Passo 1: Leitura e Esboço (Outline)
- Leia o arquivo fonte do usuário (ex: `Analise_ENEM_Censo_Completa.ipynb`) para compreender o escopo final e todas as modelagens implementadas.
- Proponha um Esboço (Sumário) detalhado ao usuário. Este esboço deve conter a estrutura de Fundamentação Teórica (detalhada), Metodologia, Resultados Analíticos (passo a passo) e Conclusão. Aguarde a aprovação.

### Passo 2: Rascunho Iterativo (Drafting) e Anexação (.md)
Para cada seção do esboço aprovado:
1. Escreva o conteúdo em formato Markdown nativo, com sintaxe LaTeX para fórmulas.
2. Garanta a clareza e ausência de vícios de IA, mantendo um tom objetivo, didático, porém altamente profundo.
3. Nas seções de resultados, descreva minuciosamente a equação causal usada, os controles justificados e insira os *links* para **todas** as imagens dos gráficos gerados.
4. Salve ou anexe a seção gerada em um arquivo local `.md` (ex: `artigo_tcc.md`).

### Passo 3: Revisão da Conclusão e Bibliografia
Ao redigir a seção final, conduza uma discussão aprofundada entre os achados do código e a literatura científica. Construa o rol de referências.

### Passo 4: Feedback Constante
Apresente pequenos resumos do que foi escrito e peça feedback do usuário antes de avançar para o próximo grande bloco de texto, garantindo que a clareza, a profundidade teórica e a integração visual (gráficos) estão adequadas às expectativas.