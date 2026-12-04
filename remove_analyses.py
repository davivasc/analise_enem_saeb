import json

with open("Analise_ENEM_Censo_Completa.ipynb", "r") as f:
    nb = json.load(f)

new_cells = []
for cell in nb["cells"]:
    source_str = "".join(cell.get("source", []))
    
    # Check if cell belongs to Racial Analysis
    if "### 4.6 O \"Imposto\" Racial" in source_str or "ANÁLISE 7: Racismo Estrutural" in source_str:
        continue
        
    # Check if cell belongs to Gender Analysis (STEM)
    if "### 4.7 A Ameaça do Estereótipo: Viés de Gênero" in source_str or "ANÁLISE 8: Viés de Gênero" in source_str:
        continue
        
    # Update Forest Plot cell to remove wls_raca and wls_sexo_mt
    if cell["cell_type"] == "code" and "# SÍNTESE: Forest Plot dos ATEs Calculados" in source_str:
        new_source = []
        skip_lines = False
        for line in cell["source"]:
            if "if 'wls_raca' in locals():" in line or "if 'wls_sexo_mt' in locals():" in line:
                skip_lines = True
                continue
            
            # Reset skip_lines if it's a new 'if' statement
            if skip_lines and line.strip().startswith("if '") and "in locals():" in line:
                skip_lines = False
            
            # If we are skipping, we skip the append line as well
            if skip_lines and "resultados.append" in line:
                continue
                
            new_source.append(line)
        cell["source"] = new_source

    # Keep all other cells
    new_cells.append(cell)

nb["cells"] = new_cells

with open("Analise_ENEM_Censo_Completa.ipynb", "w") as f:
    json.dump(nb, f, indent=1)

print("Análises removidas com sucesso.")
