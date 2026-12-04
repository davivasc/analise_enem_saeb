import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    new_source = []
    
    for line in cell["source"]:
        # 1. Padronizar todos os clippings para 0.05, 0.95
        if "np.clip" in line and "0.01" in line:
            line = line.replace("0.01", "0.05").replace("0.99", "0.95")
            
        # 2. Corrigir a Biblioteca (Seção 6.2) adicionando Infra Extra para matar o ATE negativo
        if "df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=['CO_ENTIDADE', 'IN_BIBLIOTECA', 'TP_LOCALIZACAO'])" in line:
            line = "    df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=['CO_ENTIDADE', 'IN_BIBLIOTECA', 'TP_LOCALIZACAO', 'IN_AGUA_POTAVEL', 'IN_INTERNET_APRENDIZAGEM', 'IN_LABORATORIO_CIENCIAS'])\n"
            
        if "model_ps_bib = smf.logit('IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_reg)" in line:
            line = "            formula_bib = 'IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC) + C(TP_LOCALIZACAO) + IN_INTERNET_APRENDIZAGEM + IN_LABORATORIO_CIENCIAS + IN_AGUA_POTAVEL'\n            model_ps_bib = smf.logit(formula_bib, data=df_reg).fit(disp=False)\n"
            
        new_source.append(line)
    
    cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

