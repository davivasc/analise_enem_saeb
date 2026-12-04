import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # Seção 5.3 (Escola Rural)
    if "# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])" in line:
                line = "    df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'SG_UF_ESC'])\n"
            if "model_ps_b5 = smf.logit('RURAL ~ C(TP_DEPENDENCIA) + IN_BIBLIOTECA'" in line:
                line = "        model_ps_b5 = smf.logit('RURAL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + IN_BIBLIOTECA', data=df_b5).fit(disp=False)\n"
            if "plot_covariate_balance(df_b5, ['Renda', 'IN_BIBLIOTECA']" in line: # Also, 'Renda' is not a variable here anymore since we moved to 2024
                line = "        plot_covariate_balance(df_b5, ['IN_BIBLIOTECA'], 'RURAL', 'weight', title=\"Love Plot: Escola Rural\")\n"
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

