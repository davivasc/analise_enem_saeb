import nbformat
import re

with open('Analise_ENEM_Censo_Completa.ipynb', 'r', encoding='utf-8') as f:
    nb = nbformat.read(f, as_version=4)

# Mapeamento exato de títulos para nomes de arquivos
title_to_filename = {
    "Suporte Comum: Escolaridade Materna": "suporte_comum_mae.png",
    "Suporte Comum: Extrema Pobreza": "suporte_comum_pobreza.png",
    "Suporte Comum: Computador vs Celular": "suporte_comum_pc.png",
    "Suporte Comum: Fadiga Domiciliar": "suporte_comum_fadiga.png",
    "Suporte Comum: Gênero dentro do Casamento": "suporte_comum_casamento.png",
    "Suporte Comum: Escola Privada": "suporte_comum_privada.png",
    "Suporte Comum: Escola Rural": "suporte_comum_rural.png",
    "Suporte Comum: Instituto Federal": "suporte_comum_if.png",
    "Suporte Comum: Laboratório de Ciências": "suporte_comum_lab.png",
    "Suporte Comum: Biblioteca Escolar": "suporte_comum_bib.png",
    "Suporte Comum: Superlotação": "suporte_comum_superlota.png",
    "Suporte Comum: Grêmio": "suporte_comum_gremio.png",
    
    "Love Plot: Escolaridade Materna": "love_plot_mae.png",
    "Love Plot: Extrema Pobreza": "love_plot_pobreza.png",
    "Love Plot: Computador vs Celular": "love_plot_pc.png",
    "Love Plot: Escola Privada": "love_plot_privada.png",
    "Love Plot: Instituto Federal": "love_plot_if.png",
    "Love Plot: Laboratórios": "love_plot_lab.png",
    "Love Plot: Biblioteca": "love_plot_bib.png",
    
    # Alguns títulos podem ser um pouco diferentes
}

func_patch = """
import os
os.makedirs('output_tcc', exist_ok=True)

# Dicionário de nomes de arquivo exigidos pelo LaTeX
title_to_filename = {
    "Suporte Comum: Escolaridade Materna": "suporte_comum_mae.png",
    "Suporte Comum: Extrema Pobreza": "suporte_comum_pobreza.png",
    "Suporte Comum: Computador vs Celular": "suporte_comum_pc.png",
    "Suporte Comum: Fadiga Domiciliar": "suporte_comum_fadiga.png",
    "Suporte Comum: Gênero dentro do Casamento": "suporte_comum_casamento.png",
    "Suporte Comum: Escola Privada": "suporte_comum_privada.png",
    "Suporte Comum: Escola Rural": "suporte_comum_rural.png",
    "Suporte Comum: Instituto Federal": "suporte_comum_if.png",
    "Suporte Comum: Biblioteca Escolar": "suporte_comum_bib.png",
    "Suporte Comum: Superlotação": "suporte_comum_superlota.png",
    
    "Love Plot: Escolaridade Materna": "love_plot_mae.png",
    "Love Plot: Extrema Pobreza": "love_plot_pobreza.png",
    "Love Plot: Computador vs Celular": "love_plot_pc.png",
    "Love Plot: Fadiga Domiciliar": "love_plot_fadiga.png",
    "Love Plot: Gênero dentro do Casamento": "love_plot_casamento.png",
    "Love Plot: Escola Privada": "love_plot_privada.png",
    "Love Plot: Escola Rural": "love_plot_rural.png",
    "Love Plot: Instituto Federal": "love_plot_if.png",
    "Love Plot: Superlotação": "love_plot_superlota.png"
}

def plot_common_support_patched(df, ps_col, treat_col, title="Common Support / Overlap"):
    plt.figure(figsize=(8, 5))
    sns.kdeplot(df[df[treat_col] == 1][ps_col], label='Tratados', fill=True, color='blue', alpha=0.5)
    sns.kdeplot(df[df[treat_col] == 0][ps_col], label='Controle', fill=True, color='red', alpha=0.5)
    plt.title(title)
    plt.xlabel('Propensity Score')
    plt.ylabel('Densidade')
    plt.legend()
    if title in title_to_filename:
        plt.savefig(f"output_tcc/{title_to_filename[title]}", bbox_inches='tight')
    plt.show()

def plot_covariate_balance_patched(df, covariates, treat_col, weight_col, title="Love Plot: Balanceamento de Covariáveis"):
    balance_data = []
    for cov in covariates:
        treat_mean = df[df[treat_col] == 1][cov].mean()
        ctrl_mean = df[df[treat_col] == 0][cov].mean()
        treat_var = df[df[treat_col] == 1][cov].var()
        ctrl_var = df[df[treat_col] == 0][cov].var()
        smd = (treat_mean - ctrl_mean) / np.sqrt((treat_var + ctrl_var) / 2)
        
        wt_treat_mean = np.average(df[df[treat_col] == 1][cov], weights=df[df[treat_col] == 1][weight_col])
        wt_ctrl_mean = np.average(df[df[treat_col] == 0][cov], weights=df[df[treat_col] == 0][weight_col])
        wt_smd = (wt_treat_mean - wt_ctrl_mean) / np.sqrt((treat_var + ctrl_var) / 2)
        
        balance_data.append({'Covariável': cov, 'Original': abs(smd), 'Ponderado': abs(wt_smd)})
        
    df_balance = pd.DataFrame(balance_data)
    
    plt.figure(figsize=(8, len(covariates) * 1.5))
    y = np.arange(len(covariates))
    
    plt.scatter(df_balance['Original'], y, color='red', label='Antes do IPW', s=100, zorder=5)
    plt.scatter(df_balance['Ponderado'], y, color='blue', label='Depois do IPW', s=100, zorder=5)
    
    for i in range(len(covariates)):
        plt.plot([df_balance['Original'][i], df_balance['Ponderado'][i]], [y[i], y[i]], color='gray', linestyle='--', zorder=1)
        
    plt.axvline(x=0.1, color='black', linestyle='--', label='Limite Aceitável (0.1)')
    plt.axvline(x=0, color='black', linewidth=1)
    
    plt.yticks(y, df_balance['Covariável'])
    plt.title(title)
    plt.xlabel('Diferença Média Padronizada (|SMD|)')
    plt.legend()
    if title in title_to_filename:
        plt.savefig(f"output_tcc/{title_to_filename[title]}", bbox_inches='tight')
    plt.show()

plot_common_support = plot_common_support_patched
plot_covariate_balance = plot_covariate_balance_patched
"""

# Insert the patch in the first cell after imports
for cell in nb.cells:
    if cell.cell_type == 'code':
        if 'plot_common_support' in cell.source and 'def plot_common_support' in cell.source:
            # We found the cell where the functions are defined. We can append our patch to it.
            cell.source += "\n\n" + func_patch
            break

# Save the notebook back
with open('Analise_ENEM_Censo_Completa.ipynb', 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)

print("Notebook patched successfully!")
