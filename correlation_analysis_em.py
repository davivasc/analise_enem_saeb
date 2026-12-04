import pandas as pd
import numpy as np

# Load real SAEB 2023 data (Alunos 3ª/4ª série Ensino Médio)
cols_aluno = ['ID_ESCOLA', 'IN_PUBLICA', 'ID_LOCALIZACAO', 'INSE_ALUNO', 'TX_RESP_Q01', 
              'TX_RESP_Q08', 'TX_RESP_Q12b', 'TX_RESP_Q17', 'TX_RESP_Q21d', 'PROFICIENCIA_MT_SAEB']

df_aluno = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ALUNO_34EM.csv', sep=';', 
                       usecols=cols_aluno, na_values=['*', '.', ' '], encoding='latin-1')

# Filter for valid records
df_aluno = df_aluno.dropna(subset=['PROFICIENCIA_MT_SAEB', 'INSE_ALUNO'])

# Feature Engineering to numeric
df_aluno['Sexo_Masculino'] = (df_aluno['TX_RESP_Q01'] == 'A').astype(int)
df_aluno['Possui_PC'] = df_aluno['TX_RESP_Q12b'].isin(['B', 'C', 'D']).astype(int)
df_aluno['Ed_Infantil'] = df_aluno['TX_RESP_Q17'].isin(['A', 'B']).astype(int)
df_aluno['Trabalha_Fora'] = df_aluno['TX_RESP_Q21d'].isin(['B', 'C', 'D']).astype(int)

# Map Mother's Education to numeric rank
edu_map = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4, 'F': np.nan}
df_aluno['Escolaridade_Mae_Rank'] = df_aluno['TX_RESP_Q08'].map(edu_map)

# Load School data - Using PC_FORMACAO_DOCENTE_MEDIO for High School
cols_escola = ['ID_ESCOLA', 'PC_FORMACAO_DOCENTE_MEDIO']
df_escola = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ESCOLA.csv', sep=';', 
                        usecols=cols_escola, na_values=['*', '.', ' '], encoding='latin-1')

# Merge
df_merged = pd.merge(df_aluno, df_escola, on='ID_ESCOLA', how='inner')

# Calculate correlations with Proficiencia_MT
corr_cols = ['INSE_ALUNO', 'ID_LOCALIZACAO', 'Sexo_Masculino', 'Possui_PC', 
             'Ed_Infantil', 'Trabalha_Fora', 'Escolaridade_Mae_Rank', 'PC_FORMACAO_DOCENTE_MEDIO']

correlations = df_merged[corr_cols + ['PROFICIENCIA_MT_SAEB']].corr()['PROFICIENCIA_MT_SAEB'].sort_values(ascending=False)

print("\n--- Correlação com a Nota de Matemática (SAEB 2023 - ENSINO MÉDIO) ---")
print(correlations)
