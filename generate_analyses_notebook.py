import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

# Introdução
cells.append(nbf.v4.new_markdown_cell("# Análises Aprofundadas dos Microdados do ENEM (2020-2024)\n\nNeste notebook, executamos cinco análises detalhadas focando nos impactos da pandemia e em fatores socioeconômicos no desempenho dos alunos.\n\nDevido ao tamanho massivo das bases de dados (vários Gigabytes por ano), esta análise carrega uma amostra de 250.000 linhas de cada dataset para viabilizar o processamento e a geração rápida de resultados. Na prática em ambiente local, este número pode ser omitido para analisar o Brasil todo."))

# Setup
code_setup = """import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings('ignore')

# Configurações de plotagem
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

# Limitando a leitura de linhas para evitar estouro de memória
N_ROWS = 250000
"""
cells.append(nbf.v4.new_code_cell(code_setup))

# 1. Análise Causal: Impacto do Modelo de Estudo (Exclusivo 2022)
cells.append(nbf.v4.new_markdown_cell("## 1. Análise Causal: Impacto do Modelo de Estudo (Exclusivo 2022)\n\nAqui, analisamos o questionário `QUEST_HAB_ESTUDO` de 2022. O objetivo é comparar o impacto nas notas de Matemática e Redação entre alunos que estudaram de forma presencial, remota ou híbrida (`Q003`). Controlamos pela renda familiar (`Q006`) na regressão para isolar o efeito socioeconômico."))

code_1 = """# Carregar dados do Enem 2022 e do questionário de hábitos
cols_enem = ['NU_INSCRICAO', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'Q006', 'TP_DEPENDENCIA_ADM_ESC']
df_enem_2022 = pd.read_csv('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', sep=';', encoding='latin1', usecols=cols_enem, nrows=N_ROWS)

cols_quest = ['NU_INSCRICAO', 'Q003', 'Q004']
df_quest_2022 = pd.read_csv('microdados_enem_2022/DADOS/QUEST_HAB_ESTUDO.csv', sep=';', encoding='latin1', usecols=cols_quest, nrows=N_ROWS)

# Merge
df_2022 = pd.merge(df_enem_2022, df_quest_2022, on='NU_INSCRICAO', how='inner')

# Limpeza e mapeamento
# Q003: A=Presencial, B=Remoto, C=Híbrido
df_2022 = df_2022[df_2022['Q003'].isin(['A', 'B', 'C'])].copy()
df_2022['Modelo_Estudo'] = df_2022['Q003'].map({'A': 'Presencial', 'B': 'Remoto', 'C': 'Híbrido'})

# Removendo notas nulas
df_2022.dropna(subset=['NU_NOTA_MT', 'NU_NOTA_REDACAO'], inplace=True)

# Visualizando o impacto nas notas
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.boxplot(x='Modelo_Estudo', y='NU_NOTA_MT', data=df_2022, ax=axes[0], palette='Set2', order=['Presencial', 'Remoto', 'Híbrido'])
axes[0].set_title('Nota de Matemática por Modelo de Estudo (2022)')

sns.boxplot(x='Modelo_Estudo', y='NU_NOTA_REDACAO', data=df_2022, ax=axes[1], palette='Set2', order=['Presencial', 'Remoto', 'Híbrido'])
axes[1].set_title('Nota de Redação por Modelo de Estudo (2022)')
plt.tight_layout()
plt.show()

# Análise de Regressão Linear (Controlando por Renda Q006)
df_2022['Renda_Num'] = df_2022['Q006'].apply(lambda x: ord(x) - ord('A') if pd.notnull(x) else np.nan)
df_2022.dropna(subset=['Renda_Num'], inplace=True)

modelo_mt = smf.ols('NU_NOTA_MT ~ C(Modelo_Estudo, Treatment(reference="Presencial")) + Renda_Num', data=df_2022).fit()
print("=== Impacto do Modelo de Estudo na Nota de Matemática (Controlando por Renda) ===")
print(modelo_mt.summary().tables[1])
"""
cells.append(nbf.v4.new_code_cell(code_1))

# 2. O "Abismo Digital" (2020-2024)
cells.append(nbf.v4.new_markdown_cell("## 2. O \"Abismo Digital\" (2020-2024)\n\nVamos investigar a importância do acesso à internet em casa sobre o desempenho ao longo dos anos. A hipótese é que a desigualdade aumentou durante a pandemia (2020-2021) comparada com 2024."))

code_2 = """# O Abismo Digital: Comparando 2020, 2021, 2022, 2023 e 2024
anos = ['2020', '2021', '2022', '2023']
resultados = []

for ano in anos:
    df = pd.read_csv(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'Q025'], nrows=N_ROWS)
    df['Ano'] = ano
    df.dropna(subset=['NU_NOTA_MT', 'Q025'], inplace=True)
    df['Tem_Internet'] = df['Q025'].map({'A': 'Não', 'B': 'Sim'})
    resultados.append(df)

# Lendo 2024
df_part_2024 = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=['Q020'], nrows=N_ROWS)
df_res_2024 = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT'], nrows=N_ROWS)
df_2024 = pd.concat([df_part_2024, df_res_2024], axis=1)
df_2024['Ano'] = '2024'
df_2024.dropna(subset=['NU_NOTA_MT', 'Q020'], inplace=True)
df_2024['Tem_Internet'] = df_2024['Q020'].map({'A': 'Não', 'B': 'Sim'})
df_2024.rename(columns={'Q020': 'Q025'}, inplace=True)
resultados.append(df_2024[['NU_NOTA_MT', 'Q025', 'Ano', 'Tem_Internet']])

df_digital = pd.concat(resultados, ignore_index=True)

# Visualizando
plt.figure(figsize=(10, 6))
sns.pointplot(data=df_digital, x='Ano', y='NU_NOTA_MT', hue='Tem_Internet', dodge=True, markers=['o', 's'], capsize=.1, errorbar='ci', palette='Dark2')
plt.title('Evolução da Nota Média de Matemática por Acesso à Internet (2020-2024)')
plt.ylabel('Nota Média de Matemática')
plt.grid(True, alpha=0.3)
plt.show()

# Exibindo a diferença em tabela
dif = df_digital.groupby(['Ano', 'Tem_Internet'])['NU_NOTA_MT'].mean().unstack()
dif['Gap (Sim - Não)'] = dif['Sim'] - dif['Não']
display(dif.round(2))
"""
cells.append(nbf.v4.new_code_cell(code_2))

