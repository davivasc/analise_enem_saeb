import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols)

print("Testando IPW Biblioteca com mais controles de infra/qualidade escolar...")
cols_censo = ['CO_ENTIDADE', 'IN_BIBLIOTECA', 'TP_LOCALIZACAO', 'IN_AGUA_POTAVEL', 'IN_INTERNET_APRENDIZAGEM', 'IN_LABORATORIO_CIENCIAS', 'IN_LABORATORIO_INFORMATICA']
df_censo = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo)

cols_enem = ['CO_ESCOLA', 'NU_NOTA_MT', 'SG_UF_ESC', 'TP_DEPENDENCIA_ADM_ESC', 'TP_PRESENCA_MT']
df_enem = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_enem)

if not df_censo.empty and not df_enem.empty:
    df_enem = df_enem[df_enem['TP_PRESENCA_MT'] == 1].dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
    df_merged = pd.merge(df_enem, df_censo.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    
    df_merged['IN_BIBLIOTECA'] = pd.to_numeric(df_merged['IN_BIBLIOTECA'], errors='coerce')
    df_reg = df_merged.dropna().copy()
    
    # Modelo Atual
    model_ps_old = smf.logit('IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC) + C(TP_LOCALIZACAO)', data=df_reg).fit(disp=False)
    df_reg['ps_old'] = np.clip(model_ps_old.predict(df_reg), 0.05, 0.95)
    df_reg['weight_old'] = np.where(df_reg['IN_BIBLIOTECA'] == 1, 1/df_reg['ps_old'], 1/(1-df_reg['ps_old']))
    wls_old = smf.wls('NU_NOTA_MT ~ IN_BIBLIOTECA', data=df_reg, weights=df_reg['weight_old']).fit(cov_type='HC1')
    print(f"ATE Atual (Apenas Geo/Rede): {wls_old.params['IN_BIBLIOTECA']:.2f}")

    # Modelo Novo (Controlando o "Abandono da Escola")
    formula = 'IN_BIBLIOTECA ~ C(TP_DEPENDENCIA_ADM_ESC) + C(SG_UF_ESC) + C(TP_LOCALIZACAO) + IN_INTERNET_APRENDIZAGEM + IN_LABORATORIO_CIENCIAS + IN_AGUA_POTAVEL'
    model_ps_new = smf.logit(formula, data=df_reg).fit(disp=False)
    df_reg['ps_new'] = np.clip(model_ps_new.predict(df_reg), 0.05, 0.95)
    df_reg['weight_new'] = np.where(df_reg['IN_BIBLIOTECA'] == 1, 1/df_reg['ps_new'], 1/(1-df_reg['ps_new']))
    wls_new = smf.wls('NU_NOTA_MT ~ IN_BIBLIOTECA', data=df_reg, weights=df_reg['weight_new']).fit(cov_type='HC1')
    print(f"ATE Novo (Controlando Infra Básica/Degradação): {wls_new.params['IN_BIBLIOTECA']:.2f}")

