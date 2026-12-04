import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

# Load data
cols_aluno = ['ID_ESCOLA', 'ID_TURMA', 'IN_PUBLICA', 'ID_LOCALIZACAO', 'INSE_ALUNO', 'TX_RESP_Q01', 
              'TX_RESP_Q08', 'TX_RESP_Q12b', 'TX_RESP_Q17', 'TX_RESP_Q21d', 'PROFICIENCIA_MT_SAEB']
df_aluno = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ALUNO_9EF.csv', sep=';', 
                       usecols=cols_aluno, na_values=['*', '.', ' '], encoding='latin-1')

df_aluno = df_aluno[df_aluno['IN_PUBLICA'] == 1].dropna(subset=['PROFICIENCIA_MT_SAEB', 'INSE_ALUNO'])

df_aluno['Sexo_Masculino'] = (df_aluno['TX_RESP_Q01'] == 'A').astype(int)
df_aluno['Tem_Computador'] = df_aluno['TX_RESP_Q12b'].isin(['B', 'C', 'D']).astype(int)
df_aluno['Ed_Infantil'] = df_aluno['TX_RESP_Q17'].isin(['A', 'B']).astype(int)
df_aluno['Trabalho_Adolescente'] = df_aluno['TX_RESP_Q21d'].isin(['B', 'C', 'D']).astype(int)

def map_escolaridade(x):
    if x in ['A', 'B', 'C']: return 0
    elif x == 'D': return 1
    elif x == 'E': return 2
    else: return np.nan
df_aluno['Escolaridade_Mae'] = df_aluno['TX_RESP_Q08'].apply(map_escolaridade)

cols_escola = ['ID_ESCOLA', 'PC_FORMACAO_DOCENTE_FINAL']
df_escola = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ESCOLA.csv', sep=';', 
                        usecols=cols_escola, na_values=['*', '.', ' '], encoding='latin-1')

cols_prof = ['ID_TURMA', 'TX_Q020']
df_prof = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_PROFESSOR.csv', sep=';', 
                      usecols=cols_prof, na_values=['*', '.', ' '], encoding='latin-1')
df_prof['Prof_PosGraduacao'] = df_prof['TX_Q020'].isin(['C', 'D', 'E']).astype(int)
df_prof_turma = df_prof.groupby('ID_TURMA')['Prof_PosGraduacao'].max().reset_index()

df_saeb = pd.merge(df_aluno, df_escola, on='ID_ESCOLA', how='inner')
df_saeb = pd.merge(df_saeb, df_prof_turma, on='ID_TURMA', how='inner')

df_saeb['Formacao_Adequada'] = (df_saeb['PC_FORMACAO_DOCENTE_FINAL'] >= 50).astype(int)
df_saeb['Localizacao_Urbana'] = (df_saeb['ID_LOCALIZACAO'] == 1).astype(int)

df_saeb = df_saeb.dropna(subset=['Escolaridade_Mae', 'Formacao_Adequada', 'INSE_ALUNO', 'Prof_PosGraduacao'])

def compare(df, treat_col, outcome_col, confounders):
    # Propensity Score
    formula_ps = f"{treat_col} ~ {' + '.join(confounders)}"
    ps_model = smf.logit(formula=formula_ps, data=df).fit(disp=False)
    df['PS'] = np.clip(ps_model.predict(df), 0.01, 0.99)
    df['IPW_Weight'] = np.where(df[treat_col] == 1, 1 / df['PS'], 1 / (1 - df['PS']))
    
    # 1. Simple IPW
    wls_simple = smf.wls(f"{outcome_col} ~ {treat_col}", data=df, weights=df['IPW_Weight']).fit(cov_type='HC3')
    ate_simple = wls_simple.params[treat_col]
    
    # 2. Doubly Robust
    formula_dr = f"{outcome_col} ~ {treat_col} + {' + '.join(confounders)}"
    wls_dr = smf.wls(formula_dr, data=df, weights=df['IPW_Weight']).fit(cov_type='HC3')
    ate_dr = wls_dr.params[treat_col]
    
    print(f"\\n--- {treat_col} ---")
    print(f"IPW Simples (Sem covariáveis): {ate_simple:.2f} pontos")
    print(f"IPW Duplamente Robusto:        {ate_dr:.2f} pontos")
    print(f"Diferença Absoluta (Viés mitigado): {abs(ate_simple - ate_dr):.2f} pontos")

compare(df_saeb, 'Ed_Infantil', 'PROFICIENCIA_MT_SAEB', ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana"])
compare(df_saeb, 'Trabalho_Adolescente', 'PROFICIENCIA_MT_SAEB', ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana", "Sexo_Masculino"])
compare(df_saeb, 'Tem_Computador', 'PROFICIENCIA_MT_SAEB', ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana"])
compare(df_saeb, 'Formacao_Adequada', 'PROFICIENCIA_MT_SAEB', ["INSE_ALUNO", "Localizacao_Urbana"])
compare(df_saeb, 'Prof_PosGraduacao', 'PROFICIENCIA_MT_SAEB', ["INSE_ALUNO", "Localizacao_Urbana"])
