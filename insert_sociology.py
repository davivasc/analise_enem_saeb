import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

# The new cells to insert
new_cells = [
    {
        "cell_type": "markdown",
        "id": "raca_markdown",
        "metadata": {},
        "source": [
            "### 4.6 O \"Imposto\" Racial: A Penalidade Estrutural da Cor (2023)\n",
            "Esta análise investiga se a desigualdade racial é apenas um subproduto da classe social, ou se existe uma barreira autônoma (racismo estrutural). O modelo pareia alunos brancos e negros/pardos de idêntica Renda, Escolaridade Materna e Tipo de Escola."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "id": "raca_code",
        "metadata": {},
        "outputs": [],
        "source": [
            "# ==============================================================================\n",
            "# ANÁLISE 7: Racismo Estrutural (Brancos vs Negros/Pardos)\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE 7: O Imposto Racial (Brancos vs Negros/Pardos)\")\n",
            "print(\"=\"*60)\n",
            "cols = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_COR_RACA']\n",
            "df = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols)\n",
            "if not df.empty:\n",
            "    df = df[df['TP_PRESENCA_MT'] == 1].dropna()\n",
            "    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}\n",
            "    df['Renda_Num'] = df['Q006'].map(renda_map)\n",
            "    df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n",
            "    df['ESCOLA_PRIVADA'] = (df['TP_ESCOLA'] == 3).astype(int)\n",
            "    \n",
            "    # 1 = Branca, 2 = Preta, 3 = Parda\n",
            "    df_raca = df[df['TP_COR_RACA'].isin([1, 2, 3])].copy()\n",
            "    df_raca['IS_NEGRO'] = df_raca['TP_COR_RACA'].isin([2, 3]).astype(int)\n",
            "    \n",
            "    if df_raca['IS_NEGRO'].nunique() > 1:\n",
            "        model_ps_raca = smf.logit('IS_NEGRO ~ C(Renda_Num) + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_raca).fit(disp=False)\n",
            "        df_raca['ps'] = np.clip(model_ps_raca.predict(df_raca), 0.05, 0.95)\n",
            "        df_raca['weight'] = np.where(df_raca['IS_NEGRO'] == 1, 1/df_raca['ps'], 1/(1-df_raca['ps']))\n",
            "        \n",
            "        plot_common_support(df_raca, 'ps', 'IS_NEGRO', title=\"Suporte Comum: Raça\")\n",
            "        \n",
            "        wls_raca = smf.wls('NU_NOTA_MT ~ IS_NEGRO', data=df_raca, weights=df_raca['weight']).fit(cov_type='HC1')\n",
            "        print(f\"Comparando alunos de mesma Renda, Escola e Mãe, ser Negro/Pardo impõe uma penalidade de {wls_raca.params['IS_NEGRO']:.2f} pontos.\")\n",
            "        print(f\"Significância Estatística: p-value = {wls_raca.pvalues['IS_NEGRO']:.4f} | IC 95% = [{wls_raca.conf_int().loc['IS_NEGRO'][0]:.2f}, {wls_raca.conf_int().loc['IS_NEGRO'][1]:.2f}]\\n\")\n"
        ]
    },
    {
        "cell_type": "markdown",
        "id": "genero_markdown",
        "metadata": {},
        "source": [
            "### 4.7 A Ameaça do Estereótipo: Viés de Gênero em Exatas vs Humanas (2023)\n",
            "Compara-se meninos e meninas de igual perfil financeiro para testar se a sociedade e a escola os empurram para áreas cognitivas distintas."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "id": "genero_code",
        "metadata": {},
        "outputs": [],
        "source": [
            "# ==============================================================================\n",
            "# ANÁLISE 8: Viés de Gênero (Matemática vs Redação)\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE 8: O Viés de Gênero em STEM vs Comunicação\")\n",
            "print(\"=\"*60)\n",
            "cols_gen = ['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_SEXO']\n",
            "df_gen = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_gen)\n",
            "if not df_gen.empty:\n",
            "    df_gen = df_gen[df_gen['TP_PRESENCA_MT'] == 1].dropna()\n",
            "    df_gen['Renda_Num'] = df_gen['Q006'].map(renda_map)\n",
            "    df_gen['MAE_SUPERIOR'] = df_gen['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n",
            "    df_gen['ESCOLA_PRIVADA'] = (df_gen['TP_ESCOLA'] == 3).astype(int)\n",
            "    df_gen['IS_FEMALE'] = (df_gen['TP_SEXO'] == 'F').astype(int)\n",
            "    \n",
            "    if df_gen['IS_FEMALE'].nunique() > 1:\n",
            "        model_ps_sexo = smf.logit('IS_FEMALE ~ C(Renda_Num) + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_gen).fit(disp=False)\n",
            "        df_gen['ps'] = np.clip(model_ps_sexo.predict(df_gen), 0.05, 0.95)\n",
            "        df_gen['weight'] = np.where(df_gen['IS_FEMALE'] == 1, 1/df_gen['ps'], 1/(1-df_gen['ps']))\n",
            "        \n",
            "        plot_common_support(df_gen, 'ps', 'IS_FEMALE', title=\"Suporte Comum: Gênero\")\n",
            "        \n",
            "        wls_sexo_mt = smf.wls('NU_NOTA_MT ~ IS_FEMALE', data=df_gen, weights=df_gen['weight']).fit(cov_type='HC1')\n",
            "        wls_sexo_red = smf.wls('NU_NOTA_REDACAO ~ IS_FEMALE', data=df_gen, weights=df_gen['weight']).fit(cov_type='HC1')\n",
            "        \n",
            "        print(f\"Impacto de ser Mulher (Matemática): {wls_sexo_mt.params['IS_FEMALE']:.2f} pontos. (p-value={wls_sexo_mt.pvalues['IS_FEMALE']:.4f})\")\n",
            "        print(f\"Impacto de ser Mulher (Redação): {wls_sexo_red.params['IS_FEMALE']:.2f} pontos. (p-value={wls_sexo_red.pvalues['IS_FEMALE']:.4f})\\n\")\n",
            "        \n",
            "        fig, ax = plt.subplots(figsize=(8, 5))\n",
            "        coef_mt, err_mt = wls_sexo_mt.params['IS_FEMALE'], wls_sexo_mt.conf_int().loc['IS_FEMALE'][1] - wls_sexo_mt.params['IS_FEMALE']\n",
            "        coef_red, err_red = wls_sexo_red.params['IS_FEMALE'], wls_sexo_red.conf_int().loc['IS_FEMALE'][1] - wls_sexo_red.params['IS_FEMALE']\n",
            "        ax.errorbar([coef_mt, coef_red], [0, 1], xerr=[err_mt, err_red], fmt='o', capsize=5, markersize=8, color='purple')\n",
            "        ax.set_yticks([0, 1])\n",
            "        ax.set_yticklabels(['Matemática (STEM)', 'Redação (Linguagem)'])\n",
            "        ax.set_title('Viés de Gênero: O Impacto Causal de ser Mulher')\n",
            "        ax.set_xlabel('Ganho/Perda Causal (Pontos)')\n",
            "        ax.axvline(0, color='k', linestyle='--')\n",
            "        plt.show()\n"
        ]
    },
    {
        "cell_type": "markdown",
        "id": "casamento_markdown",
        "metadata": {},
        "source": [
            "### 4.8 Interseccionalidade: A Dupla Jornada (Gênero e Casamento Precoce) (2023)\n",
            "Analisa a assimetria do trabalho reprodutivo (doméstico). Compara-se jovens casadas com jovens casados (de igual Renda, Escola, Escolaridade Materna e Tempo de Afastamento da Escola)."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "id": "casamento_code",
        "metadata": {},
        "outputs": [],
        "source": [
            "# ==============================================================================\n",
            "# ANÁLISE 9: O Custo do Casamento para as Mulheres\n",
            "# ==============================================================================\n",
            "print(\"\\n\" + \"=\"*60)\n",
            "print(\"ANÁLISE 9: Interseccionalidade (Casamento + Gênero)\")\n",
            "print(\"=\"*60)\n",
            "cols_cas = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_ESTADO_CIVIL', 'TP_FAIXA_ETARIA', 'TP_SEXO', 'TP_ST_CONCLUSAO', 'TP_ANO_CONCLUIU']\n",
            "df_cas = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_cas)\n",
            "if not df_cas.empty:\n",
            "    df_cas = df_cas[df_cas['TP_PRESENCA_MT'] == 1].dropna(subset=['Q006','Q002','TP_ESCOLA','TP_ESTADO_CIVIL','TP_FAIXA_ETARIA','TP_SEXO'])\n",
            "    df_cas['Renda_Num'] = df_cas['Q006'].map(renda_map)\n",
            "    df_cas['MAE_SUPERIOR'] = df_cas['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)\n",
            "    df_cas['ESCOLA_PRIVADA'] = (df_cas['TP_ESCOLA'] == 3).astype(int)\n",
            "    \n",
            "    df_cas['ANO_CONCLUIU_NUM'] = pd.to_numeric(df_cas['TP_ANO_CONCLUIU'], errors='coerce').fillna(0)\n",
            "    \n",
            "    # Filtrando jovens adultos casados (faixas 4 a 10 e civ=2)\n",
            "    df_casados = df_cas[(df_cas['TP_FAIXA_ETARIA'].isin([4, 5, 6, 7, 8, 9, 10])) & (df_cas['TP_ESTADO_CIVIL'] == 2)].copy()\n",
            "    df_casados['IS_FEMALE'] = (df_casados['TP_SEXO'] == 'F').astype(int)\n",
            "    \n",
            "    if df_casados['IS_FEMALE'].nunique() > 1:\n",
            "        model_ps_cas = smf.logit('IS_FEMALE ~ C(Renda_Num) + MAE_SUPERIOR + ESCOLA_PRIVADA + C(ANO_CONCLUIU_NUM)', data=df_casados).fit(disp=False)\n",
            "        df_casados['ps'] = np.clip(model_ps_cas.predict(df_casados), 0.05, 0.95)\n",
            "        df_casados['weight'] = np.where(df_casados['IS_FEMALE'] == 1, 1/df_casados['ps'], 1/(1-df_casados['ps']))\n",
            "        \n",
            "        plot_common_support(df_casados, 'ps', 'IS_FEMALE', title=\"Suporte Comum: Gênero dentro do Casamento\")\n",
            "        \n",
            "        wls_cas = smf.wls('NU_NOTA_MT ~ IS_FEMALE', data=df_casados, weights=df_casados['weight']).fit(cov_type='HC1')\n",
            "        print(f\"Penalidade de ser MULHER dentro do casamento precoce: {wls_cas.params['IS_FEMALE']:.2f} pontos.\")\n",
            "        print(f\"Significância Estatística: p-value = {wls_cas.pvalues['IS_FEMALE']:.4f} | IC 95% = [{wls_cas.conf_int().loc['IS_FEMALE'][0]:.2f}, {wls_cas.conf_int().loc['IS_FEMALE'][1]:.2f}]\\n\")\n"
        ]
    }
]

# Find where to insert (after section 4.5 Fadiga Domiciliar)
target_idx = -1
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] == "code" and "ANÁLISE 6: A Fadiga Domiciliar" in "".join(cell["source"]):
        target_idx = i
        break

if target_idx != -1:
    # Insert new cells
    nb["cells"] = nb["cells"][:target_idx+1] + new_cells + nb["cells"][target_idx+1:]
    
    # Also update the Forest Plot in section 6.8 to include these new ATEs!
    for cell in nb["cells"]:
        if cell["cell_type"] == "code" and "# SÍNTESE: Forest Plot dos ATEs Calculados" in "".join(cell["source"]):
            new_source = []
            for line in cell["source"]:
                if "if 'wls_b5' in locals():" in line:
                    # Insert the new variables right before
                    new_source.append("    if 'wls_raca' in locals():\n")
                    new_source.append("        resultados.append({'Fator': 'Ser Negro/Pardo', 'ATE': wls_raca.params['IS_NEGRO'], 'Erro': wls_raca.bse['IS_NEGRO'] * 1.96})\n")
                    new_source.append("    if 'wls_sexo_mt' in locals():\n")
                    new_source.append("        resultados.append({'Fator': 'Ser Mulher (Matemática)', 'ATE': wls_sexo_mt.params['IS_FEMALE'], 'Erro': wls_sexo_mt.bse['IS_FEMALE'] * 1.96})\n")
                    new_source.append("    if 'wls_cas' in locals():\n")
                    new_source.append("        resultados.append({'Fator': 'Mulher + Casada', 'ATE': wls_cas.params['IS_FEMALE'], 'Erro': wls_cas.bse['IS_FEMALE'] * 1.96})\n")
                new_source.append(line)
            cell["source"] = new_source

    with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
        json.dump(nb, f, indent=1)
    print("Notebook updated successfully.")
else:
    print("Could not find insertion point.")