# 3. Escolaridade dos Pais e Resiliência
cells.append(nbf.v4.new_markdown_cell("## 3. Escolaridade da Mãe e Resiliência\n\nAvaliar se alunos cujas mães possuem Ensino Superior tiveram menor variação negativa de desempenho durante a pandemia."))

code_3 = """resultados_mae = []

for ano in anos:
    df = pd.read_csv(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'Q002'], nrows=N_ROWS)
    df['Ano'] = ano
    resultados_mae.append(df)

df_part_2024_mae = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=['Q002'], nrows=N_ROWS)
df_res_2024_mae = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT'], nrows=N_ROWS)
df_2024_mae = pd.concat([df_part_2024_mae, df_res_2024_mae], axis=1)
df_2024_mae['Ano'] = '2024'
resultados_mae.append(df_2024_mae[['NU_NOTA_MT', 'Q002', 'Ano']])

df_mae = pd.concat(resultados_mae, ignore_index=True)
df_mae.dropna(subset=['NU_NOTA_MT', 'Q002'], inplace=True)

def cat_mae(x):
    if x in ['F', 'G']: return 'Ensino Superior ou Pós'
    elif x in ['E']: return 'Ensino Médio'
    elif x in ['A', 'B', 'C', 'D']: return 'Até Fundamental'
    else: return 'Não Informado'

df_mae['Escolaridade_Mae'] = df_mae['Q002'].apply(cat_mae)
df_mae = df_mae[df_mae['Escolaridade_Mae'] != 'Não Informado']

plt.figure(figsize=(10, 6))
sns.lineplot(data=df_mae, x='Ano', y='NU_NOTA_MT', hue='Escolaridade_Mae', marker='o', errorbar=None, palette='mako')
plt.title('Resiliência: Evolução da Nota de Matemática segundo Escolaridade da Mãe')
plt.ylabel('Média da Nota de Matemática')
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_3))

# 4. Dependência Administrativa
cells.append(nbf.v4.new_markdown_cell("## 4. Eficiência Escolar: Dependência Administrativa (2022)\n\nComparação entre escolas Federais, Estaduais, Municipais e Privadas. Muitas vezes as escolas federais (como Institutos Federais) apresentam os maiores desempenhos globais."))

code_4 = """# TP_DEPENDENCIA_ADM_ESC: 1=Federal, 2=Estadual, 3=Municipal, 4=Privada
df_2022_adm = pd.read_csv('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_DEPENDENCIA_ADM_ESC'], nrows=N_ROWS)

df_2022_adm.dropna(subset=['NU_NOTA_MT', 'TP_DEPENDENCIA_ADM_ESC'], inplace=True)
map_adm = {1.0: 'Federal', 2.0: 'Estadual', 3.0: 'Municipal', 4.0: 'Privada'}
df_2022_adm['Dependencia_Adm'] = df_2022_adm['TP_DEPENDENCIA_ADM_ESC'].map(map_adm)

# Filtrar apenas as categorias válidas
df_2022_adm = df_2022_adm.dropna(subset=['Dependencia_Adm'])

plt.figure(figsize=(10, 6))
sns.violinplot(data=df_2022_adm, x='Dependencia_Adm', y='NU_NOTA_MT', palette='Set3', order=['Federal', 'Privada', 'Estadual', 'Municipal'])
plt.title('Distribuição das Notas de Matemática por Dependência Administrativa (2022)')
plt.show()

# Resumo estatístico
display(df_2022_adm.groupby('Dependencia_Adm')[['NU_NOTA_MT', 'NU_NOTA_REDACAO']].mean().sort_values(by='NU_NOTA_MT', ascending=False).round(2))
"""
cells.append(nbf.v4.new_code_cell(code_4))

# 5. Redação vs Objetivas
cells.append(nbf.v4.new_markdown_cell("## 5. Análise de Redação vs. Conhecimentos Técnicos (2020 vs 2024)\n\nVerificamos como a pandemia impactou competências diferentes, comparando as distribuições das notas de Redação e Matemática em 2020 e 2024."))

code_5 = """df_2020_comp = pd.read_csv('microdados_enem_2020/DADOS/MICRODADOS_ENEM_2020.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'], nrows=N_ROWS)
df_2020_comp['Ano'] = '2020'

df_res_2024_comp = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'], nrows=N_ROWS)
df_res_2024_comp['Ano'] = '2024'

df_comp = pd.concat([df_2020_comp, df_res_2024_comp], ignore_index=True)
df_comp.dropna(inplace=True)

display(df_comp.groupby('Ano').mean().round(2))

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

sns.kdeplot(data=df_comp, x='NU_NOTA_REDACAO', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[0])
axes[0].set_title('Distribuição da Nota de Redação: 2020 vs 2024')

sns.kdeplot(data=df_comp, x='NU_NOTA_MT', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[1])
axes[1].set_title('Distribuição da Nota de Matemática: 2020 vs 2024')

plt.tight_layout()
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_5))

nb.cells = cells

with open('Analises_Aprofundadas_ENEM.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Notebook gerado com sucesso!")