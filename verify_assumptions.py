import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None):
    chunks = []
    for chunk in pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

def get_balance_metric(df, covariates, treat_col, weight_col):
    balance_issues = []
    for cov in covariates:
        if pd.api.types.is_numeric_dtype(df[cov]):
            mean_treat_w = np.average(df[df[treat_col] == 1][cov], weights=df[df[treat_col] == 1][weight_col])
            mean_ctrl_w = np.average(df[df[treat_col] == 0][cov], weights=df[df[treat_col] == 0][weight_col])
            diff = abs(mean_treat_w - mean_ctrl_w)
            # Regra de bolso na econometria: diferença padronizada > 0.1 indica problema grave de balanceamento
            std_cov = df[cov].std()
            std_diff = diff / std_cov if std_cov > 0 else 0
            if std_diff > 0.1:
                balance_issues.append((cov, std_diff))
    return balance_issues

print("Verificando Pressupostos Causais Silenciosamente...")

# Testando Análise 4.4 (PC vs Celular) - que possui filtros rígidos
cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006']
df_enem_5 = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_enem_5, filter_query="NU_NOTA_MT == NU_NOTA_MT")
if not df_enem_5.empty:
    df_enem_5 = df_enem_5.dropna()
    df_dig = df_enem_5[(df_enem_5['Q025'] == 'B') & (df_enem_5['Q006'].isin(['C', 'D', 'E']))].copy()
    df_dig['TEM_PC'] = (df_dig['Q024'] != 'A').astype(int)
    df_dig = df_dig[(df_dig['TEM_PC'] == 1) | (df_dig['Q022'] != 'A')]
    df_dig['Renda_Num'] = df_dig['Q006'].map({'C': 1, 'D': 2, 'E': 3})
    model_ps5 = smf.logit('TEM_PC ~ Renda_Num', data=df_dig).fit(disp=False)
    df_dig['ps'] = np.clip(model_ps5.predict(df_dig), 0.01, 0.99)
    df_dig['weight'] = np.where(df_dig['TEM_PC'] == 1, 1 / df_dig['ps'], 1 / (1 - df_dig['ps']))
    
    issues = get_balance_metric(df_dig, ['Renda_Num'], 'TEM_PC', 'weight')
    print(f"Problemas 4.4 (PC vs Celular): {issues}")

# Testando Análise 5.4 (IF) - Filtro Extremo de Escolas
cols_if = ['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'TP_PRESENCA_MT']
df_res_if = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_if)
df_part_if = ler_amostra_chunks('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006', 'Q002'])
df_if = pd.concat([df_part_if, df_res_if], axis=1)
df_if = df_if[df_if['TP_PRESENCA_MT'] == 1.0].dropna(subset=['NU_NOTA_MT', 'SG_UF_ESC'])
df_if = df_if[df_if['TP_DEPENDENCIA_ADM_ESC'].isin([1, 2, 3])].copy()
df_if['IS_FEDERAL'] = (df_if['TP_DEPENDENCIA_ADM_ESC'] == 1).astype(int)
df_if['Renda'] = df_if['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)
df_if['Escolaridade_Mae'] = df_if['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)
model_ps_if = smf.logit('IS_FEDERAL ~ Renda + Escolaridade_Mae', data=df_if).fit(disp=False) # Simplificado para teste
df_if['ps'] = np.clip(model_ps_if.predict(df_if), 0.01, 0.99)
df_if['weight'] = np.where(df_if['IS_FEDERAL'] == 1, 1 / df_if['ps'], 1 / (1 - df_if['ps']))

issues_if = get_balance_metric(df_if, ['Renda', 'Escolaridade_Mae'], 'IS_FEDERAL', 'weight')
print(f"Problemas 5.4 (IF): {issues_if}")

