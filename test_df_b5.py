import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, sep=';', encoding='latin1', chunksize=100000, cols=None):
    chunk = next(pd.read_csv(filepath, sep=sep, encoding=encoding, chunksize=chunksize, usecols=cols))
    return chunk

cols_censo_b5 = ['CO_ENTIDADE', 'TP_LOCALIZACAO', 'IN_BIBLIOTECA']
df_censo_b5 = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_b5)

df_part_b5 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])

df_enem_b5 = pd.concat([df_part_b5, df_res_b5], axis=1).dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
df_b5 = pd.merge(df_enem_b5, df_censo_b5.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
df_b5['RURAL'] = (df_b5['TP_LOCALIZACAO'] == 2).astype(int)
df_b5['IN_BIBLIOTECA'] = pd.to_numeric(df_b5['IN_BIBLIOTECA'], errors='coerce')
df_b5['Renda'] = df_b5['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)
df_b5 = df_b5.dropna()

print("Shape:", df_b5.shape)
print("Rural counts:\n", df_b5['RURAL'].value_counts())
print("Biblioteca counts:\n", df_b5['IN_BIBLIOTECA'].value_counts())
print("Renda counts:\n", df_b5['Renda'].value_counts())
