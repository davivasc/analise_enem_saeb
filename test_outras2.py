import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols)

df = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'Q025', 'TP_ESTADO_CIVIL', 'TP_FAIXA_ETARIA'])
df = df[df['TP_PRESENCA_MT'] == 1].dropna()

renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['Renda_Num'] = df['Q006'].map(renda_map)
df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df['ESCOLA_PRIVADA'] = (df['TP_ESCOLA'] == 3).astype(int)

df = df.sample(n=200000, random_state=42)

print("\n--- TESTE 4: A PENALIDADE DE SER CASADO/A (CUSTO DA FAMÍLIA PRECOCE) ---")
# Comparando pessoas na mesma faixa etária (ex: Jovens adultos 20-25 anos, Faixas 6 a 10)
# TP_ESTADO_CIVIL: 1 = Solteiro, 2 = Casado/Mora junto
df_civil = df[(df['TP_FAIXA_ETARIA'].isin([6, 7, 8, 9, 10]))].copy()
df_civil['IS_CASADO'] = (df_civil['TP_ESTADO_CIVIL'] == 2).astype(int)
if df_civil['IS_CASADO'].nunique() > 1:
    model_ps_civil = smf.logit('IS_CASADO ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_civil).fit(disp=False)
    df_civil['ps'] = np.clip(model_ps_civil.predict(df_civil), 0.05, 0.95)
    df_civil['weight'] = np.where(df_civil['IS_CASADO'] == 1, 1/df_civil['ps'], 1/(1-df_civil['ps']))
    wls_civil = smf.wls('NU_NOTA_MT ~ IS_CASADO', data=df_civil, weights=df_civil['weight']).fit()
    print(f"Custo Causal do Casamento Precoce (MT): {wls_civil.params['IS_CASADO']:.2f} pontos")

print("\n--- TESTE 5: O VALOR DA INTERNET NA EXTREMA POBREZA (SALVA-VIDAS?) ---")
# Vamos focar APENAS na Renda A e B (Pobres e Miseráveis)
# Q025: Tem internet (B=Sim)
df_net = df[df['Renda_Num'] <= 2].copy()
df_net['TEM_INTERNET'] = (df_net['Q025'] == 'B').astype(int)
if df_net['TEM_INTERNET'].nunique() > 1:
    # Não controlamos por renda porque a renda já é quase nula para todos.
    model_ps_net = smf.logit('TEM_INTERNET ~ MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_net).fit(disp=False)
    df_net['ps'] = np.clip(model_ps_net.predict(df_net), 0.05, 0.95)
    df_net['weight'] = np.where(df_net['TEM_INTERNET'] == 1, 1/df_net['ps'], 1/(1-df_net['ps']))
    wls_net = smf.wls('NU_NOTA_MT ~ TEM_INTERNET', data=df_net, weights=df_net['weight']).fit()
    print(f"Bônus de ter Internet dentro da Extrema Pobreza: {wls_net.params['TEM_INTERNET']:.2f} pontos")


print("\n--- TESTE 6: O POLO OPOSTO - O IMPACTO DE SER CLASSE A ---")
# Comparando classe Alta (Rendas P e Q - Mais de 20 mil) contra a classe Média-Alta
# Tratamento: Ser Ultra-Rico
df_rico = df[df['Renda_Num'] >= 10].copy() # Acima de 5 mil reais
df_rico['IS_ULTRA_RICO'] = (df_rico['Renda_Num'] >= 16).astype(int)
if df_rico['IS_ULTRA_RICO'].nunique() > 1:
    model_ps_rico = smf.logit('IS_ULTRA_RICO ~ MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_rico).fit(disp=False)
    df_rico['ps'] = np.clip(model_ps_rico.predict(df_rico), 0.05, 0.95)
    df_rico['weight'] = np.where(df_rico['IS_ULTRA_RICO'] == 1, 1/df_rico['ps'], 1/(1-df_rico['ps']))
    wls_rico = smf.wls('NU_NOTA_MT ~ IS_ULTRA_RICO', data=df_rico, weights=df_rico['weight']).fit()
    print(f"Bônus da Riqueza Extrema vs Média-Alta (P/Q vs J/K/L/M/N/O): {wls_rico.params['IS_ULTRA_RICO']:.2f} pontos")

