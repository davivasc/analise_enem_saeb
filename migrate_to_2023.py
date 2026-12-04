import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    
    source_str = "".join(cell["source"])
    
    # As the file paths contain 'microdados_enem_2022', we simply replace it with 2023 
    # for all occurrences EXCEPT in the Difference-in-Differences (Section 7) 
    # which MUST strictly remain comparing 2019 vs 2022 to measure the exact pandemic shock.
    
    if "Setup dos Dados para DiD (2019 e 2022)" in source_str:
        continue # Skip DiD section
        
    if "microdados_enem_2022" in source_str:
        new_source = []
        for line in cell["source"]:
            # Substituindo 2022 por 2023 nos títulos, caminhos de arquivo e comentários
            line = line.replace("2022", "2023")
            new_source.append(line)
        cell["source"] = new_source

    # Update Forest plot labels
    if "# SÍNTESE: Forest Plot dos ATEs" in source_str:
        new_source = []
        for line in cell["source"]:
            line = line.replace("Escola Privada (2022)", "Escola Privada (2023)")
            line = line.replace("Instituto Federal (2022)", "Instituto Federal (2023)")
            new_source.append(line)
        cell["source"] = new_source

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

