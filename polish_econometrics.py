import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # ---------------------------------------------------------
    # 1. Seção 3.4 (Isolamento Severo)
    # ---------------------------------------------------------
    if "# 3.4 Efeito Causal do \"Isolamento Pandêmico\"" in source_str:
        new_source = []
        for line in cell["source"]:
            if "cols_2022_comp = ['NU_NOTA_REDACAO', 'TP_ESCOLA', 'TP_SEXO']" in line:
                line = "    cols_2022_comp = ['NU_NOTA_REDACAO', 'TP_ESCOLA', 'TP_SEXO', 'Q006', 'Q002']\n"
            if "df_hab_merge['is_female'] = (df_hab_merge['TP_SEXO'] == 'F').astype(int)" in line:
                new_source.append(line)
                new_source.append("    df_hab_merge['Escolaridade_Mae'] = df_hab_merge['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)\n")
                new_source.append("    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n")
                new_source.append("    df_hab_merge['Renda_Num'] = df_hab_merge['Q006'].map(renda_map)\n")
                new_source.append("    df_hab_merge = df_hab_merge.dropna(subset=['Renda_Num', 'Escolaridade_Mae'])\n")
                continue
            if "model_ps = smf.logit('ISOLAMENTO_SEVERO ~ C(TP_ESCOLA) + C(TP_SEXO)'" in line:
                line = "        model_ps = smf.logit('ISOLAMENTO_SEVERO ~ C(TP_ESCOLA) + C(TP_SEXO) + Renda_Num + Escolaridade_Mae', data=df_a2).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 2. Seção 4.5 (Fadiga Domiciliar)
    # ---------------------------------------------------------
    if "# ANÁLISE 6: Fadiga Domiciliar" in source_str:
        new_source = []
        for line in cell["source"]:
            if "cols_fadiga = ['NU_NOTA_MT', 'Q006', 'Q005', 'TP_PRESENCA_MT']" in line:
                line = "cols_fadiga = ['NU_NOTA_MT', 'Q006', 'Q005', 'TP_PRESENCA_MT', 'Q002', 'TP_ESCOLA']\n"
            if "df_fadiga['Renda_Num'] = df_fadiga['Q006'].map(renda_map)" in line:
                new_source.append(line)
                new_source.append("    df_fadiga['MAE_SUPERIOR'] = df_fadiga['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n")
                new_source.append("    df_fadiga['ESCOLA_PRIVADA'] = (df_fadiga['TP_ESCOLA'] == 3).astype(int)\n")
                continue
            if "model_ps_fadiga = smf.logit('FADIGA_LAR ~ C(Renda_Num)', data=df_fadiga)" in line:
                line = "        model_ps_fadiga = smf.logit('FADIGA_LAR ~ C(Renda_Num) + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_fadiga).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 3. Seções 6.4, 6.5 e 6.6 (Trindade Institucional)
    # ---------------------------------------------------------
    # 6.4 Superlotação
    if "ANÁLISE 1: O Efeito Causal da Razão Aluno/Professor" in source_str:
        new_source = []
        for line in cell["source"]:
            if "cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA']" in line:
                line = "cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n"
            if "model_ps = smf.logit('SUPERLOTADA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "            model_ps = smf.logit('SUPERLOTADA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_1).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # 6.5 Grêmio
    if "ANÁLISE: O Impacto da Gestão Participativa" in source_str:
        new_source = []
        for line in cell["source"]:
            if "model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "        model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_a).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # 6.6 Lab Info
    if "ANÁLISE: O Impacto do Laboratório de Informática (Geral Escolar)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)'" in line:
                line = "        model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_full).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 4. Efeitos Fixos no DiD (Seção 7)
    # ---------------------------------------------------------
    if "Setup dos Dados para DiD" in source_str:
        new_source = []
        for line in cell["source"]:
            if "cols_did = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q024', 'TP_PRESENCA_MT']" in line:
                line = "cols_did = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q024', 'TP_PRESENCA_MT', 'SG_UF_ESC']\n"
            if "df_did = pd.concat([df_2019, df_2022]" in line:
                line = "    df_did = pd.concat([df_2019, df_2022], ignore_index=True).dropna(subset=['Q006', 'TP_ESCOLA', 'Q024', 'TP_PRESENCA_MT', 'SG_UF_ESC'])\n"
            if "wls_did_1 = smf.ols('NU_NOTA_MT ~ is_private * Post', data=df_escola)" in line:
                line = "    wls_did_1 = smf.ols('NU_NOTA_MT ~ is_private * Post + C(SG_UF_ESC)', data=df_escola).fit(cov_type='HC1')\n"
            if "wls_did_2 = smf.ols('NU_NOTA_MT ~ TEM_PC * Post', data=df_pc)" in line:
                line = "    wls_did_2 = smf.ols('NU_NOTA_MT ~ TEM_PC * Post + C(SG_UF_ESC)', data=df_pc).fit(cov_type='HC1')\n"
            if "logit_did_3 = smf.logit('FALTOU ~ EXTREMA_POBREZA * Post', data=df_evasao)" in line:
                line = "    logit_did_3 = smf.logit('FALTOU ~ EXTREMA_POBREZA * Post + C(SG_UF_ESC)', data=df_evasao).fit(disp=False)\n"
            new_source.append(line)
        cell["source"] = new_source

    # ---------------------------------------------------------
    # 5. Padronização da Renda em 5.2 e 5.4
    # ---------------------------------------------------------
    if "ATE: Escola Privada vs Nota Matemática e Redação" in source_str:
        new_source = []
        for line in cell["source"]:
            if "df_ipw['Renda'] = df_ipw['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)" in line:
                new_source.append("    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n")
                line = "    df_ipw['Renda_Num'] = df_ipw['Q006'].map(renda_map)\n"
            if "model_ps = smf.logit('is_private ~ Renda + Escolaridade_Mae + C(SG_UF_ESC)'" in line:
                line = "        model_ps = smf.logit('is_private ~ C(Renda_Num) + Escolaridade_Mae + C(SG_UF_ESC)', data=df_ipw).fit(disp=False)\n"
            if "plot_covariate_balance(df_ipw, ['Renda', 'Escolaridade_Mae']" in line:
                line = "        plot_covariate_balance(df_ipw, ['Renda_Num', 'Escolaridade_Mae'], 'is_private', 'weight', title=\"Love Plot: Escola Privada\")\n"
            new_source.append(line)
        cell["source"] = new_source

    if "O \"Prêmio\" do Instituto Federal (Federal vs. Estadual/Municipal - 2023)" in source_str:
        new_source = []
        for line in cell["source"]:
            if "df_if['Renda'] = df_if['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)" in line:
                new_source.append("    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n")
                line = "    df_if['Renda_Num'] = df_if['Q006'].map(renda_map)\n"
            if "model_ps_if = smf.logit('IS_FEDERAL ~ Renda + Escolaridade_Mae + C(SG_UF_ESC)'" in line:
                line = "        model_ps_if = smf.logit('IS_FEDERAL ~ C(Renda_Num) + Escolaridade_Mae + C(SG_UF_ESC)', data=df_if).fit(disp=False)\n"
            if "plot_covariate_balance(df_if, ['Renda', 'Escolaridade_Mae']" in line:
                line = "        plot_covariate_balance(df_if, ['Renda_Num', 'Escolaridade_Mae'], 'IS_FEDERAL', 'weight', title=\"Love Plot: Instituto Federal\")\n"
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)
