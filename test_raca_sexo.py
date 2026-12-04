import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols)

df = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_COR_RACA', 'TP_SEXO', 'TP_LINGUA'])
df = df[df['TP_PRESENCA_MT'] == 1].dropna()

renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['Renda_Num'] = df['Q006'].map(renda_map)
df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df['ESCOLA_PRIVADA'] = (df['TP_ESCOLA'] == 3).astype(int)
df = df.dropna()

print("--- TESTE RAÇA ---")
# 1 = Branca, 2 = Preta, 3 = Parda.
# Vamos comparar Brancos vs Negros/Pardos
df_raca = df[df['TP_COR_RACA'].isin([1, 2, 3])].copy()
df_raca['IS_NEGRO'] = df_raca['TP_COR_RACA'].isin([2, 3]).astype(int)

# Pegar amostra pra não explodir memoria no OLS
df_raca_samp = df_raca.sample(n=200000, random_state=42)
model_ps_raca = smf.logit('IS_NEGRO ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_raca_samp).fit(disp=False)
df_raca_samp['ps'] = np.clip(model_ps_raca.predict(df_raca_samp), 0.05, 0.95)
df_raca_samp['weight'] = np.where(df_raca_samp['IS_NEGRO'] == 1, 1/df_raca_samp['ps'], 1/(1-df_raca_samp['ps']))
wls_raca = smf.wls('NU_NOTA_MT ~ IS_NEGRO', data=df_raca_samp, weights=df_raca_samp['weight']).fit()
print(f"Penalidade Racial (MT): {wls_raca.params['IS_NEGRO']:.2f}")

print("\n--- TESTE SEXO ---")
# F = Feminino
df_sexo = df.copy().sample(n=200000, random_state=42)
df_sexo['IS_FEMALE'] = (df_sexo['TP_SEXO'] == 'F').astype(int)
model_ps_sexo = smf.logit('IS_FEMALE ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_sexo).fit(disp=False)
df_sexo['ps'] = np.clip(model_ps_sexo.predict(df_sexo), 0.05, 0.95)
df_sexo['weight'] = np.where(df_sexo['IS_FEMALE'] == 1, 1/df_sexo['ps'], 1/(1-df_sexo['ps']))
wls_sexo_mt = smf.wls('NU_NOTA_MT ~ IS_FEMALE', data=df_sexo, weights=df_sexo['weight']).fit()
wls_sexo_red = smf.wls('NU_NOTA_REDACAO ~ IS_FEMALE', data=df_sexo, weights=df_sexo['weight']).fit()
print(f"Impacto Mulher (MT): {wls_sexo_mt.params['IS_FEMALE']:.2f}")
print(f"Impacto Mulher (Redacao): {wls_sexo_red.params['IS_FEMALE']:.2f}")

print("\n--- TESTE LINGUA ---")
# TP_LINGUA: 0 = Inglês, 1 = Espanhol
df_lang = df.copy().sample(n=200000, random_state=42)
df_lang['IS_ENGLISH'] = (df_lang['TP_LINGUA'] == 0).astype(int)
model_ps_lang = smf.logit('IS_ENGLISH ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_lang).fit(disp=False)
df_lang['ps'] = np.clip(model_ps_lang.predict(df_lang), 0.05, 0.95)
df_lang['weight'] = np.where(df_lang['IS_ENGLISH'] == 1, 1/df_lang['ps'], 1/(1-df_lang['ps']))
wls_lang = smf.wls('NU_NOTA_MT ~ IS_ENGLISH', data=df_lang, weights=df_lang['weight']).fit()
print(f"Premio do Inglês (MT): {wls_lang.params['IS_ENGLISH']:.2f}")

