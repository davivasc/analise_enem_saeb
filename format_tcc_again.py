import re

with open("tcc.tex", "r", encoding="utf-8") as f:
    text = f.read()

replacements = [
    (r", o uso de Estimadores Duplamente Robustos \(\textit{Doubly Robust Estimation}\)", ""),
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
    (r"A equação linear responsável por extrair o resultado final (Mínimos Quadrados Ponderados, ou WLS) inclui novamente as variáveis de controle em seu modelo:", r"A equação linear do desfecho (Mínimos Quadrados Ponderados, ou WLS) utiliza os pesos para estimar o efeito causal direto:"),
    (r"Y = \beta_0 + \beta_1 T + \beta_2 X_1 + \dots + \beta_n X_n + \epsilon", r"Y = \beta_0 + \beta_1 T + \epsilon"),
    (r"A principal força desse modelo híbrido é que a estimativa do Efeito Causal \beta_1 será correta desde que pelo menos uma das duas equações (o cálculo do Propensity Score ou a equação da Regressão WLS) esteja bem desenhada.", r"A principal força dessa regressão ponderada é extrair o Efeito Causal $\beta_1$ isolando o viés de seleção a partir do balanceamento prévio das amostras no cálculo do IPW."),
    # Update methodology explanation in Section 8.1
    (r"não só serviram para calcular os pesos do IPW, mas também foram inseridas novamente na equação final do desfecho:", r"serviram para calcular os pesos do IPW que reponderam a equação final do desfecho:"),
    (r"Y = \beta_0 + \beta_1 T + \beta_2 INSE\_ALUNO + \beta_3 Escolaridade\_Mae + \dots + \epsilon", r"Y = \beta_0 + \beta_1 T + \epsilon")
]

for old, new in replacements:
    text = text.replace(old, new)

with open("tcc.tex", "w", encoding="utf-8") as f:
    f.write(text)

print("Formatting applied successfully.")
