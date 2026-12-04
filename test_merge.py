import pandas as pd
import numpy as np

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=';', encoding='latin1'):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query:
            chunk = chunk.query(filter_query)
        chunks.append(chunk)
    if chunks:
        df_final = pd.concat(chunks, ignore_index=True)
        return df_final
    return pd.DataFrame()

cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA']
censo_path = 'microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv'
df_censo = ler_amostra_chunks(censo_path, cols=cols_censo, filter_query="QT_MAT_MED > 0")

df_part_1 = ler_amostra_chunks('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'], chunksize=50000)
df_res_1 = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT'], chunksize=50000)

df_enem_1 = pd.concat([df_part_1, df_res_1], axis=1)
df_enem_1 = df_enem_1[df_enem_1['TP_PRESENCA_MT'] == 1].dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT', 'Q006'])

df_censo['QT_MAT_MED'] = pd.to_numeric(df_censo['QT_MAT_MED'], errors='coerce')
df_censo['QT_DOC_MED'] = pd.to_numeric(df_censo['QT_DOC_MED'], errors='coerce')
df_censo = df_censo[(df_censo['QT_DOC_MED'] > 0)].dropna()

df_censo['ALUNO_POR_PROF'] = df_censo['QT_MAT_MED'] / df_censo['QT_DOC_MED']
df_censo['SUPERLOTADA'] = (df_censo['ALUNO_POR_PROF'] > 35).astype(int)

df_1 = pd.merge(df_enem_1, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
print("Shape do merge:", df_1.shape)
print(df_1.head())
print("Superlotada dist:", df_1['SUPERLOTADA'].value_counts())
print("Renda Alta dist:", df_1['Q006'].isin(['F','G','H','I','J','K','L','M','N','O','P','Q']).value_counts())

