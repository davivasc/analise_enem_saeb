import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import os

# 1. Carregamento dos Dados 2024
print("Carregando dados para análise de Laboratório de Informática...")
# No ENEM 2024, a pergunta sobre computador parece ser a Q023 (baseado na listagem de colunas)
censo_cols = ['CO_ENTIDADE', 'IN_LABORATORIO_INFORMATICA', 'TP_DEPENDENCIA']
df_censo = pd.read_csv('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', sep=';', encoding='latin1', usecols=censo_cols)

part_cols = ['Q006', 'Q002', 'Q023'] # Usando Q023 para 2024
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=part_cols)

res_cols = ['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC']
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=res_cols)

# Join e Limpeza
df_enem = pd.concat([df_part, df_res], axis=1)
df_enem = df_enem[df_enem['TP_PRESENCA_MT'] == 1].dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
df_full = pd.merge(df_enem, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')

# Variáveis de Controle e Filtros
df_full['SEM_PC_CASA'] = (df_full['Q023'] == 'A').astype(int)
df_full['Renda_Baixa'] = df_full['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)
df_full['Mae_Superior'] = df_full['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df_full['Escola_Privada'] = (df_full['TP_DEPENDENCIA'] == 4).astype(int)

# Análise: Impacto do Laboratório de Informática para quem NÃO tem PC em casa
print("\n=== ANÁLISE: O Laboratório da Escola compensa a falta de PC em casa? (Dados 2024) ===")
df_no_pc = df_full[df_full['SEM_PC_CASA'] == 1].copy()

if df_no_pc['IN_LABORATORIO_INFORMATICA'].nunique() > 1:
    model_ps = smf.logit('IN_LABORATORIO_INFORMATICA ~ Renda_Baixa + Mae_Superior + Escola_Privada', data=df_no_pc).fit(disp=False)
    df_no_pc['ps'] = np.clip(model_ps.predict(df_no_pc), 0.05, 0.95)
    df_no_pc['weight'] = np.where(df_no_pc['IN_LABORATORIO_INFORMATICA'] == 1, 1/df_no_pc['ps'], 1/(1-df_no_pc['ps']))
    
    wls = smf.wls('NU_NOTA_MT ~ IN_LABORATORIO_INFORMATICA', data=df_no_pc, weights=df_no_pc['weight']).fit(cov_type='HC1')
    
    print(f"Para alunos SEM COMPUTADOR em casa:")
    print(f"Ter Laboratório de Informática na escola aumenta a nota de Matemática em: {wls.params['IN_LABORATORIO_INFORMATICA']:.2f} pontos.")
    
    # Comparativo: Efeito para quem JÁ TEM PC em casa
    df_with_pc = df_full[df_full['SEM_PC_CASA'] == 0].copy()
    model_ps_w = smf.logit('IN_LABORATORIO_INFORMATICA ~ Renda_Baixa + Mae_Superior + Escola_Privada', data=df_with_pc).fit(disp=False)
    df_with_pc['ps'] = np.clip(model_ps_w.predict(df_with_pc), 0.05, 0.95)
    df_with_pc['weight'] = np.where(df_with_pc['IN_LABORATORIO_INFORMATICA'] == 1, 1/df_with_pc['ps'], 1/(1-df_with_pc['ps']))
    wls_w = smf.wls('NU_NOTA_MT ~ IN_LABORATORIO_INFORMATICA', data=df_with_pc, weights=df_with_pc['weight']).fit(cov_type='HC1')
    
    print(f"\nPara alunos QUE JÁ POSSUEM COMPUTADOR em casa:")
    print(f"O impacto do Laboratório de Informática na escola é de: {wls_w.params['IN_LABORATORIO_INFORMATICA']:.2f} pontos.")

