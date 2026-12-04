import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    if "SÍNTESE: Forest Plot dos ATEs Calculados" in source_str:
        new_source = []
        for line in cell["source"]:
            if "if 'wls_model_mt' in locals():" in line:
                new_source.extend([
                    "    if 'wls_mae' in locals():\n",
                    "        resultados.append({'Fator': 'Capital Cultural (Mãe c/ Superior)', 'ATE': wls_mae.params['MAE_SUPERIOR'], 'Erro': wls_mae.bse['MAE_SUPERIOR'] * 1.96})\n",
                    "    if 'wls_2' in locals():\n",
                    "        resultados.append({'Fator': 'Extrema Pobreza (Fome)', 'ATE': wls_2.params['EXTREMA_POBREZA'], 'Erro': wls_2.bse['EXTREMA_POBREZA'] * 1.96})\n",
                    "    if 'wls_5' in locals():\n",
                    "        resultados.append({'Fator': 'Possuir Computador', 'ATE': wls_5.params['TEM_PC'], 'Erro': wls_5.bse['TEM_PC'] * 1.96})\n",
                    "    if 'wls_fadiga' in locals():\n",
                    "        resultados.append({'Fator': 'Fadiga Domiciliar (>5 pessoas)', 'ATE': wls_fadiga.params['FADIGA_LAR'], 'Erro': wls_fadiga.bse['FADIGA_LAR'] * 1.96})\n"
                ])
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

