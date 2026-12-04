import re

with open('artigo_tcc_final.md', 'r', encoding='utf-8') as f:
    text = f.read()

# Escape de caracteres especiais do LaTeX (Exceto os que trataremos separadamente)
text = text.replace('%', '\\%').replace('&', '\\&')

# 1. Cabeçalhos
text = re.sub(r'^# (.*?)$', r'\\section{\1}', text, flags=re.MULTILINE)
text = re.sub(r'^## (.*?)$', r'\\subsection{\1}', text, flags=re.MULTILINE)
text = re.sub(r'^### (.*?)$', r'\\subsubsection{\1}', text, flags=re.MULTILINE)

# 2. Imagens
def img_repl(m):
    caption = m.group(1).replace('_', '\\_') # Escapa underscore na legenda
    path = m.group(2)
    return f"\\begin{{figure}}[H]\n    \\centering\n    \\includegraphics[width=0.9\\textwidth]{{{path}}}\n    \\caption{{{caption}}}\n\\end{{figure}}"
text = re.sub(r'!\[(.*?)\]\((.*?)\)', img_repl, text)

# 3. Matemática (Blocos e Inline)
blocks = text.split('$$')
for i in range(1, len(blocks), 2):
    blocks[i] = "\n\\[ " + blocks[i].strip() + " \\]\n"
text = "".join(blocks)

# 4. Escape de Underscore (_) no TEXTO (evitando quebrar a matemática e os caminhos de imagem)
def escape_underscores_in_text(content):
    # Divide o texto mantendo as equações e comandos de imagem intactos
    tokens = re.split(r'(\\\[.*?\\\]|\$.*?\$|\\includegraphics\[.*?\]\{.*?\})', content, flags=re.DOTALL)
    for i in range(0, len(tokens), 2):
        # As posições pares são o texto normal
        tokens[i] = tokens[i].replace('_', '\\_')
    return "".join(tokens)

text = escape_underscores_in_text(text)

# 5. Negrito e Itálico
text = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', text)
text = re.sub(r'(?<![\\$a-zA-Z])\*(.*?)\*(?![\\$a-zA-Z])', r'\\textit{\1}', text)

# 6. Listas (Bullets)
lines = text.split('\n')
in_list = False
new_lines = []
for line in lines:
    if line.strip().startswith('* '):
        if not in_list:
            new_lines.append('\\begin{itemize}')
            in_list = True
        new_lines.append('    \\item ' + line.strip()[2:])
    else:
        if in_list:
            new_lines.append('\\end{itemize}')
            in_list = False
        new_lines.append(line)
if in_list:
    new_lines.append('\\end{itemize}')
text = '\n'.join(new_lines)

# 7. Divisão da Bibliografia
if "\\section{Referências Bibliográficas}" in text:
    main_text = text.split("\\section{Referências Bibliográficas}")[0]
else:
    main_text = text

preamble = r"""\documentclass[12pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[brazil]{babel}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage{geometry}
\geometry{top=3cm, bottom=2cm, left=3cm, right=2cm}
\usepackage{float}
\usepackage{setspace}
\onehalfspacing

\begin{document}

\title{Análise Causal dos Fatores Socioeconômicos e Institucionais no Desempenho do ENEM}
\author{}
\date{}
\maketitle

"""

bib_latex = r"""
\section{Referências Bibliográficas}
\begin{thebibliography}{9}

\bibitem{bourdieu1990} 
BOURDIEU, P.; PASSERON, J.-C. \textit{Reproduction in Education, Society and Culture}. 2. ed. London: Sage Publications, 1990.

\bibitem{gerson2002} 
GERSON, K. \textit{Moral Dilemmas, Moral Strategies, and the Transformation of Gender: Lessons from Two Generations of Work and Family Change}. Gender \& Society, v. 16, n. 1, p. 8-28, 2002.

\bibitem{hanushek2011} 
HANUSHEK, E. A. \textit{The economic value of higher teacher quality}. Economics of Education Review, v. 30, n. 3, p. 466-479, 2011.

\bibitem{heckman2006} 
HECKMAN, J. J. \textit{Skill Formation and the Economics of Investing in Disadvantaged Children}. Science, v. 312, n. 5782, p. 1900-1902, 2006.

\bibitem{mathur2019} 
MATHUR, M. B.; VANDERWEELE, T. J. \textit{Sensitivity Analysis for Unmeasured Confounding in Meta-Analyses}. Journal of the American Statistical Association, v. 114, n. 526, p. 863-874, 2019.

\end{thebibliography}
\end{document}
"""

with open('tcc_final.tex', 'w', encoding='utf-8') as f:
    f.write(preamble + main_text.strip() + "\n\n" + bib_latex)

print("Arquivo tcc_final.tex gerado com sucesso!")
