import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code" and "df_part_b6 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q002', 'Q006'])\n" in cell["source"]:
        cell["source"] = [
            "# 4.2 O Efeito Par (Peer Effect - Vizinhança Acadêmica) - 2022\n",
            "# NOTA METODOLÓGICA: Como a base de 2022 não possui o código da escola (CO_ESCOLA)\n",
            "# e a base de 2024 possui embaralhamento entre alunos e questionários (impossibilitando o cruzamento exato),\n",
            "# esta análise em nível de indivíduo agrupado por escola fica metodologicamente impossibilitada com os microdados abertos.\n",
            "print('\\n=== O Efeito Par (Vizinhança Acadêmica) ===')\n",
            "print('Esta análise foi desativada pois requer linkage confiável de escola (CO_ESCOLA) com questionário socioeconômico individual, indisponível nas bases recentes.')\n"
        ]

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)
