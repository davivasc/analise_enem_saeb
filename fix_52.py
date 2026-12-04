import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code" and len(cell["source"]) > 0 and "# 5.2 ATE: Escola Privada vs Nota Matemática e Redação" in cell["source"][0]:
        cell["source"] = [
            "# 5.2 ATE: Escola Privada vs Nota Matemática e Redação (2022 - Controle por Confundidores Individuais)\n",
            "cols_ipw = ['TP_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT', 'Q006', 'Q002']\n",
            "df_ipw = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_ipw)\n",
            "\n",
            "if not df_ipw.empty:\n",
            "    df_ipw = df_ipw[df_ipw['TP_PRESENCA_MT'] == 1.0].dropna()\n",
            "    df_ipw = df_ipw[df_ipw['TP_ESCOLA'].isin([2, 3])].copy()\n",
            "    df_ipw['is_private'] = (df_ipw['TP_ESCOLA'] == 3).astype(int)\n",
            "\n",
            "    df_ipw['Renda'] = df_ipw['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)\n",
            "    df_ipw['Escolaridade_Mae'] = df_ipw['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)\n",
            "\n",
            "    if df_ipw['is_private'].nunique() > 1:\n",
            "        model_ps = smf.logit('is_private ~ Renda + Escolaridade_Mae + C(SG_UF_ESC)', data=df_ipw).fit(disp=False)\n",
            "        df_ipw['ps'] = np.clip(model_ps.predict(df_ipw), 0.01, 0.99)\n",
            "        df_ipw['weight'] = np.where(df_ipw['is_private'] == 1, 1 / df_ipw['ps'], 1 / (1 - df_ipw['ps']))\n",
            "\n",
            "        plot_common_support(df_ipw, 'ps', 'is_private', title=\"Suporte Comum: Escola Privada\")\n",
            "        plot_covariate_balance(df_ipw, ['Renda', 'Escolaridade_Mae'], 'is_private', 'weight', title=\"Love Plot: Escola Privada\")\n",
            "        \n",
            "        wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')\n",
            "        wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')\n",
            "\n",
            "        print('=== ATE: Escola Privada (2022) ===')\n",
            "        print(f\"Impacto Causal em Matemática: {wls_model_mt.params['is_private']:.2f} pontos. (p-value: {wls_model_mt.pvalues['is_private']:.4f})\")\n",
            "        print(f\"Impacto Causal em Redação: {wls_model_redacao.params['is_private']:.2f} pontos. (p-value: {wls_model_redacao.pvalues['is_private']:.4f})\")\n",
            "\n",
            "        fig, ax = plt.subplots(figsize=(8, 5))\n",
            "        coef_mt, err_mt = wls_model_mt.params['is_private'], wls_model_mt.conf_int().loc['is_private'][1] - wls_model_mt.params['is_private']\n",
            "        coef_redacao, err_redacao = wls_model_redacao.params['is_private'], wls_model_redacao.conf_int().loc['is_private'][1] - wls_model_redacao.params['is_private']\n",
            "        ax.errorbar([coef_mt, coef_redacao], [0, 1], xerr=[err_mt, err_redacao], fmt='o', capsize=5, markersize=8, color='firebrick')\n",
            "        ax.set_yticks([0, 1])\n",
            "        ax.set_yticklabels(['Matemática (2022)', 'Redação (2022)'])\n",
            "        ax.set_title('ATE de Escolas Privadas vs Públicas (IPW)')\n",
            "        ax.set_xlabel('Ganho Causal de Pontos (Privada - Pública)')\n",
            "        ax.axvline(0, color='k', linestyle='--')\n",
            "        plt.show()\n"
        ]

    if cell["cell_type"] == "code" and len(cell["source"]) > 0 and "# 5.1 ATE: Escola Privada vs Nota Matemática (2022" in cell["source"][0]:
        cell["source"] = [
            "# A análise de escola privada (antiga 5.1) foi unificada na seção 5.2 \n",
            "# para cobrir Matemática e Redação usando os mesmos controles (2022).\n"
        ]
        
    if cell["cell_type"] == "code" and len(cell["source"]) > 1 and "# SÍNTESE: Forest Plot dos ATEs" in cell["source"][1]:
        new_source = []
        for line in cell["source"]:
            if "'wls_22' in locals():" in line:
                line = line.replace("'wls_22'", "'wls_model_mt'")
            if "wls_22.params" in line:
                line = line.replace("wls_22.params", "wls_model_mt.params")
            if "wls_22.bse" in line:
                line = line.replace("wls_22.bse", "wls_model_mt.bse")
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

