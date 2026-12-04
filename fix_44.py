import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code" and "ANÁLISE 5: O Impacto Causal da Tela Grande" in "".join(cell["source"]):
        new_source = [
            "# ==============================================================================\n",
            "# ANÁLISE 5: Infraestrutura Digital Qualitativa (PC vs Apenas Celular)\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE 5: O Impacto Causal da Tela Grande (Computador vs Apenas Celular)\")\n",
            "print(\"=\"*60)\n",
            "\n",
            "enem_path = 'microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv'\n",
            "cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006']\n",
            "df_enem_5 = ler_amostra_chunks(enem_path, cols=cols_enem_5, filter_query=\"NU_NOTA_MT == NU_NOTA_MT\")\n",
            "\n",
            "if not df_enem_5.empty:\n",
            "    df_enem_5 = df_enem_5.dropna()\n",
            "    \n",
            "    # Q025: Tem internet em casa? (B=Sim). Focando na classe média-baixa (C, D, E)\n",
            "    df_dig = df_enem_5[(df_enem_5['Q025'] == 'B') & (df_enem_5['Q006'].isin(['C', 'D', 'E']))].copy()\n",
            "    \n",
            "    # Q024: Tem computador? (A=Não tem)\n",
            "    df_dig['TEM_PC'] = (df_dig['Q024'] != 'A').astype(int)\n",
            "    # Q022: Tem celular? (A=Não tem). Filtra para garantir que quem não tem PC, pelo menos tem celular\n",
            "    df_dig = df_dig[(df_dig['TEM_PC'] == 1) | (df_dig['Q022'] != 'A')]\n",
            "    \n",
            "    if df_dig['TEM_PC'].nunique() > 1:\n",
            "        df_dig['Renda_Num'] = df_dig['Q006'].map({'C': 1, 'D': 2, 'E': 3})\n",
            "        \n",
            "        model_ps5 = smf.logit('TEM_PC ~ Renda_Num', data=df_dig).fit(disp=False)\n",
            "        df_dig['ps'] = np.clip(model_ps5.predict(df_dig), 0.01, 0.99)\n",
            "        df_dig['weight'] = np.where(df_dig['TEM_PC'] == 1, 1 / df_dig['ps'], 1 / (1 - df_dig['ps']))\n",
            "        wls_5 = smf.wls('NU_NOTA_MT ~ TEM_PC', data=df_dig, weights=df_dig['weight']).fit(cov_type='HC1')\n",
            "        p_val_wls5 = wls_5.pvalues['TEM_PC']\n",
            "        ci_wls5 = wls_5.conf_int().loc['TEM_PC']\n",
            "        print(f\"Dentre os alunos de mesma faixa de renda que possuem Internet em casa,\")\n",
            "        print(f\"ter um COMPUTADOR (ao invés de estudar apenas pelo Celular) aumenta a nota em {wls_5.params['TEM_PC']:.2f} pontos.\")\n",
            "        print(f\"Significância Estatística: p-value = {p_val_wls5:.4f} | IC 95% = [{ci_wls5[0]:.2f}, {ci_wls5[1]:.2f}]\\n\")\n",
            "        \n",
            "        sns.barplot(x='TEM_PC', y='NU_NOTA_MT', data=df_dig, estimator=np.mean, errorbar='ci', hue='TEM_PC', palette='viridis', legend=False)\n",
            "        plt.xticks([0, 1], ['Apenas Celular', 'Com Computador'])\n",
            "        plt.title('Impacto da Infraestrutura Digital (Classe Média-Baixa com Internet)')\n",
            "        plt.ylabel('Nota Média Matemática')\n",
            "        plt.tight_layout()\n",
            "        plt.savefig('output_tcc/digital_pc_vs_celular.png')\n",
            "        print(\"Gráfico 'digital_pc_vs_celular.png' gerado na pasta output_tcc.\")\n"
        ]
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

