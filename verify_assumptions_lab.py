import pandas as pd
import numpy as np

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols, low_memory=False)

def get_balance_metric(df, covariates, treat_col, weight_col):
    balance_issues = []
    for cov in covariates:
        if pd.api.types.is_numeric_dtype(df[cov]):
            mean_treat_w = np.average(df[df[treat_col] == 1][cov], weights=df[df[treat_col] == 1][weight_col])
            mean_ctrl_w = np.average(df[df[treat_col] == 0][cov], weights=df[df[treat_col] == 0][weight_col])
            diff = abs(mean_treat_w - mean_ctrl_w)
            std_cov = df[cov].std()
            std_diff = diff / std_cov if std_cov > 0 else 0
            if std_diff > 0.1:
                balance_issues.append((cov, std_diff))
    return balance_issues

print("Verificando Pressupostos Causais na Seção 6.1 (Laboratório)...")
cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA']
df_censo_lab = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_lab)

enem_cols_lab = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
res_2024_lab = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=enem_cols_lab)

df_censo_lab = df_censo_lab.dropna()
res_2024_lab = res_2024_lab[(res_2024_lab['TP_PRESENCA_CN'] == 1.0)].dropna(subset=['CO_ESCOLA', 'NU_NOTA_CN'])
df_lab = pd.merge(res_2024_lab, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner').dropna(subset=['SG_UF_ESC'])

import statsmodels.formula.api as smf
formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'
model_ps_lab = smf.logit(formula_ps, data=df_lab).fit(disp=False)
df_lab['ps'] = np.clip(model_ps_lab.predict(df_lab), 0.01, 0.99)
df_lab['weight'] = np.where(df_lab['IN_LABORATORIO_CIENCIAS'] == 1, 1 / df_lab['ps'], 1 / (1 - df_lab['ps']))

covariates = ['IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']
issues = get_balance_metric(df_lab, covariates, 'IN_LABORATORIO_CIENCIAS', 'weight')
print(f"Problemas de balanceamento (SMD > 0.1): {issues}")

