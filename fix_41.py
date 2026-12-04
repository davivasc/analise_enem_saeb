import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code" and "4.1 A Inércia Cultural: Impacto da Escolaridade Materna" in "".join(cell["source"]):
        new_source = [
            "# 4.1 A Inércia Cultural: Impacto da Escolaridade Materna (2022)\n",
            "cols_socio = ['NU_NOTA_MT', 'Q002', 'Q006', 'TP_PRESENCA_MT', 'TP_ESCOLA']\n",
            "df_socio = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_socio)\n",
            "\n",
            "if not df_socio.empty:\n",
            "    df_socio = df_socio[df_socio['TP_PRESENCA_MT'] == 1].dropna()\n",
            "    \n",
            "    def map_escolaridade(x):\n",
            "        if x in ['A', 'B', 'C', 'D']: return 'Até EM Incompleto'\n",
            "        elif x == 'E': return 'EM Completo'\n",
            "        elif x in ['F', 'G']: return 'Ensino Superior/Pós'\n",
            "        else: return 'Não Sabe'\n",
            "    \n",
            "    df_socio['Escolaridade_Mae'] = df_socio['Q002'].apply(map_escolaridade)\n",
            "\n",
            "    plt.figure(figsize=(8, 6))\n",
            "    sns.boxplot(x='Escolaridade_Mae', y='NU_NOTA_MT', data=df_socio, order=['Até EM Incompleto', 'EM Completo', 'Ensino Superior/Pós', 'Não Sabe'])\n",
            "    plt.title('A Inércia Cultural: Impacto da Escolaridade Materna (2022)')\n",
            "    plt.show()\n",
            "    \n",
            "    # --- ANÁLISE CAUSAL: Capital Cultural (Controlando por Renda e Escola) ---\n",
            "    df_socio['MAE_SUPERIOR'] = df_socio['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n",
            "    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n",
            "    df_socio['RENDA_NUM'] = df_socio['Q006'].map(renda_map)\n",
            "    df_socio = df_socio.dropna(subset=['RENDA_NUM', 'TP_ESCOLA', 'Q002']).copy()\n",
            "    df_socio['ESCOLA_PRIVADA'] = (df_socio['TP_ESCOLA'] == 3).astype(int)\n",
            "    \n",
            "    if df_socio['MAE_SUPERIOR'].nunique() > 1:\n",
            "        try:\n",
            "            model_ps_mae = smf.logit('MAE_SUPERIOR ~ C(RENDA_NUM) + ESCOLA_PRIVADA', data=df_socio).fit(disp=False)\n",
            "        except Exception:\n",
            "            model_ps_mae = smf.logit('MAE_SUPERIOR ~ RENDA_NUM + ESCOLA_PRIVADA', data=df_socio).fit(disp=False)\n",
            "            \n",
            "        df_socio['ps'] = np.clip(model_ps_mae.predict(df_socio), 0.01, 0.99)\n",
            "        df_socio['weight'] = np.where(df_socio['MAE_SUPERIOR'] == 1, 1/df_socio['ps'], 1/(1-df_socio['ps']))\n",
            "        \n",
            "        plot_common_support(df_socio, 'ps', 'MAE_SUPERIOR', title=\"Suporte Comum: Escolaridade Materna\")\n",
            "        plot_covariate_balance(df_socio, ['RENDA_NUM', 'ESCOLA_PRIVADA'], 'MAE_SUPERIOR', 'weight', title=\"Love Plot: Escolaridade Materna\")\n",
            "        \n",
            "        wls_mae = smf.wls('NU_NOTA_MT ~ MAE_SUPERIOR', data=df_socio, weights=df_socio['weight']).fit(cov_type='HC1')\n",
            "        p_val_mae = wls_mae.pvalues['MAE_SUPERIOR']\n",
            "        ci_mae = wls_mae.conf_int().loc['MAE_SUPERIOR']\n",
            "        \n",
            "        print('\\n=== Efeito Causal do Capital Cultural (Escolaridade Materna) ===')\n",
            "        print(f\"Controlando por Renda Familiar e Tipo de Escola, alunos com Mães de Ensino Superior ganham {wls_mae.params['MAE_SUPERIOR']:.2f} pontos.\")\n",
            "        print(f\"Significância Estatística: p-value = {p_val_mae:.4f} | IC 95% = [{ci_mae[0]:.2f}, {ci_mae[1]:.2f}]\\n\")\n"
        ]
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)
