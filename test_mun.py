import pandas as pd
import numpy as np

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=';', encoding='latin1'):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query:
            chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

censo_cols = ['CO_MUNICIPIO', 'TP_DEPENDENCIA', 'IN_LABORATORIO_CIENCIAS', 'QT_MAT_MED']
df_censo = ler_amostra_chunks('Microdados do Censo Escolar da Educaá∆o B†sica 2022/dados/microdados_ed_basica_2022.csv', cols=censo_cols, filter_query="QT_MAT_MED > 0 and TP_DEPENDENCIA in [2,3]")

df_mun = df_censo.groupby('CO_MUNICIPIO')['IN_LABORATORIO_CIENCIAS'].mean().reset_index()
df_mun.rename(columns={'IN_LABORATORIO_CIENCIAS': 'TAXA_LAB_MUN'}, inplace=True)
df_mun['ALTO_INVESTIMENTO_MUN'] = (df_mun['TAXA_LAB_MUN'] >= 0.5).astype(int)

enem_cols = ['CO_MUNICIPIO_ESC', 'NU_NOTA_CN', 'Q006', 'TP_PRESENCA_CN']
df_enem = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=enem_cols, filter_query="TP_PRESENCA_CN == 1 and CO_MUNICIPIO_ESC == CO_MUNICIPIO_ESC")

df_merge = pd.merge(df_enem, df_mun, left_on='CO_MUNICIPIO_ESC', right_on='CO_MUNICIPIO', how='inner')
df_merge = df_merge.dropna(subset=['NU_NOTA_CN', 'Q006'])

print("Shape:", df_merge.shape)
print(df_merge['ALTO_INVESTIMENTO_MUN'].value_counts())
