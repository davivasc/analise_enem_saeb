import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=';', encoding='latin1'):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query:
            chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

censo_cols_mun = ['CO_MUNICIPIO', 'TP_DEPENDENCIA', 'IN_LABORATORIO_CIENCIAS', 'QT_MAT_MED']
censo_path_22 = 'Microdados do Censo Escolar da Educaá∆o B†sica 2022/dados/microdados_ed_basica_2022.csv'
df_censo_mun = ler_amostra_chunks(censo_path_22, cols=censo_cols_mun, filter_query="QT_MAT_MED > 0 and TP_DEPENDENCIA in [2,3]")

if not df_censo_mun.empty:
    df_censo_mun['IN_LABORATORIO_CIENCIAS'] = pd.to_numeric(df_censo_mun['IN_LABORATORIO_CIENCIAS'], errors='coerce').fillna(0)
    df_mun = df_censo_mun.groupby('CO_MUNICIPIO')['IN_LABORATORIO_CIENCIAS'].mean().reset_index()
    df_mun.rename(columns={'IN_LABORATORIO_CIENCIAS': 'TAXA_LAB_MUN'}, inplace=True)
    df_mun['ALTO_INVESTIMENTO_MUN'] = (df_mun['TAXA_LAB_MUN'] >= 0.5).astype(int)

    enem_cols_mun = ['CO_MUNICIPIO_ESC', 'NU_NOTA_CN', 'Q006', 'TP_PRESENCA_CN', 'TP_ESCOLA']
    enem_path_22 = 'microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv'
    df_enem_mun = ler_amostra_chunks(enem_path_22, cols=enem_cols_mun, filter_query="TP_PRESENCA_CN == 1 and TP_ESCOLA == 2")
    
    if not df_enem_mun.empty:
        df_enem_mun = df_enem_mun.dropna(subset=['CO_MUNICIPIO_ESC', 'NU_NOTA_CN', 'Q006'])
        df_espacial = pd.merge(df_enem_mun, df_mun, left_on='CO_MUNICIPIO_ESC', right_on='CO_MUNICIPIO', how='inner')
        
        if df_espacial['ALTO_INVESTIMENTO_MUN'].nunique() > 1:
            df_espacial['Renda_Alta'] = df_espacial['Q006'].isin(['F','G','H','I','J','K','L','M','N','O','P','Q']).astype(int)
            model_ps_espacial = smf.logit('ALTO_INVESTIMENTO_MUN ~ Renda_Alta', data=df_espacial).fit(disp=False)
            df_espacial['ps'] = np.clip(model_ps_espacial.predict(df_espacial), 0.01, 0.99)
            df_espacial['weight'] = np.where(df_espacial['ALTO_INVESTIMENTO_MUN'] == 1, 1 / df_espacial['ps'], 1 / (1 - df_espacial['ps']))
            wls_espacial = smf.wls('NU_NOTA_CN ~ ALTO_INVESTIMENTO_MUN', data=df_espacial, weights=df_espacial['weight']).fit(cov_type='HC1')
            print(f"Ao controlar a renda e focando apenas em alunos de escola pública, estudar em um")
            print(f"município que investe massivamente em Laboratórios (>= 50% da rede equipada)")
            print(f"confere um bônus médio de {wls_espacial.params['ALTO_INVESTIMENTO_MUN']:.2f} pontos em Ciências da Natureza.")
