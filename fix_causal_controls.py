import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # ---------------------------------------------------------
    # 1. Ajuste Seção 3.3 (Impacto do Isolamento 2022)
    # ---------------------------------------------------------
    if "# 3.3 Impacto do Modelo de Estudo na Pandemia" in source_str or "# 3.4 Efeito Causal do \"Isolamento Pandêmico\"" in source_str:
        if "cols_2022_comp = ['NU_NOTA_REDACAO', 'TP_ESCOLA', 'TP_SEXO']" in source_str:
            new_source = []
            for line in cell["source"]:
                if "cols_2022_comp = " in line:
                    line = "    cols_2022_comp = ['NU_NOTA_REDACAO', 'TP_ESCOLA', 'TP_SEXO', 'Q006', 'Q002']\n"
                if "df_hab_merge['is_female'] =" in line:
                    new_source.append("    df_hab_merge['Escolaridade_Mae'] = df_hab_merge['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)\n")
                    new_source.append("    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n")
                    new_source.append("    df_hab_merge['Renda_Num'] = df_hab_merge['Q006'].map(renda_map)\n")
                    new_source.append(line)
                    continue
                if "model_ps = smf.logit('is_remote ~ is_female + is_private'" in line:
                    line = "        model_ps = smf.logit('is_remote ~ is_female + is_private + Renda_Num + Escolaridade_Mae', data=df_hab_merge).fit(disp=False)\n"
                new_source.append(line)
            cell["source"] = new_source

    # ---------------------------------------------------------
    # 2. Ajuste Seção 4.4 (Tela Grande 2022)
    # ---------------------------------------------------------
    if "# ANÁLISE 5: Infraestrutura Digital Qualitativa" in source_str:
        if "cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006']" in source_str:
            new_source = []
            for line in cell["source"]:
                if "cols_enem_5 = " in line:
                    line = "cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006', 'Q002', 'TP_ESCOLA']\n"
                if "df_dig['Renda_Num'] =" in line:
                    new_source.append(line)
                    new_source.append("        df_dig['MAE_SUPERIOR'] = df_dig['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n")
                    new_source.append("        df_dig['ESCOLA_PRIVADA'] = (df_dig['TP_ESCOLA'] == 3).astype(int)\n")
                    continue
                if "model_ps5 = smf.logit('TEM_PC ~ Renda_Num'" in line:
                    line = "        model_ps5 = smf.logit('TEM_PC ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_dig).fit(disp=False)\n"
                new_source.append(line)
            cell["source"] = new_source

    # ---------------------------------------------------------
    # 3. Ajuste Seção 6.1 (Laboratório de Ciências)
    # ---------------------------------------------------------
    if "# 6.1 Efeito Causal do Laboratório de Ciências" in source_str:
        if "cols_censo_lab = ['CO_ENTIDADE'" in source_str:
            new_source = []
            for line in cell["source"]:
                if "cols_censo_lab = " in line:
                    line = "cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n"
                if "formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA)" in line:
                    line = "    formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + C(TP_LOCALIZACAO) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'\n"
                new_source.append(line)
            cell["source"] = new_source

    # ---------------------------------------------------------
    # 4. Ajuste Seção 6.2 (Biblioteca)
    # ---------------------------------------------------------
    if "# 6.2 Efeito de Infraestrutura: Biblioteca Escolar (IPW 2024)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024" in line:
                line = "df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=['CO_ENTIDADE', 'IN_BIBLIOTECA', 'TP_LOCALIZACAO'])\n"
            if "model_ps_bib = smf.logit('IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC)'" in line:
                line = "            model_ps_bib = smf.logit('IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_reg).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 5. Ajuste Seção 6.4 (Superlotação)
    # ---------------------------------------------------------
    if "# ANÁLISE 1: O Efeito Causal da Razão Aluno/Professor (Superlotação)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA'" in line:
                line = "cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n"
            if "model_ps = smf.logit('SUPERLOTADA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "            model_ps = smf.logit('SUPERLOTADA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_1).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 6. Ajuste Seção 6.5 (Grêmio)
    # ---------------------------------------------------------
    if "# ANÁLISE: O Impacto da Gestão Participativa (Grêmio)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "        model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_a).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source
        
    # ---------------------------------------------------------
    # 7. Ajuste Seção 6.6 (Lab Info)
    # ---------------------------------------------------------
    if "# ANÁLISE: O Impacto do Laboratório de Informática (Geral Escolar)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "        model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_full).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 8. Ajuste Seção 6.7 (Bem Estar)
    # ---------------------------------------------------------
    if "# ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "censo_cols = ['CO_ENTIDADE', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA']" in line:
                line = "censo_cols = ['CO_ENTIDADE', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n"
            if "model_ps_b = smf.logit('BEM_ESTAR ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "        model_ps_b = smf.logit('BEM_ESTAR ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_full).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

