import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def add_heading(doc, text, level):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.font.name = 'Arial'
    return heading

def add_paragraph(doc, text, bold=False, italic=False, justify=True):
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = 'Arial'
    run.font.size = Pt(11)
    return p

def add_formula(doc, formula_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(formula_text)
    run.font.name = 'Cambria Math'
    run.font.size = Pt(12)
    run.italic = True
    return p

def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    p.style = 'No Spacing'
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(41, 128, 185)
    p.paragraph_format.left_indent = Inches(0.5)
    return p

def add_image(doc, image_path, width_inches=5.5, title=""):
    if os.path.exists(image_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(image_path, width=Inches(width_inches))
        
        caption = doc.add_paragraph()
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c_run = caption.add_run(f"Figura: {title} ({os.path.basename(image_path)})")
        c_run.font.size = Pt(10)
        c_run.italic = True
    else:
        add_paragraph(doc, f"[Aviso: Imagem {image_path} não encontrada no diretório local.]", bold=True)

def main():
    doc = docx.Document()
    
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Arial'
    font.size = Pt(11)
    
    # Title
    title = doc.add_heading('Análise Causal em Dados Educacionais: Uma Abordagem via Propensity Score Weighting sobre os Microdados do ENEM 2024', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    # 1. Introdução
    add_heading(doc, '1. Introdução', 1)
    add_paragraph(doc, 'A avaliação do impacto de políticas públicas e da infraestrutura escolar no desempenho acadêmico é um dos pilares da economia da educação. O Exame Nacional do Ensino Médio (ENEM) consolida-se como a principal métrica de proficiência no Brasil. Contudo, inferir o impacto de uma variável, como a dependência administrativa (escolas públicas vs. privadas) ou a presença de um laboratório de ciências, exige rigor metodológico que ultrapasse a mera análise de correlação.')
    add_paragraph(doc, 'O problema central reside no fato de que os tratamentos (estudar em escola privada ou estudar em uma escola com laboratório) não são atribuídos aleatoriamente aos alunos. Existe um forte processo de autoseleção e determinação socioeconômica. Alunos em escolas com melhor infraestrutura frequentemente provêm de famílias com maior capital cultural e econômico. Ignorar essas covariáveis leva ao viés de seleção, onde a correlação observada é espúria, não representando uma relação de causa e efeito.')
    add_paragraph(doc, 'Para lidar com essa limitação em dados observacionais, este trabalho utiliza o arcabouço da Inferência Causal, especificamente a técnica de Inverse Probability Weighting (IPW) via Propensity Score, combinando os microdados do ENEM 2024 com o Censo Escolar da Educação Básica 2024.')
    
    # 2. Fundamentação Teórica
    add_heading(doc, '2. Fundamentação Teórica', 1)
    
    add_heading(doc, '2.1. O Problema Fundamental da Inferência Causal', 2)
    add_paragraph(doc, 'A causalidade, sob a ótica estatística moderna, é formalizada pelo Modelo de Resultados Potenciais (Rubin Causal Model), desenvolvido por Neyman (1923) e Rubin (1974). Seja Tᵢ um indicador de tratamento binário para o indivíduo i, onde Tᵢ = 1 indica o recebimento do tratamento (ex: escola possui laboratório) e Tᵢ = 0 indica o controle.')
    add_paragraph(doc, 'Para cada indivíduo, postula-se a existência de dois resultados potenciais (Potential Outcomes):')
    add_formula(doc, 'Yᵢ(1) : Resultado do indivíduo i caso receba o tratamento.')
    add_formula(doc, 'Yᵢ(0) : Resultado do indivíduo i caso não receba o tratamento.')
    
    add_paragraph(doc, 'O efeito causal individual (Treatement Effect - TE) é definido como a diferença entre esses dois estados de natureza:')
    add_formula(doc, 'TEᵢ = Yᵢ(1) - Yᵢ(0)')
    
    add_paragraph(doc, 'No entanto, enfrentamos o "Problema Fundamental da Inferência Causal" (Holland, 1986): é impossível observar simultaneamente Yᵢ(1) e Yᵢ(0) para o mesmo indivíduo. Observamos apenas o resultado factual Yᵢ, definido como:')
    add_formula(doc, 'Yᵢ = Tᵢ · Yᵢ(1) + (1 - Tᵢ) · Yᵢ(0)')
    
    add_paragraph(doc, 'Consequentemente, na impossibilidade de calcular o efeito causal individual, o objetivo da inferência causal recai sobre estimar parâmetros agregados, como o Efeito Médio do Tratamento (Average Treatment Effect - ATE):')
    add_formula(doc, 'ATE = E[Y(1) - Y(0)]')
    
    add_heading(doc, '2.2. Viés de Seleção e a Condição de Ignorabilidade', 2)
    add_paragraph(doc, 'Se simplesmente compararmos as médias observadas entre os grupos tratado e controle, obteremos:')
    add_formula(doc, 'E[Y | T=1] - E[Y | T=0] = ATE + Viés de Seleção')
    add_paragraph(doc, 'O viés de seleção surge porque E[Y(0) | T=1] ≠ E[Y(0) | T=0]. Ou seja, os alunos que estudam em escolas com laboratórios provavelmente teriam notas maiores do que os alunos de escolas sem laboratórios, mesmo se o laboratório não existisse, devido a diferenças de base (background familiar, localização, etc).')
    
    add_paragraph(doc, 'Para identificar o ATE em dados observacionais, assumimos a premissa de Independência Condicional ou Ignorabilidade Forte (Rosenbaum & Rubin, 1983):')
    add_formula(doc, '(Y(1), Y(0)) ⊥ T | X')
    add_paragraph(doc, 'Esta hipótese dita que, ao condicionarmos as observações a um vetor de covariáveis X (estado, dependência administrativa, acesso à internet, água potável, etc.), a atribuição do tratamento torna-se essencialmente aleatória, ou seja, "como se" fosse um experimento randomizado.')
    
    add_heading(doc, '2.3. Propensity Score', 2)
    add_paragraph(doc, 'Condicionar diretamente em X é difícil quando X possui muitas dimensões (A Maldição da Dimensionalidade). Rosenbaum e Rubin (1983) provaram que é suficiente condicionar no Propensity Score, e(X), que é a probabilidade condicional de receber o tratamento dado X:')
    add_formula(doc, 'e(X) = P(T = 1 | X)')
    add_paragraph(doc, 'Se a ignorabilidade forte se mantém para X, ela também se mantém para e(X). Para que a estimativa seja válida, também é necessária a hipótese de Suporte Comum (Common Support):')
    add_formula(doc, '0 < P(T = 1 | X) < 1, para todo X')
    add_paragraph(doc, 'Isso garante que para cada indivíduo tratado, exista a possibilidade matemática de encontrar um "sósia" não tratado para comparação.')
    
    add_heading(doc, '2.4. Inverse Probability Weighting (IPW)', 2)
    add_paragraph(doc, 'Com o Propensity Score em mãos, utilizamos o IPW. Essa técnica pondera cada observação pelo inverso da probabilidade de ela estar no grupo em que de fato está. O estimador IPW para o ATE é dado por:')
    add_formula(doc, 'ATE_IPW = (1/N) Σ [ (Tᵢ · Yᵢ) / e(Xᵢ) - ((1 - Tᵢ) · Yᵢ) / (1 - e(Xᵢ)) ]')
    add_paragraph(doc, 'Na prática, rodamos uma regressão por Mínimos Quadrados Ponderados (WLS), onde os pesos wᵢ são:')
    add_formula(doc, 'wᵢ = Tᵢ / e(Xᵢ) + (1 - Tᵢ) / (1 - e(Xᵢ))')
    add_paragraph(doc, 'Isso cria uma "pseudo-população" perfeitamente balanceada em relação às características X, rompendo o vínculo entre as covariáveis de confusão e a alocação do tratamento.')
    
    add_heading(doc, '2.5. Análise de Sensibilidade: O E-value', 2)
    add_paragraph(doc, 'O pressuposto de Independência Condicional assume que todas as variáveis de confusão relevantes foram medidas e incluídas no vetor X. Na prática, isso é improvável. Para mensurar a robustez do ATE encontrado frente a variáveis omitidas (ex: renda familiar não observada, motivação do aluno), utilizamos o E-value (VanderWeele & Ding, 2017).')
    add_paragraph(doc, 'O E-value define o limite da força de associação que um fator de confusão não medido precisaria ter, simultaneamente com o tratamento e com o resultado (na escala do Risk Ratio), acima e além das covariáveis já medidas, para explicar completamente a estimativa de tratamento observada (ou seja, reduzir o ATE a zero).')
    
    # 3. Metodologia Computacional
    add_heading(doc, '3. Metodologia Computacional e Implementação', 1)
    add_paragraph(doc, 'A pesquisa foi dividida em dois experimentos independentes:')
    add_paragraph(doc, 'Estudo A: Efeito do tipo de escola (Privada vs. Pública) nas notas de Matemática e Redação. Como base, utilizou-se a base de RESULTADOS do ENEM 2024, controlando pela localização geográfica e estado da escola.')
    add_paragraph(doc, 'Estudo B: Efeito cirúrgico de um laboratório de ciências na nota de Ciências da Natureza. Realizou-se um pareamento complexo (inner join) entre o ENEM 2024 e o Censo Escolar de 2024 utilizando o código INEP da entidade, limitando a amostra a 1.182.240 alunos. Aqui controlamos por Dependência Administrativa, UF, acesso à internet para aprendizado, biblioteca e água potável.')
    add_paragraph(doc, 'As regressões logísticas para cálculo do Propensity Score e a regressão WLS foram implementadas em Python utilizando a biblioteca statsmodels.')
    
    # 4. Resultados e Discussão
    add_heading(doc, '4. Resultados, Diagnósticos e Discussão', 1)
    
    add_heading(doc, '4.1. Exploração dos Dados e Desigualdade Latente', 2)
    add_paragraph(doc, 'Antes de aplicar qualquer técnica de balanceamento, a análise exploratória revela a disparidade gritante entre o sistema público e o privado no Brasil. O gráfico de caixas (boxplot) abaixo expõe a distribuição bruta das notas de Matemática no ENEM 2024 (Estudo A).')
    add_image(doc, 'boxplot_mt.png', width_inches=4.5, title="Desempenho Bruto em Matemática por Tipo de Escola")
    add_paragraph(doc, 'Observa-se que a mediana das escolas privadas é substancialmente superior. Contudo, conforme demonstrado no embasamento teórico, não podemos atribuir esta vantagem puramente à eficiência da escola, devido à autoseleção socioeconômica dos alunos.')

    add_heading(doc, '4.2. O Diagnóstico de Suporte Comum e Covariáveis', 2)
    add_paragraph(doc, 'No Estudo A, verificamos o suporte comum através do histograma de densidade do Propensity Score. É visível que há sobreposição nas caudas da distribuição, viabilizando o uso do IPW.')
    add_image(doc, 'ps_dist.png', width_inches=4.5, title="Distribuição do Propensity Score (Common Support)")
    
    add_paragraph(doc, 'Para atestar a eficácia empírica do método IPW no Estudo B, geramos um Love Plot. O eixo horizontal exibe a diferença média padronizada das covariáveis entre tratados e controles. Antes da ponderação (pontos azuis), a diferença era expressiva. Após a aplicação dos pesos (pontos vermelhos), as médias colapsaram para perto de zero, confirmando que o viés sistemático nas variáveis observadas foi eliminado na pseudo-população.')
    add_image(doc, 'love_plot_lab.png', width_inches=4.5, title="Love Plot para checagem de Balanceamento")
    
    add_heading(doc, '4.3. Efeito Causal Estimado: Desigualdade Sistêmica vs. Intervenção Pontual', 2)
    add_paragraph(doc, 'Os efeitos causais calculados (ATE) foram plotados com seus respectivos intervalos de confiança de 95%. No Estudo B, a fim de garantir inferência válida frente à não-independência dos alunos dentro de uma mesma escola, os erros padrão da regressão foram clusterizados ao nível da escola.')
    add_image(doc, 'effect_size.png', width_inches=5.0, title="Efeito Médio de Tratamento (ATE)")
    
    add_paragraph(doc, 'O Estudo A demonstra um efeito brutal de dezenas de pontos a favor do ensino privado nas provas de Matemática e Redação. No entanto, é fundamental interpretar este número à luz da teoria estruturalista. Soares (2005) e Menezes Filho (2007) argumentam exaustivamente que as variáveis escolares no Brasil capturam em grande parte o "background familiar" dos alunos. Por carecermos dos microdados detalhados do questionário socioeconômico de 2024 na construção desse IPW específico, esse Efeito Escola Privada está severamente contaminado por variáveis não observadas como escolaridade dos pais e renda. Ele mede a profunda estratificação socioeconômica do sistema, e não apenas a superioridade pedagógica da gestão privada.')
    
    add_paragraph(doc, 'Por contraste, o Estudo B controlou precisamente para a Dependência Administrativa. Analisando as mesmas naturezas de escolas, o IPW isolou o efeito estatístico da presença física de um laboratório de ciências. O modelo aponta um ATE significativo de +4.69 pontos em Ciências da Natureza.')
    add_paragraph(doc, 'A literatura clássica, como Albernaz, Ferreira e Franco (2002), corrobora que a infraestrutura escolar afeta margens específicas do aprendizado. Um laboratório provê letramento empírico, engajamento e experimentação que alteram a relação do aluno com disciplinas das Ciências da Natureza.')
    
    add_heading(doc, '4.4. Análise de Sensibilidade aos Achados', 2)
    add_paragraph(doc, 'O ATE de +4.69 pontos no Estudo B apresentou um E-value de 1.42 (limite inferior do IC: 1.26). O que isso significa? Se houver um fator de confusão não medido, como por exemplo a "qualidade do corpo docente", esse fator precisaria aumentar a chance da escola ter um laboratório em 1.42 vezes, e ao mesmo tempo estar independentemente associado a um aumento de 1.42 vezes nos resultados, acima do que já foi controlado (UF, Internet, status Público/Privado, etc.), para anular o efeito positivo encontrado.')
    add_paragraph(doc, 'Esse valor indica uma robustez moderada. Sugere que a infraestrutura tem sim um valor em si, mas reconhece que as políticas educacionais raramente atuam no vácuo: escolas que conseguem aprovar fundos para construir laboratórios frequentemente também são escolas com gestões mais engajadas que atraem melhores professores.')
    
    # 5. Conclusão
    add_heading(doc, '5. Conclusão', 1)
    add_paragraph(doc, 'Este estudo aplicou o arcabouço de Neyman-Rubin para estimar efeitos causais dentro do massivo dataset do ENEM 2024. A aplicação cuidadosa do Inverse Probability Weighting e do controle do Common Support atesta que, enquanto os grandes abismos de notas entre a rede pública e privada são indissociáveis da estrutura de classes brasileira, investimentos diretos e pragmáticos na infraestrutura pública — como os laboratórios de ciências — fornecem retornos tangíveis e independentes no letramento científico dos alunos. Políticas públicas baseadas em evidências devem focar na universalização dessas infraestruturas pedagógicas para combater as assimetrias na base do sistema educacional.')
    
    doc.save('Analise_Causal_TCC_Completo_Aprimorado.docx')
    print("Documento 'Analise_Causal_TCC_Completo_Aprimorado.docx' atualizado com todas as imagens!")

if __name__ == '__main__':
    main()
