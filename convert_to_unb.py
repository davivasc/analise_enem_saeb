import re

def convert():
    # Read the original tcc.tex
    with open('tcc.tex', 'r', encoding='utf-8') as f:
        content = f.read()

    # Define metadata values
    title = "Análise Causal dos Fatores Socioeconômicos e Institucionais no Desempenho Educacional: Evidências do ENEM e SAEB"
    author_first = "Davi"
    author_last = "Araújo"
    advisor = "\\prof \\dr Nome do Orientador"
    advisor_dept = "CIC/UnB"
    coordinator = "\\prof[a] \\dr[a] Ada Lovelace"
    coordinator_dept = "CIC/UnB"
    day, month, year = "22", "junho", "2026"
    member1 = "\\prof \\dr Donald Knuth"
    member1_inst = "Stanford University"
    member2 = "\\dr Leslie Lamport"
    member2_inst = "Microsoft Research"
    
    palavras_chave = "Inferência Causal, Educação, IPW, PSM, DiD, ENEM, SAEB"
    keywords = "Causal Inference, Education, IPW, PSM, DiD, ENEM, SAEB"

    # Extract Portuguese abstract content
    abstract_pt_match = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', content, re.DOTALL)
    if abstract_pt_match:
        abstract_pt_full = abstract_pt_match.group(1).strip()
        # Remove keywords and vspace from abstract body
        abstract_pt = re.sub(r'\\vspace\{.*?\}.*?$', '', abstract_pt_full, flags=re.DOTALL).strip()
        abstract_pt = re.sub(r'\\textbf\{Palavras-chave:\}.*?$', '', abstract_pt, flags=re.DOTALL).strip()
    else:
        abstract_pt = "Este artigo investiga os determinantes socioeconômicos e institucionais que influenciam o desempenho acadêmico na educação básica e média brasileira..."

    # Define translated English abstract
    abstract_en = (
        "This paper investigates the socioeconomic and institutional determinants that influence "
        "academic performance in Brazilian basic and secondary education using modern econometrics tools. "
        "Based on microdata from the National High School Exam (ENEM), the School Census, and the Basic Education "
        "Assessment System (SAEB 2023), the study seeks to overcome the limitations of purely descriptive statistics. "
        "To control for self-selection bias common in educational analyses, causal inference methods for observational "
        "studies are applied, particularly Inverse Probability Weighting (IPW), Weighted Least Squares (WLS) estimation, "
        "and Difference-in-Differences (DiD) modeling. The results show that social vulnerability factors, such as early "
        "entry into the labor market and extreme poverty, generate severe negative impacts on learning, with adolescent "
        "work being responsible for a drop of approximately -9.56 points in math proficiency in elementary school. "
        "On the other hand, it is found that early childhood education (+6.17 points), adequate teacher training in the "
        "subject taught (+3.14 points), and access to computers (+7.67 points) help reduce these inequalities independently "
        "of family income. It is concluded that efficient public policies for equity require multiple actions based on "
        "causal evidence, combining the improvement of school infrastructure with socioeconomic support for families."
    )

    # 1. Replace documentclass and remove packages already handled by UnB-CIC
    # We will keep amssymb and float since they are not loaded by UnB-CIC.cls
    new_preamble = (
        "\\documentclass[bacharelado]{UnB-CIC}\n"
        "\\usepackage{amssymb}\n"
        "\\usepackage{float}\n"
        "\n"
        "%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n"
        "% Informações do Trabalho\n"
        "%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n"
        f"\\autor{{{author_first}}}{{{author_last}}}\n"
        f"\\titulo{{{title}}}\n"
        f"\\orientador{{{advisor}}}{{{advisor_dept}}}\n"
        f"\\coordenador[a]{{{coordinator}}}{{{coordinator_dept}}}\n"
        f"\\diamesano{{{day}}}{{{month}}}{{{year}}}\n"
        f"\\membrobanca{{{member1}}}{{{member1_inst}}}\n"
        f"\\membrobanca{{{member2}}}{{{member2_inst}}}\n"
        f"\\palavraschave{{{palavras_chave}}}\n"
        f"\\keywords{{{keywords}}}\n"
        "\n"
        "%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n"
        "% Desmodularização do Formato UnB-CIC\n"
        "%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n"
        "\\makeatletter\n"
        "% Evita erro de arquivos físicos que não existem na pasta 'tex/'\n"
        "\\renewcommand{\\@erroSeNaoExiste}[1]{}\n"
        "\n"
        "% Desvia a leitura dos arquivos da pasta 'tex/' para macros internas\n"
        "\\renewcommand{\\@inputTeXFile}[1]{%\n"
        "  \\csname inlineTeX@#1\\endcsname%\n"
        "}\n"
        "\n"
        "% Desativa a bibliografia automática do UnB-CIC (usaremos manual a partir de 'thebibliography')\n"
        "\\renewcommand{\\@conteudoPosTextual}{%\n"
        "  \\@PosTextualNaoInclusofalse%\n"
        "  \\postextual%\n"
        "}\n"
        "\n"
        "% Sobrescreve a lista de siglas para imprimir diretamente via ambiente description nativo\n"
        "\\renewcommand{\\@listofacronyms}{%\n"
        "  \\pdfbookmark[0]{Lista de Abreviaturas e Siglas}{acronyms}%\n"
        "  \\chapter*{Lista de Abreviaturas e Siglas}%\n"
        "  \\begin{description}\n"
        "    \\item[ENEM] Exame Nacional do Ensino Médio\n"
        "    \\item[SAEB] Sistema de Avaliação da Educação Básica\n"
        "    \\item[IPW] Inverse Probability Weighting\n"
        "    \\item[PSM] Propensity Score Matching\n"
        "    \\item[DiD] Difference-in-Differences\n"
        "    \\item[WLS] Weighted Least Squares\n"
        "    \\item[ATE] Average Treatment Effect\n"
        "    \\item[SMD] Standardized Mean Difference\n"
        "    \\item[INEP] Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira\n"
        "    \\item[INSE] Indicador de Nível Socioeconômico\n"
        "    \\item[KDE] Kernel Density Estimation\n"
        "  \\end{description}%\n"
        "}\n"
        "\n"
        "% Definição das seções pré-textuais diretamente no preâmbulo\n"
        "\\newcommand{\\inlineTeX@dedicatoria}{%\n"
        "  Dedico este trabalho aos meus pais, professores e amigos que me apoiaram ao longo desta jornada.\n"
        "}\n"
        "\n"
        "\\newcommand{\\inlineTeX@agradecimentos}{%\n"
        "  Agradeço à Universidade de Brasília (UnB), ao Departamento de Ciência da Computação (CIC), "
        "e a todos os professores que contribuíram para a minha formação escolar e acadêmica.\n"
        "}\n"
        "\n"
        f"\\newcommand{{\\inlineTeX@resumo}}{{%\n"
        f"  {abstract_pt}\n"
        f"}}\n"
        "\n"
        f"\\newcommand{{\\inlineTeX@abstract}}{{%\n"
        f"  {abstract_en}\n"
        f"}}\n"
        "\n"
        "\\newcommand{\\inlineTeX@siglas}{}\n"
        "\\makeatother\n"
    )

    # Find where the document content starts
    body_start = content.find(r'\begin{document}')
    if body_start == -1:
        print("Could not find \\begin{document} in tcc.tex")
        return

    # Slice the content to get the body
    body = content[body_start:]
    
    # Remove the standard \title, \author, \date, \maketitle, abstract environment from the body
    body = re.sub(r'\\title\{.*?\}', '', body, flags=re.DOTALL)
    body = re.sub(r'\\author\{.*?\}', '', body, flags=re.DOTALL)
    body = re.sub(r'\\date\{.*?\}', '', body, flags=re.DOTALL)
    body = re.sub(r'\\maketitle', '', body)
    body = re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}', '', body, flags=re.DOTALL)
    
    # Remove section for bibliography headers since it is handled by thebibliography env
    body = re.sub(r'\\section\{Referências Bibliográficas\}', '', body)
    
    # Map sectioning levels: \section -> \chapter, \subsection -> \section
    # We use temporary place holders to avoid double conversion issues
    body = body.replace(r'\section', r'\CHAPTERPLACEHOLDER')
    body = body.replace(r'\subsection', r'\SECTIONPLACEHOLDER')
    
    body = body.replace(r'\CHAPTERPLACEHOLDER', r'\chapter')
    body = body.replace(r'\SECTIONPLACEHOLDER', r'\section')

    # Reconstruct the document
    converted_content = new_preamble + "\n" + body

    # Clean up empty lines and spaces at the start of the body
    converted_content = re.sub(r'\\begin\{document\}\s+', '\\\\begin{document}\n\n', converted_content)

    with open('tcc_unb.tex', 'w', encoding='utf-8') as f:
        f.write(converted_content)
        
    print("tcc_unb.tex created successfully.")

if __name__ == '__main__':
    convert()
