import pandas as pd
import numpy as np

# Load real SAEB 2023 data (Alunos 9EF)
cols_aluno = ['ID_ESCOLA', 'IN_PUBLICA', 'ID_LOCALIZACAO', 'INSE_ALUNO', 'TX_RESP_Q01', 
              'TX_RESP_Q08', 'TX_RESP_Q12b', 'TX_RESP_Q17', 'TX_RESP_Q21d', 'PROFICIENCIA_MT_SAEB']

print("Carregando alunos...")
df_aluno = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ALUNO_9EF.csv', sep=';', 
                       usecols=cols_aluno, na_values=['*', '.', ' '], encoding='latin-1')

df_aluno = df_aluno[df_aluno['IN_PUBLICA'] == 1]
df_aluno = df_aluno.dropna(subset=['PROFICIENCIA_MT_SAEB', 'INSE_ALUNO'])

df_aluno['Sexo_Masculino'] = (df_aluno['TX_RESP_Q01'] == 'A').astype(int)

def map_escolaridade(x):
    if x in ['A', 'B', 'C']: return 0
    elif x == 'D': return 1
    elif x == 'E': return 2
    else: return np.nan

df_aluno['Escolaridade_Mae'] = df_aluno['TX_RESP_Q08'].apply(map_escolaridade)
df_aluno['Tem_Computador'] = df_aluno['TX_RESP_Q12b'].isin(['B', 'C', 'D']).astype(int)
df_aluno['Ed_Infantil'] = df_aluno['TX_RESP_Q17'].isin(['A', 'B']).astype(int)
df_aluno['Trabalho_Adolescente'] = df_aluno['TX_RESP_Q21d'].isin(['B', 'C', 'D']).astype(int)

print("Carregando escolas...")
cols_escola = ['ID_ESCOLA', 'PC_FORMACAO_DOCENTE_FINAL']
df_escola = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ESCOLA.csv', sep=';', 
                        usecols=cols_escola, na_values=['*', '.', ' '], encoding='latin-1')

print("Realizando merge...")
df_saeb = pd.merge(df_aluno, df_escola, on='ID_ESCOLA', how='inner')

df_saeb['Formacao_Adequada'] = (df_saeb['PC_FORMACAO_DOCENTE_FINAL'] >= 50).astype(int)
df_saeb['Localizacao_Urbana'] = (df_saeb['ID_LOCALIZACAO'] == 1).astype(int)

df_saeb = df_saeb.dropna(subset=['Escolaridade_Mae', 'Formacao_Adequada', 'INSE_ALUNO'])

# Gerar amostra estratificada (100 linhas) e salvar em CSV
# Para ter diversidade, pegamos uma amostra aleatória
sample_df = df_saeb.sample(n=100, random_state=42)

# Filtrar colunas finais processadas para ficar mais legível
final_cols = [
    'ID_ESCOLA', 'INSE_ALUNO', 'Localizacao_Urbana', 'Sexo_Masculino',
    'Escolaridade_Mae', 'Tem_Computador', 'Ed_Infantil', 'Trabalho_Adolescente', 
    'PC_FORMACAO_DOCENTE_FINAL', 'Formacao_Adequada', 'PROFICIENCIA_MT_SAEB'
]
sample_df = sample_df[final_cols]

# Renomear para ficar bonitinho para o orientador
sample_df = sample_df.rename(columns={
    'INSE_ALUNO': 'INSE_Aluno (Socioeconomico)',
    'Localizacao_Urbana': 'Localizacao Urbana (0/1)',
    'Sexo_Masculino': 'Menino (0/1)',
    'Escolaridade_Mae': 'Escolaridade da Mae (0=Fund, 1=Medio, 2=Sup)',
    'Tem_Computador': 'Tem Computador (0/1)',
    'Ed_Infantil': 'Fez Educacao Infantil (0/1)',
    'Trabalho_Adolescente': 'Trabalha Fora (0/1)',
    'PC_FORMACAO_DOCENTE_FINAL': '% Prof. Formacao Adequada',
    'Formacao_Adequada': 'Formacao Adequada (0/1)',
    'PROFICIENCIA_MT_SAEB': 'Proficiencia Matematica (Nota)'
})

sample_df.to_csv('amostra_saeb_2023_orientador.csv', index=False, sep=';', decimal=',')
print("Amostra gerada e salva em amostra_saeb_2023_orientador.csv")

# Print top 5 for display
print("\nPrimeiras 5 linhas da amostra:")
print(sample_df.head(5).to_string())
