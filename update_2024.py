import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # 5.2 ATE: Escola Privada 2024
    if "# 5.2 ATE: Escola Privada vs Nota Matemática e Redação (2024" in source_str:
        cell["source"] = [
            "# 5.2 ATE: Escola Privada vs Nota Matemática e Redação (2024)\n",
            "# NOTA: Devido à impossibilidade de vínculo individual com o questionário em 2024,\n",
            "# esta análise foca no efeito institucional controlando por Estado e Localização.\n",
            "cols_ipw_res = ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']\n",
            "df_ipw = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_ipw_res)\n",
            "\n",
            "if not df_ipw.empty:\n",
            "    df_ipw = df_ipw[df_ipw['TP_PRESENCA_MT'] == 1.0].dropna()\n",
            "    df_ipw = df_ipw[df_ipw['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])].copy()\n",
            "    df_ipw['is_private'] = (df_ipw['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)\n",
            "\n",
            "    # Propensity Score usando apenas dados geográficos e administrativos (Resultados)\n",
            "    model_ps = smf.logit('is_private ~ C(SG_UF_ESC) + C(TP_LOCALIZACAO_ESC)', data=df_ipw).fit(disp=False)\n",
            "    df_ipw['ps'] = np.clip(model_ps.predict(df_ipw), 0.01, 0.99)\n",
            "    df_ipw['weight'] = np.where(df_ipw['is_private'] == 1, 1 / df_ipw['ps'], 1 / (1 - df_ipw['ps']))\n",
            "\n",
            "    wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')\n",
            "    wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')\n",
            "\n",
            "    print('=== ATE: Escola Privada (2024) ===')\n",
            "    print(f\"Impacto em Matemática: {wls_model_mt.params['is_private']:.2f} pontos.\")\n",
            "    print(f\"Impacto em Redação: {wls_model_redacao.params['is_private']:.2f} pontos.\")\n",
            "\n",
            "    fig, ax = plt.subplots(figsize=(8, 5))\n",
            "    coef_mt, err_mt = wls_model_mt.params['is_private'], wls_model_mt.conf_int().loc['is_private'][1] - wls_model_mt.params['is_private']\n",
            "    coef_redacao, err_redacao = wls_model_redacao.params['is_private'], wls_model_redacao.conf_int().loc['is_private'][1] - wls_model_redacao.params['is_private']\n",
            "    ax.errorbar([coef_mt, coef_redacao], [0, 1], xerr=[err_mt, err_redacao], fmt='o', capsize=5, markersize=8, color='firebrick')\n",
            "    ax.set_yticks([0, 1])\n",
            "    ax.set_yticklabels(['Matemática (2024)', 'Redação (2024)'])\n",
            "    ax.set_title('ATE de Escolas Privadas (IPW - Apenas Resultados 2024)')\n",
            "    ax.set_xlabel('Ganho de Pontos (Privada - Pública)')\n",
            "    ax.axvline(0, color='k', linestyle='--')\n",
            "    plt.show()\n"
        ]

    # 5.3 O Custo Causal da Escola Rural 2024
    if "# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)" in source_str:
        cell["source"] = [
            "# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)\n",
            "cols_censo_b5 = ['CO_ENTIDADE', 'TP_LOCALIZACAO', 'IN_BIBLIOTECA', 'TP_DEPENDENCIA']\n",
            "df_censo_b5 = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_b5)\n",
            "df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])\n",
            "\n",
            "if not df_censo_b5.empty and not df_res_b5.empty:\n",
            "    df_b5 = pd.merge(df_res_b5.dropna(), df_censo_b5.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "    df_b5['RURAL'] = (df_b5['TP_LOCALIZACAO'] == 2).astype(int)\n",
            "    df_b5['IN_BIBLIOTECA'] = pd.to_numeric(df_b5['IN_BIBLIOTECA'], errors='coerce')\n",
            "    df_b5 = df_b5.dropna()\n",
            "    \n",
            "    if df_b5['RURAL'].nunique() > 1:\n",
            "        # Usando Dependência Administrativa da escola como proxy socioeconômica\n",
            "        X_b5 = pd.get_dummies(df_b5[['TP_DEPENDENCIA', 'IN_BIBLIOTECA']], columns=['TP_DEPENDENCIA'], drop_first=True)\n",
            "        model_ps_b5 = LogisticRegression().fit(X_b5, df_b5['RURAL'])\n",
            "        df_b5['ps'] = np.clip(model_ps_b5.predict_proba(X_b5)[:, 1], 0.01, 0.99)\n",
            "        df_b5['weight'] = np.where(df_b5['RURAL'] == 1, 1 / df_b5['ps'], 1 / (1 - df_b5['ps']))\n",
            "        \n",
            "        plot_common_support(df_b5, 'ps', 'RURAL', title=\"Suporte Comum: Escola Rural\")\n",
            "        \n",
            "        wls_b5 = smf.wls('NU_NOTA_MT ~ RURAL', data=df_b5, weights=df_b5['weight']).fit(cov_type='HC1')\n",
            "        p_val_wlsb5 = wls_b5.pvalues['RURAL']\n",
            "        ci_wlsb5 = wls_b5.conf_int().loc['RURAL']\n",
            "        print('=== O Custo Causal da Escola Rural (2024) ===')\n",
            "        print(f\"A escola rural reduz a nota em {wls_b5.params['RURAL']:.2f} pontos (ATE).\")\n",
            "        print(f\"Significância Estatística: p-value = {p_val_wlsb5:.4f} | IC 95% = [{ci_wlsb5[0]:.2f}, {ci_wlsb5[1]:.2f}]\\n\")\n"
        ]

    # 5.4 O Prêmio IF 2024
    if "# 5.4 O \"Prêmio\" do Instituto Federal (Federal vs. Estadual/Municipal - 2024)" in source_str:
        cell["source"] = [
            "# 5.4 O \"Prêmio\" do Instituto Federal (Federal vs. Estadual/Municipal - 2024)\n",
            "cols_if = ['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'TP_PRESENCA_MT']\n",
            "df_if = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_if)\n",
            "\n",
            "if not df_if.empty:\n",
            "    df_if = df_if[df_if['TP_PRESENCA_MT'] == 1.0].dropna(subset=['NU_NOTA_MT', 'SG_UF_ESC'])\n",
            "    df_if = df_if[df_if['TP_DEPENDENCIA_ADM_ESC'].isin([1, 2, 3])].copy()\n",
            "    df_if['IS_FEDERAL'] = (df_if['TP_DEPENDENCIA_ADM_ESC'] == 1).astype(int)\n",
            "    \n",
            "    if df_if['IS_FEDERAL'].nunique() > 1:\n",
            "        model_ps_if = smf.logit('IS_FEDERAL ~ C(SG_UF_ESC)', data=df_if).fit(disp=False)\n",
            "        df_if['ps'] = np.clip(model_ps_if.predict(df_if), 0.01, 0.99)\n",
            "        df_if['weight'] = np.where(df_if['IS_FEDERAL'] == 1, 1 / df_if['ps'], 1 / (1 - df_if['ps']))\n",
            "        \n",
            "        plot_common_support(df_if, 'ps', 'IS_FEDERAL', title=\"Suporte Comum: Instituto Federal\")\n",
            "        \n",
            "        wls_if = smf.wls('NU_NOTA_MT ~ IS_FEDERAL', data=df_if, weights=df_if['weight']).fit(cov_type='HC1')\n",
            "        p_val_wlsif = wls_if.pvalues['IS_FEDERAL']\n",
            "        ci_wlsif = wls_if.conf_int().loc['IS_FEDERAL']\n",
            "        e_val_if, _ = calculate_e_value(wls_if.params['IS_FEDERAL'], wls_if.bse['IS_FEDERAL'], df_if['NU_NOTA_MT'].std())\n",
            "        \n",
            "        print('=== O \"Prêmio\" do Instituto Federal (2024) ===')\n",
            "        print(f\"Ganho causal de {wls_if.params['IS_FEDERAL']:.2f} pontos em Matemática frente a estaduais/municipais.\")\n",
            "        print(f\"E-value: {e_val_if:.2f}\")\n",
            "        print(f\"Significância: p-value = {p_val_wlsif:.4f} | IC 95% = [{ci_wlsif[0]:.2f}, {ci_wlsif[1]:.2f}]\\n\")\n"
        ]

    # 6.2 Biblioteca 2024
    if "# 6.2 Efeito de Infraestrutura: Biblioteca Escolar (IPW 2024)" in source_str:
        cell["source"] = [
            "# 6.2 Efeito de Infraestrutura: Biblioteca Escolar (IPW 2024)\n",
            "res_2024_bib = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'SG_UF_ESC', 'TP_DEPENDENCIA_ADM_ESC'])\n",
            "df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=['CO_ENTIDADE', 'IN_BIBLIOTECA'])\n",
            "\n",
            "if not res_2024_bib.empty and not df_censo_bib_df.empty:\n",
            "    df_merged_bib = pd.merge(res_2024_bib.dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT']), df_censo_bib_df.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "    \n",
            "    if not df_merged_bib.empty:\n",
            "        df_merged_bib['IN_BIBLIOTECA'] = pd.to_numeric(df_merged_bib['IN_BIBLIOTECA'], errors='coerce')\n",
            "        df_reg = df_merged_bib.dropna().copy()\n",
            "        \n",
            "        if df_reg['IN_BIBLIOTECA'].nunique() > 1:\n",
            "            model_ps_bib = smf.logit('IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC)', data=df_reg).fit(disp=False)\n",
            "            df_reg['ps'] = np.clip(model_ps_bib.predict(df_reg), 0.01, 0.99)\n",
            "            df_reg.loc[:, 'weight'] = np.where(df_reg['IN_BIBLIOTECA'] == 1, 1 / df_reg['ps'], 1 / (1 - df_reg['ps']))\n",
            "            \n",
            "            plot_common_support(df_reg, 'ps', 'IN_BIBLIOTECA', title=\"Suporte Comum: Biblioteca Escolar\")\n",
            "            \n",
            "            wls_bib = smf.wls('NU_NOTA_MT ~ IN_BIBLIOTECA', data=df_reg, weights=df_reg['weight']).fit(cov_type='HC1')\n",
            "            p_val_wlsbib = wls_bib.pvalues['IN_BIBLIOTECA']\n",
            "            ci_wlsbib = wls_bib.conf_int().loc['IN_BIBLIOTECA']\n",
            "            print('=== O Efeito Causal da Biblioteca (2024) ===')\n",
            "            print(f\"A Biblioteca Escolar garante um acréscimo médio de {wls_bib.params['IN_BIBLIOTECA']:.2f} pontos.\")\n",
            "            print(f\"Significância: p-value = {p_val_wlsbib:.4f} | IC 95% = [{ci_wlsbib[0]:.2f}, {ci_wlsbib[1]:.2f}]\\n\")\n"
        ]

    # 6.4 Superlotação 2024
    if "# 6.4 Razão Aluno/Professor: O Efeito da Superlotação Escolar (Censo 2024)" in source_str:
        # Note: I need to replace the next code cell too.
        pass

    if "# ANÁLISE 1: Razão Aluno/Professor (Proxy para Capital Humano/Adequação Docente)" in source_str:
        cell["source"] = [
            "# ==============================================================================\n",
            "# ANÁLISE 1: Razão Aluno/Professor (Proxy para Capital Humano/Adequação Docente)\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE 1: O Efeito Causal da Razão Aluno/Professor (Superlotação)\")\n",
            "print(\"=\"*60)\n",
            "\n",
            "cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA', 'IN_BIBLIOTECA']\n",
            "df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo, filter_query=\"QT_MAT_MED > 0\")\n",
            "df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])\n",
            "\n",
            "if not df_censo.empty and not df_res.empty:\n",
            "    df_censo['QT_MAT_MED'] = pd.to_numeric(df_censo['QT_MAT_MED'], errors='coerce')\n",
            "    df_censo['QT_DOC_MED'] = pd.to_numeric(df_censo['QT_DOC_MED'], errors='coerce')\n",
            "    df_censo = df_censo[(df_censo['QT_DOC_MED'] > 0)].dropna()\n",
            "    \n",
            "    df_censo['ALUNO_POR_PROF'] = df_censo['QT_MAT_MED'] / df_censo['QT_DOC_MED']\n",
            "    df_censo['SUPERLOTADA'] = (df_censo['ALUNO_POR_PROF'] > 35).astype(int)\n",
            "    \n",
            "    df_1 = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "    \n",
            "    if df_1['SUPERLOTADA'].nunique() > 1:\n",
            "        model_ps = smf.logit('SUPERLOTADA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)', data=df_1).fit(disp=False)\n",
            "        df_1['ps'] = np.clip(model_ps.predict(df_1), 0.01, 0.99)\n",
            "        df_1['weight'] = np.where(df_1['SUPERLOTADA'] == 1, 1 / df_1['ps'], 1 / (1 - df_1['ps']))\n",
            "        \n",
            "        plot_common_support(df_1, 'ps', 'SUPERLOTADA', title=\"Suporte Comum: Superlotação\")\n",
            "        \n",
            "        wls_1 = smf.wls('NU_NOTA_MT ~ SUPERLOTADA', data=df_1, weights=df_1['weight']).fit(cov_type='HC1')\n",
            "        p_val_wls1 = wls_1.pvalues['SUPERLOTADA']\n",
            "        ci_wls1 = wls_1.conf_int().loc['SUPERLOTADA']\n",
            "        print(f\"A escola SUPERLOTADA (>35 alunos/prof) impacta a nota em {wls_1.params['SUPERLOTADA']:.2f} pontos.\")\n",
            "        print(f\"Significância: p-value = {p_val_wls1:.4f} | IC 95% = [{ci_wls1[0]:.2f}, {ci_wls1[1]:.2f}]\\n\")\n"
        ]

    # 6.5 Grêmio 2024
    if "# ANÁLISE: O Impacto da Gestão Participativa (Grêmio Estudantil) 2024" in source_str:
        cell["source"] = [
            "# ==============================================================================\n",
            "# ANÁLISE: O Impacto da Gestão Participativa (Grêmio Estudantil) 2024\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE: O Impacto da Gestão Participativa (Grêmio)\")\n",
            "print(\"=\"*60)\n",
            "\n",
            "censo_cols = ['CO_ENTIDADE', 'IN_ORGAO_GREMIO_ESTUDANTIL', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n",
            "df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)\n",
            "df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])\n",
            "\n",
            "if not df_censo.empty and not df_res.empty:\n",
            "    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "\n",
            "    df_a = df_full.dropna(subset=['IN_ORGAO_GREMIO_ESTUDANTIL'])\n",
            "    if df_a['IN_ORGAO_GREMIO_ESTUDANTIL'].nunique() > 1:\n",
            "        model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)', data=df_a).fit(disp=False)\n",
            "        df_a['ps'] = np.clip(model_ps_a.predict(df_a), 0.05, 0.95)\n",
            "        df_a['weight'] = np.where(df_a['IN_ORGAO_GREMIO_ESTUDANTIL'] == 1, 1/df_a['ps'], 1/(1-df_a['ps']))\n",
            "        \n",
            "        plot_common_support(df_a, 'ps', 'IN_ORGAO_GREMIO_ESTUDANTIL', title=\"Suporte Comum: Grêmio\")\n",
            "        \n",
            "        wls_a = smf.wls('NU_NOTA_MT ~ IN_ORGAO_GREMIO_ESTUDANTIL', data=df_a, weights=df_a['weight']).fit(cov_type='HC1')\n",
            "        p_val_wlsa = wls_a.pvalues['IN_ORGAO_GREMIO_ESTUDANTIL']\n",
            "        ci_wlsa = wls_a.conf_int().loc['IN_ORGAO_GREMIO_ESTUDANTIL']\n",
            "        print(f\"Impacto do Grêmio na nota: {wls_a.params['IN_ORGAO_GREMIO_ESTUDANTIL']:.2f} pontos.\")\n",
            "        print(f\"Significância: p-value = {p_val_wlsa:.4f} | IC 95% = [{ci_wlsa[0]:.2f}, {ci_wlsa[1]:.2f}]\\n\")\n"
        ]

    # 6.6 Lab Info 2024
    if "# ANÁLISE: O Laboratório da Escola compensa a falta de PC em casa? (Dados 2024)" in source_str:
        # This one is tricky because it NEEDS Q023 from Participantes.
        # Since linkage is impossible, we must REMOVE this specific analysis or use 2022.
        # The user asked how they can be updated using ONLY Resultados 2024 and Censo 2024.
        # I will update it to note that this specific interaction is impossible in 2024.
        cell["source"] = [
            "# ==============================================================================\n",
            "# ANÁLISE: O Impacto do Laboratório de Informática (2024)\n",
            "# NOTA: A análise de compensação individual (Lab vs PC em Casa) é impossível em 2024\n",
            "# devido ao embaralhamento dos microdados. Analisamos aqui o efeito geral escolar.\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE: O Impacto do Laboratório de Informática (Geral Escolar)\")\n",
            "print(\"=\"*60)\n",
            "\n",
            "censo_cols = ['CO_ENTIDADE', 'IN_LABORATORIO_INFORMATICA', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']\n",
            "df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)\n",
            "df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])\n",
            "\n",
            "if not df_censo.empty and not df_res.empty:\n",
            "    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "    \n",
            "    if df_full['IN_LABORATORIO_INFORMATICA'].nunique() > 1:\n",
            "        model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)', data=df_full).fit(disp=False)\n",
            "        df_full['ps'] = np.clip(model_ps.predict(df_full), 0.05, 0.95)\n",
            "        df_full['weight'] = np.where(df_full['IN_LABORATORIO_INFORMATICA'] == 1, 1/df_full['ps'], 1/(1-df_full['ps']))\n",
            "        \n",
            "        wls = smf.wls('NU_NOTA_MT ~ IN_LABORATORIO_INFORMATICA', data=df_full, weights=df_full['weight']).fit(cov_type='HC1')\n",
            "        print(f\"Efeito causal geral do Laboratório de Informática: {wls.params['IN_LABORATORIO_INFORMATICA']:.2f} pontos.\")\n",
            "        print(f\"Significância: p-value = {wls.pvalues['IN_LABORATORIO_INFORMATICA']:.4f}\\n\")\n"
        ]

    # 6.7 Bem-Estar 2024
    if "# ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório) 2024" in source_str:
        cell["source"] = [
            "# ==============================================================================\n",
            "# ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório) 2024\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório)\")\n",
            "print(\"=\"*60)\n",
            "\n",
            "censo_cols = ['CO_ENTIDADE', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA']\n",
            "df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)\n",
            "df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])\n",
            "\n",
            "if not df_censo.empty and not df_res.empty:\n",
            "    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')\n",
            "    df_full['BEM_ESTAR'] = ((df_full['IN_QUADRA_ESPORTES'] == 1) & (df_full['IN_REFEITORIO'] == 1)).astype(int)\n",
            "    \n",
            "    if df_full['BEM_ESTAR'].nunique() > 1:\n",
            "        model_ps_b = smf.logit('BEM_ESTAR ~ C(TP_DEPENDENCIA) + C(SG_UF_ESC)', data=df_full).fit(disp=False)\n",
            "        df_full['ps'] = np.clip(model_ps_b.predict(df_full), 0.05, 0.95)\n",
            "        df_full['weight'] = np.where(df_full['BEM_ESTAR'] == 1, 1/df_full['ps'], 1/(1-df_full['ps']))\n",
            "        \n",
            "        wls_b = smf.wls('NU_NOTA_MT ~ BEM_ESTAR', data=df_full, weights=df_full['weight']).fit(cov_type='HC1')\n",
            "        print(f\"Impacto da Infra de Bem-Estar: {wls_b.params['BEM_ESTAR']:.2f} pontos.\")\n",
            "        print(f\"Significância: p-value = {wls_b.pvalues['BEM_ESTAR']:.4f}\\n\")\n"
        ]

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

