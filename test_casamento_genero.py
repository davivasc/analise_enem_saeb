import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols)

# Carregando dados
cols = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_ESTADO_CIVIL', 'TP_FAIXA_ETARIA', 'TP_SEXO', 'TP_ST_CONCLUSAO', 'TP_ANO_CONCLUIU']
df = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols)
df = df[df['TP_PRESENCA_MT'] == 1].dropna()

# Filtros Básicos
renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['Renda_Num'] = df['Q006'].map(renda_map)
df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df['ESCOLA_PRIVADA'] = (df['TP_ESCOLA'] == 3).astype(int)

# Tratamento da variável de Conclusão (Para evitar NaN problemáticos, agrupamos por tempo de fora da escola)
df['ANO_CONCLUIU_NUM'] = pd.to_numeric(df['TP_ANO_CONCLUIU'], errors='coerce').fillna(0)

# Filtrando jovens adultos (ex: 19 a 25 anos) e CASADOS
df_casados = df[(df['TP_FAIXA_ETARIA'].isin([4, 5, 6, 7, 8, 9, 10])) & (df['TP_ESTADO_CIVIL'] == 2)].copy()

# Tratamento: Ser Mulher (dentro da população de jovens casados)
df_casados['IS_FEMALE'] = (df_casados['TP_SEXO'] == 'F').astype(int)

print("\n--- TESTE: O Custo do Casamento para as Mulheres ---")
if df_casados['IS_FEMALE'].nunique() > 1:
    # O modelo agora controla pelo Ano de Conclusão (Tempo fora da escola), Renda, Escola e Mãe
    model_ps = smf.logit('IS_FEMALE ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA + C(ANO_CONCLUIU_NUM)', data=df_casados).fit(disp=False)
    df_casados['ps'] = np.clip(model_ps.predict(df_casados), 0.05, 0.95)
    df_casados['weight'] = np.where(df_casados['IS_FEMALE'] == 1, 1/df_casados['ps'], 1/(1-df_casados['ps']))
    
    wls = smf.wls('NU_NOTA_MT ~ IS_FEMALE', data=df_casados, weights=df_casados['weight']).fit(cov_type='HC1')
    print(f"Penalidade de ser MULHER dentro do casamento: {wls.params['IS_FEMALE']:.2f} pontos")
    print(f"P-value: {wls.pvalues['IS_FEMALE']:.4f}")
