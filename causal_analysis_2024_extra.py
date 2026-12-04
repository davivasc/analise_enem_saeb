import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import os

def calculate_e_value(estimate, se, sd_y):
    d = abs(estimate) / sd_y
    e_value = np.exp(0.91 * d) + np.sqrt(np.exp(1.82 * d) - 1)
    return e_value

# 1. Carregamento dos Dados
print("Carregando dados de 2024...")
censo_cols = ['CO_ENTIDADE', 'IN_ORGAO_GREMIO_ESTUDANTIL', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA']
df_censo = pd.read_csv('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', sep=';', encoding='latin1', usecols=censo_cols)

part_cols = ['Q006', 'Q002']
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=part_cols)

res_cols = ['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC']
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=res_cols)

# Join e Limpeza
df_enem = pd.concat([df_part, df_res], axis=1)
df_enem = df_enem[df_enem['TP_PRESENCA_MT'] == 1].dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
df_full = pd.merge(df_enem, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')

# Variáveis de Controle
df_full['Renda_Baixa'] = df_full['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)
df_full['Mae_Superior'] = df_full['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df_full['Escola_Privada'] = (df_full['TP_DEPENDENCIA'] == 4).astype(int)

# --- ANÁLISE A: Impacto do Grêmio Estudantil ---
print("\n=== ANÁLISE A: O Impacto da Gestão Participativa (Grêmio) ===")
df_a = df_full.dropna(subset=['IN_ORGAO_GREMIO_ESTUDANTIL', 'SG_UF_ESC'])
if df_a['IN_ORGAO_GREMIO_ESTUDANTIL'].nunique() > 1:
    model_ps_a = smf.logit('IN_ORGAO_GREMIO_ESTUDANTIL ~ Renda_Baixa + Mae_Superior + Escola_Privada', data=df_a).fit(disp=False)
    df_a['ps'] = np.clip(model_ps_a.predict(df_a), 0.05, 0.95)
    df_a['weight'] = np.where(df_a['IN_ORGAO_GREMIO_ESTUDANTIL'] == 1, 1/df_a['ps'], 1/(1-df_a['ps']))
    
    wls_a = smf.wls('NU_NOTA_MT ~ IN_ORGAO_GREMIO_ESTUDANTIL', data=df_a, weights=df_a['weight']).fit(cov_type='HC1')
    e_val_a = calculate_e_value(wls_a.params['IN_ORGAO_GREMIO_ESTUDANTIL'], wls_a.bse['IN_ORGAO_GREMIO_ESTUDANTIL'], df_a['NU_NOTA_MT'].std())
    print(f"Impacto do Grêmio na nota de Matemática: {wls_a.params['IN_ORGAO_GREMIO_ESTUDANTIL']:.2f} pontos.")
    print(f"E-value: {e_val_a:.2f}")

# --- ANÁLISE B: Infraestrutura de Bem-Estar (Quadra + Refeitório) ---
print("\n=== ANÁLISE B: Infraestrutura de Bem-Estar (Quadra e Refeitório) ===")
df_full['BEM_ESTAR'] = ((df_full['IN_QUADRA_ESPORTES'] == 1) & (df_full['IN_REFEITORIO'] == 1)).astype(int)
df_b = df_full.dropna(subset=['BEM_ESTAR', 'SG_UF_ESC'])

if df_b['BEM_ESTAR'].nunique() > 1:
    model_ps_b = smf.logit('BEM_ESTAR ~ Renda_Baixa + Mae_Superior + Escola_Privada', data=df_b).fit(disp=False)
    df_b['ps'] = np.clip(model_ps_b.predict(df_b), 0.05, 0.95)
    df_b['weight'] = np.where(df_b['BEM_ESTAR'] == 1, 1/df_b['ps'], 1/(1-df_b['ps']))
    
    wls_b = smf.wls('NU_NOTA_MT ~ BEM_ESTAR', data=df_b, weights=df_b['weight']).fit(cov_type='HC1')
    print(f"Impacto da Infra de Bem-Estar (Quadra+Refeitório): {wls_b.params['BEM_ESTAR']:.2f} pontos.")

