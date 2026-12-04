import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

cols = ['NU_NOTA_MT', 'Q006', 'Q005', 'TP_PRESENCA_MT']
df = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols)

df = df[df['TP_PRESENCA_MT'] == 1].dropna()

# Q005 é o número de pessoas na residência. (Vem como numérico inteiro, mas precisamos confirmar o formato)
# Vamos transformar em numérico e pegar famílias com muita gente (> 5)
df['Q005'] = pd.to_numeric(df['Q005'], errors='coerce')
df = df.dropna(subset=['Q005'])

# Tratamento: Lar Superlotado (Fadiga) - mais de 5 pessoas na mesma casa
df['FADIGA_LAR'] = (df['Q005'] > 5).astype(int)

renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['Renda_Num'] = df['Q006'].map(renda_map)
df = df.dropna(subset=['Renda_Num'])

if df['FADIGA_LAR'].nunique() > 1:
    model_ps = smf.logit('FADIGA_LAR ~ C(Renda_Num)', data=df).fit(disp=False)
    df['ps'] = np.clip(model_ps.predict(df), 0.05, 0.95)
    df['weight'] = np.where(df['FADIGA_LAR'] == 1, 1/df['ps'], 1/(1-df['ps']))

    wls = smf.wls('NU_NOTA_MT ~ FADIGA_LAR', data=df, weights=df['weight']).fit(cov_type='HC1')
    print(f"Fadiga Lar (Pessoas > 5) ATE: {wls.params['FADIGA_LAR']:.2f}")
    print(f"P-value: {wls.pvalues['FADIGA_LAR']}")

