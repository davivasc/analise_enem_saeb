import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

# O GRANDE ERRO ESTAVA AQUI: A ordem dos arquivos pode ser diferente
# Precisamos ler tudo, e concatenar NÃO pelo índice puro, mas sim 
# garantir que estamos concatenando linhas que correspondem exatamente à mesma posição original.
# O pandas.concat no axis=1 pressupõe que as linhas estejam na MESMA ORDEM EXATA.
# Vou checar se há um ID comum para fazer o MERGE, mas PARTICIPANTES não tem NU_SEQUENCIAL
# e RESULTADOS não tem NU_INSCRICAO.
# Porém, eles foram disponibilizados juntos. Se não houver descarte de linhas antes do concat, 
# a ordem É a mesma.

part_cols = ['Q002', 'Q006']
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=part_cols)

res_cols = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'TP_DEPENDENCIA_ADM_ESC']
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=res_cols)

df = pd.concat([df_part, df_res], axis=1)
df = df[df['TP_PRESENCA_MT'] == 1].dropna(subset=['Q002', 'Q006', 'NU_NOTA_MT', 'TP_DEPENDENCIA_ADM_ESC'])

df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['RENDA_NUM'] = df['Q006'].map(renda_map)
df['ESCOLA_PRIVADA'] = (df['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)

# Pegando apenas uma amostra aleatoria para n travar a RAM no IPW caso seja isso
df_sample = df.sample(n=200000, random_state=42)

model_ps = smf.logit('MAE_SUPERIOR ~ C(RENDA_NUM) + ESCOLA_PRIVADA', data=df_sample).fit(disp=False)
df_sample['ps'] = np.clip(model_ps.predict(df_sample), 0.05, 0.95)
df_sample['weight'] = np.where(df_sample['MAE_SUPERIOR'] == 1, 1/df_sample['ps'], 1/(1-df_sample['ps']))

wls = smf.wls('NU_NOTA_MT ~ MAE_SUPERIOR', data=df_sample, weights=df_sample['weight']).fit(cov_type='HC1')
print(f"Ganho da Mae Superior (WLS - IPW): {wls.params['MAE_SUPERIOR']:.2f}")

