import pandas as pd
import numpy as np

# Load professors
df_prof = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_PROFESSOR.csv', sep=';', 
                      usecols=['ID_ESCOLA', 'ID_TURMA', 'TX_Q020'], na_values=['*', '.', ' '], encoding='latin-1')

print("Total professor rows:", len(df_prof))
print(df_prof['TX_Q020'].value_counts(dropna=False))

# Group by ID_TURMA (some classes might have multiple teachers)
df_prof['Prof_PosGraduacao'] = df_prof['TX_Q020'].isin(['C', 'D', 'E']).astype(int)
df_prof_turma = df_prof.groupby('ID_TURMA')['Prof_PosGraduacao'].max().reset_index()
print("Total turmas:", len(df_prof_turma))
