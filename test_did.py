import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra_chunks(filepath, cols, filter_query=None, chunksize=100000):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query:
            chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

cols = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q024', 'TP_PRESENCA_MT']

print("Carregando 2019...")
df_2019 = ler_amostra_chunks('microdados_enem_2019/DADOS/MICRODADOS_ENEM_2019.csv', cols=cols)
df_2019['Ano'] = 2019
df_2019['Post'] = 0

print("Carregando 2022...")
df_2022 = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols)
df_2022['Ano'] = 2022
df_2022['Post'] = 1

df = pd.concat([df_2019, df_2022], ignore_index=True).dropna(subset=['Q006', 'TP_ESCOLA', 'Q024', 'TP_PRESENCA_MT'])

# 1. DiD Escola Privada
df_escola = df[(df['TP_ESCOLA'].isin([2, 3])) & (df['TP_PRESENCA_MT'] == 1)].dropna(subset=['NU_NOTA_MT']).copy()
df_escola['is_private'] = (df_escola['TP_ESCOLA'] == 3).astype(int)
wls_1 = smf.ols('NU_NOTA_MT ~ is_private * Post', data=df_escola).fit(cov_type='HC1')
print("DiD Escola Privada:")
print(wls_1.params)

# 2. DiD Computador
df_pc = df[(df['Q006'].isin(['C', 'D', 'E'])) & (df['TP_PRESENCA_MT'] == 1)].dropna(subset=['NU_NOTA_MT']).copy()
df_pc['TEM_PC'] = (df_pc['Q024'] != 'A').astype(int)
wls_2 = smf.ols('NU_NOTA_MT ~ TEM_PC * Post', data=df_pc).fit(cov_type='HC1')
print("\nDiD PC:")
print(wls_2.params)

# 3. DiD Evasão
df_evasao = df.copy()
df_evasao['EXTREMA_POBREZA'] = (df_evasao['Q006'] == 'A').astype(int)
df_evasao['FALTOU'] = (df_evasao['TP_PRESENCA_MT'] == 0).astype(int)
logit_3 = smf.logit('FALTOU ~ EXTREMA_POBREZA * Post', data=df_evasao).fit(disp=False)
print("\nDiD Evasão:")
print(logit_3.params)

