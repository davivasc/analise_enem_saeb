import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

part_cols = ['Q002', 'Q006']
df_part = ler_amostra_chunks('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=part_cols)
res_cols = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'TP_DEPENDENCIA_ADM_ESC']
df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=res_cols)

df = pd.concat([df_part, df_res], axis=1)
df = df[df['TP_PRESENCA_MT'] == 1].dropna()

df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['RENDA_NUM'] = df['Q006'].map(renda_map)
df['ESCOLA_PRIVADA'] = (df['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)

df = df.dropna()

model_ps = smf.logit('MAE_SUPERIOR ~ C(RENDA_NUM) + ESCOLA_PRIVADA', data=df).fit(disp=False)
df['ps'] = np.clip(model_ps.predict(df), 0.05, 0.95)
df['weight'] = np.where(df['MAE_SUPERIOR'] == 1, 1/df['ps'], 1/(1-df['ps']))

wls = smf.wls('NU_NOTA_MT ~ MAE_SUPERIOR', data=df, weights=df['weight']).fit(cov_type='HC1')
print(f"Ganho da Mae Superior (WLS - IPW): {wls.params['MAE_SUPERIOR']:.2f}")
print(f"P-value: {wls.pvalues['MAE_SUPERIOR']:.4f}")

ols = smf.ols('NU_NOTA_MT ~ MAE_SUPERIOR + C(RENDA_NUM) + ESCOLA_PRIVADA', data=df).fit(cov_type='HC1')
print(f"\nGanho da Mae Superior (OLS Tradicional): {ols.params['MAE_SUPERIOR']:.2f}")
print(f"P-value: {ols.pvalues['MAE_SUPERIOR']:.4f}")

