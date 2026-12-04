import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # 1. Correção Seção 3.4
    if "# 3.4 Efeito Causal do \"Isolamento Pandêmico\"" in source_str:
        new_source = []
        for line in cell["source"]:
            if "model_ps = smf.logit('ISOLAMENTO_SEVERO ~ C(TP_ESCOLA) + C(TP_SEXO) + Renda_Num + Escolaridade_Mae'" in line:
                line = "        model_ps = smf.logit('ISOLAMENTO_SEVERO ~ C(TP_ESCOLA) + C(TP_SEXO) + C(Renda_Num) + Escolaridade_Mae', data=df_a2).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # 2. Correção Seção 5.3 (Escola Rural)
    if "# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)" in source_str:
        new_source = []
        skip_next = False
        for line in cell["source"]:
            if skip_next:
                skip_next = False
                continue
                
            if "X_b5 = pd.get_dummies(df_b5[['TP_DEPENDENCIA', 'IN_BIBLIOTECA']], columns=['TP_DEPENDENCIA'], drop_first=True)" in line:
                # Replace with statsmodels format
                line = "        model_ps_b5 = smf.logit('RURAL ~ C(TP_DEPENDENCIA) + IN_BIBLIOTECA', data=df_b5).fit(disp=False)\n"
                skip_next = True # skips the LogisticRegression().fit line
                
            if "df_b5['ps'] = np.clip(model_ps_b5.predict_proba(X_b5)[:, 1], 0.01, 0.99)" in line:
                line = "        df_b5['ps'] = np.clip(model_ps_b5.predict(df_b5), 0.01, 0.99)\n"
                
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

