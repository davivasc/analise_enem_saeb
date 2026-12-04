import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code" and len(cell["source"]) > 0 and "# 5.4 O \"Prêmio\" do Instituto Federal" in cell["source"][0]:
        cell["source"] = [
            "# 5.4 O \"Prêmio\" do Instituto Federal (Federal vs. Estadual/Municipal - 2022)\n",
            "cols_if = ['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002']\n",
            "df_if = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_if)\n",
            "\n",
            "if not df_if.empty:\n",
            "    df_if = df_if[df_if['TP_PRESENCA_MT'] == 1.0].dropna()\n",
            "    \n",
            "    # Focar apenas no ecossistema público (Federal, Estadual, Municipal)\n",
            "    df_if = df_if[df_if['TP_DEPENDENCIA_ADM_ESC'].isin([1, 2, 3])].copy()\n",
            "    df_if['IS_FEDERAL'] = (df_if['TP_DEPENDENCIA_ADM_ESC'] == 1).astype(int)\n",
            "    \n",
            "    df_if['Renda'] = df_if['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)\n",
            "    df_if['Escolaridade_Mae'] = df_if['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)\n",
            "    \n",
            "    if df_if['IS_FEDERAL'].nunique() > 1:\n",
            "        model_ps_if = smf.logit('IS_FEDERAL ~ Renda + Escolaridade_Mae + C(SG_UF_ESC)', data=df_if).fit(disp=False)\n",
            "        df_if['ps'] = np.clip(model_ps_if.predict(df_if), 0.01, 0.99)\n",
            "        df_if['weight'] = np.where(df_if['IS_FEDERAL'] == 1, 1 / df_if['ps'], 1 / (1 - df_if['ps']))\n",
            "        \n",
            "        plot_common_support(df_if, 'ps', 'IS_FEDERAL', title=\"Suporte Comum: Instituto Federal\")\n",
            "        plot_covariate_balance(df_if, ['Renda', 'Escolaridade_Mae'], 'IS_FEDERAL', 'weight', title=\"Love Plot: Instituto Federal\")\n",
            "        \n",
            "        wls_if = smf.wls('NU_NOTA_MT ~ IS_FEDERAL', data=df_if, weights=df_if['weight']).fit(cov_type='HC1')\n",
            "        p_val_wlsif = wls_if.pvalues['IS_FEDERAL']\n",
            "        ci_wlsif = wls_if.conf_int().loc['IS_FEDERAL']\n",
            "        e_val_if, _ = calculate_e_value(wls_if.params['IS_FEDERAL'], wls_if.bse['IS_FEDERAL'], df_if['NU_NOTA_MT'].std())\n",
            "        \n",
            "        print('=== O \"Prêmio\" do Instituto Federal (2022) ===')\n",
            "        print(f\"Comparado a outras escolas públicas, estudar em um Instituto Federal garante um bônus causal de {wls_if.params['IS_FEDERAL']:.2f} pontos em Matemática.\")\n",
            "        print(f\"E-value de robustez: {e_val_if:.2f}\")\n",
            "        print(f\"Significância Estatística: p-value = {p_val_wlsif:.4f} | IC 95% = [{ci_wlsif[0]:.2f}, {ci_wlsif[1]:.2f}]\\n\")\n"
        ]

    # Also need to update the forest plot synthesis if it says "Instituto Federal (2024)"
    if cell["cell_type"] == "code" and len(cell["source"]) > 0 and "# SÍNTESE: Forest Plot dos ATEs" in cell["source"][1]:
        new_source = []
        for line in cell["source"]:
            if "Instituto Federal (2024)" in line:
                line = line.replace("Instituto Federal (2024)", "Instituto Federal (2022)")
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

