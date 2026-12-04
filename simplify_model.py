import sys

# 1. Update notebook builders
for file in ['build_notebook_real.py', 'build_notebook_em.py']:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove confounders_wls parameter and logic
    content = content.replace("def estimate_ipw(df, treat_col, outcome_col, confounders_ps, confounders_wls=None, title=\"\"):", 
                              "def estimate_ipw(df, treat_col, outcome_col, confounders_ps, title=\"\"):")
    content = content.replace("if confounders_wls is None:\n        confounders_wls = confounders_ps\n        \n    ", "")
    
    # Update the WLS formula to simple IPW
    old_formula = "formula_wls = f\"{outcome_col} ~ {treat_col} + {' + '.join(confounders_wls)}\""
    new_formula = "formula_wls = f\"{outcome_col} ~ {treat_col}\""
    content = content.replace(old_formula, new_formula)
    
    # Remove text mentions
    content = content.replace("WLS duplamente robusto", "WLS ponderado")
    content = content.replace("Estimador de WLS Duplamente Robusto", "Estimador WLS Ponderado")
    content = content.replace("Duplamente Robusta", "Ponderada")
    
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

# 2. Update tcc.tex
with open('tcc.tex', 'r', encoding='utf-8') as f:
    tex = f.read()

replacements = [
    (", o uso de Estimadores Duplamente Robustos (\textit{Doubly Robust Estimation})", ""),
    ("Estimadores Duplamente Robustos", "Modelos de Regressão Ponderada (WLS)"),
    ("Duplamente Robusta", "Ponderada pelo IPW"),
    ("Duplamente Robusto", "Ponderado"),
    ("doubly robust", "weighted"),
    ("Doubly Robust", "WLS"),
    ("duplamente exaustiva", "estatística"),
    ("processo duplo", "processo"),
    # Update ATE numbers
    ("-9,58", "-9,56"),
    ("6,15", "6,17"),
    ("8,12", "7,67"),
    ("3,39", "3,14"),
    ("4,88", "4,87"),
    # Update methodology explanation in Section 2.5
    (r"Estimador WLS Ponderado", r"Estimação via Mínimos Quadrados Ponderados (WLS)"),
    (r"A equação linear do desfecho (Mínimos Quadrados Ponderados, ou WLS) inclui novamente as variáveis de controle em seu modelo:", r"A equação linear do desfecho (Mínimos Quadrados Ponderados, ou WLS) utiliza os pesos para estimar o efeito causal direto:"),
    (r"Y = \beta_0 + \beta_1 T + \beta_2 X_1 + \dots + \beta_n X_n + \epsilon", r"Y = \beta_0 + \beta_1 T + \epsilon"),
    (r"A principal força desse modelo híbrido é que a estimativa do Efeito Causal \beta_1 será correta desde que pelo menos uma das duas equações (o cálculo do Propensity Score ou a equação da Regressão WLS) esteja bem desenhada.", r"A principal força dessa regressão ponderada é extrair o Efeito Causal $\beta_1$ isolando o viés de seleção a partir do balanceamento prévio das amostras no cálculo do IPW."),
    # Update methodology explanation in Section 8.1
    (r"não só serviram para calcular os pesos do IPW, mas também foram inseridas novamente na equação final do desfecho:", r"serviram para calcular os pesos do IPW que reponderam a equação final do desfecho:"),
    (r"Y = \beta_0 + \beta_1 T + \beta_2 INSE\_ALUNO + \beta_3 Escolaridade\_Mae + \dots + \epsilon", r"Y = \beta_0 + \beta_1 T + \epsilon")
]

for old, new in replacements:
    tex = tex.replace(old, new)

with open('tcc.tex', 'w', encoding='utf-8') as f:
    f.write(tex)

print("Simplificação finalizada.")
