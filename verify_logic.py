import pandas as pd
import numpy as np

# Testando como os dados estão agrupados
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=['Q002', 'Q006'])
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['NU_NOTA_MT', 'TP_PRESENCA_MT', 'TP_DEPENDENCIA_ADM_ESC'])

df = pd.concat([df_part, df_res], axis=1)
df = df[df['TP_PRESENCA_MT'] == 1].dropna(subset=['Q002', 'Q006', 'NU_NOTA_MT', 'TP_DEPENDENCIA_ADM_ESC'])

# Análise Básica Exploratória sem modelos
print("MEDIA DE MATEMATICA POR ESCOLARIDADE DA MÃE (BRUTO - SEM CONTROLE):")
print(df.groupby('Q002')['NU_NOTA_MT'].mean().sort_index())

print("\nDISTRIBUICAO DE ESCOLARIDADE MATERNA:")
print(df['Q002'].value_counts(normalize=True).sort_index())

print("\nRELAÇÃO RENDA VS ESCOLARIDADE (Renda C - F/G):")
# Quantas pessoas de mãe com superior estão nas faixas de renda baixa?
c_renda = df[df['Q006'] == 'C']
print(c_renda.groupby('Q002')['NU_NOTA_MT'].mean().sort_index())
