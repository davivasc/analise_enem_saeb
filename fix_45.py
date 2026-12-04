import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

# Insert the new cell after section 4.4 (Impacto da Tela Grande)
new_cells = []
for cell in nb["cells"]:
    new_cells.append(cell)
    if cell["cell_type"] == "code" and "digital_pc_vs_celular.png" in "".join(cell["source"]):
        
        # Adding Markdown
        markdown_cell = {
            "cell_type": "markdown",
            "id": "fadiga_markdown",
            "metadata": {},
            "source": [
                "### 4.5 A Fadiga Domiciliar: O Custo Causal da Superlotação no Lar (2023)\n"
            ]
        }
        
        # Adding Code
        code_cell = {
            "cell_type": "code",
            "execution_count": None,
            "id": "fadiga_code",
            "metadata": {},
            "outputs": [],
            "source": [
                "# ==============================================================================\n",
                "# ANÁLISE 6: Fadiga Domiciliar (Superlotação no Lar vs Desempenho)\n",
                "# ==============================================================================\n",
                "print(\"\\n\" + \"=\"*60)\n",
                "print(\"ANÁLISE 6: A Fadiga Domiciliar (Superlotação no Lar)\")\n",
                "print(\"=\"*60)\n",
                "\n",
                "cols_fadiga = ['NU_NOTA_MT', 'Q006', 'Q005', 'TP_PRESENCA_MT']\n",
                "df_fadiga = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_fadiga)\n",
                "\n",
                "if not df_fadiga.empty:\n",
                "    df_fadiga = df_fadiga[df_fadiga['TP_PRESENCA_MT'] == 1].dropna()\n",
                "    \n",
                "    # Q005: Quantidade de pessoas morando na residência.\n",
                "    # Definimos 'Lar Superlotado' como casas com mais de 5 moradores.\n",
                "    df_fadiga['Q005'] = pd.to_numeric(df_fadiga['Q005'], errors='coerce')\n",
                "    df_fadiga = df_fadiga.dropna(subset=['Q005'])\n",
                "    df_fadiga['FADIGA_LAR'] = (df_fadiga['Q005'] > 5).astype(int)\n",
                "    \n",
                "    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n",
                "    df_fadiga['Renda_Num'] = df_fadiga['Q006'].map(renda_map)\n",
                "    df_fadiga = df_fadiga.dropna(subset=['Renda_Num'])\n",
                "    \n",
                "    if df_fadiga['FADIGA_LAR'].nunique() > 1:\n",
                "        model_ps_fadiga = smf.logit('FADIGA_LAR ~ C(Renda_Num)', data=df_fadiga).fit(disp=False)\n",
                "        df_fadiga['ps'] = np.clip(model_ps_fadiga.predict(df_fadiga), 0.05, 0.95)\n",
                "        df_fadiga['weight'] = np.where(df_fadiga['FADIGA_LAR'] == 1, 1 / df_fadiga['ps'], 1 / (1 - df_fadiga['ps']))\n",
                "        \n",
                "        plot_common_support(df_fadiga, 'ps', 'FADIGA_LAR', title=\"Suporte Comum: Fadiga Domiciliar\")\n",
                "        \n",
                "        wls_fadiga = smf.wls('NU_NOTA_MT ~ FADIGA_LAR', data=df_fadiga, weights=df_fadiga['weight']).fit(cov_type='HC1')\n",
                "        p_val_fadiga = wls_fadiga.pvalues['FADIGA_LAR']\n",
                "        ci_fadiga = wls_fadiga.conf_int().loc['FADIGA_LAR']\n",
                "        \n",
                "        print(f\"Dentre os alunos de IDÊNTICA faixa de Renda Familiar,\")\n",
                "        print(f\"morar em um ambiente de 'Fadiga Domiciliar' (mais de 5 pessoas na mesma casa)\")\n",
                "        print(f\"reduz a nota de Matemática em {wls_fadiga.params['FADIGA_LAR']:.2f} pontos causais.\")\n",
                "        print(f\"Significância Estatística: p-value = {p_val_fadiga:.4f} | IC 95% = [{ci_fadiga[0]:.2f}, {ci_fadiga[1]:.2f}]\\n\")\n"
            ]
        }
        
        new_cells.append(markdown_cell)
        new_cells.append(code_cell)

nb["cells"] = new_cells

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

