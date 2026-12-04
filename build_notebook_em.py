import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(nbf.v4.new_markdown_cell("""\
# Análise Causal - SAEB 2023 Ensino Médio (DADOS REAIS)
**Inferência Causal com Métodos Observacionais (IPW e PSM)**

Este *notebook* implementa análises causais sobre os microdados REAIS do SAEB 2023 (focando na 3ª/4ª série do Ensino Médio), restritas à **Rede Pública de Ensino** para garantir a validade do pressuposto de Positividade (Suporte Comum). 

As análises implementadas foram mapeadas com base nos questionários reais do INEP:
1. Efeito da Educação Infantil no Desempenho Futuro (`TX_RESP_Q17`)
2. Impacto do Trabalho Adolescente (`TX_RESP_Q21d`)
3. Efeito do Acesso à Tecnologia / Computador (`TX_RESP_Q12b`)
4. Impacto da Adequação da Formação Docente (`PC_FORMACAO_DOCENTE_MEDIO`)
5. O Efeito Causal da Pós-Graduação do Professor (`TX_Q020`)

**Metodologia**: Utilizaremos o *Inverse Probability Weighting* (IPW). O IPW calcula a probabilidade de um aluno receber o tratamento (Propensity Score) dado um conjunto de variáveis de confusão (Confounders). Em seguida, pondera-se a regressão (WLS ponderado) para isolar o efeito causal.
"""))

cells.append(nbf.v4.new_code_cell("""\
import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os
import unicodedata

# Configurações visuais
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 5)
warnings.filterwarnings('ignore')

def safe_fn(text):
    normalized = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    return normalized.lower().replace(' ', '_').replace(':', '').replace('/', '_')
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Funções de Apoio (Propensity Score, Suporte Comum, Love Plot e IPW)
"""))

cells.append(nbf.v4.new_code_cell("""\
def plot_positivity(df, ps_col, treat_col, title):
    \"\"\"Plota a densidade do Propensity Score para verificar o Suporte Comum.\"\"\"
    plt.figure(figsize=(8, 5))
    sns.kdeplot(data=df[df[treat_col] == 1], x=ps_col, fill=True, label='Tratados (T=1)', color='teal')
    sns.kdeplot(data=df[df[treat_col] == 0], x=ps_col, fill=True, label='Controles (T=0)', color='coral')
    plt.title(f'Pressuposto da Positividade (Suporte Comum)\\n{title}', fontsize=14)
    plt.xlabel('Propensity Score (Probabilidade do Tratamento)')
    plt.ylabel('Densidade')
    plt.legend()
    plt.tight_layout()
    os.makedirs('output_tcc', exist_ok=True)
    plt.savefig(f'output_tcc/saeb_em_suporte_comum_{safe_fn(title)}.png', bbox_inches='tight')
    plt.show()

def plot_covariate_balance(df, covariates, treat_col, weight_col, title="Love Plot: Balanceamento de Covariáveis"):
    \"\"\"Gera um Love Plot usando o Standardized Mean Difference (SMD) para verificar o pareamento das covariáveis.\"\"\"
    balance_data = []
    for cov in covariates:
        if not pd.api.types.is_numeric_dtype(df[cov]):
            continue
            
        treat_mean = df[df[treat_col] == 1][cov].mean()
        ctrl_mean = df[df[treat_col] == 0][cov].mean()
        treat_var = df[df[treat_col] == 1][cov].var()
        ctrl_var = df[df[treat_col] == 0][cov].var()
        
        pooled_std = np.sqrt((treat_var + ctrl_var) / 2) if (treat_var + ctrl_var) > 0 else 1e-6
        smd = (treat_mean - ctrl_mean) / pooled_std
        
        wt_treat_mean = np.average(df[df[treat_col] == 1][cov], weights=df[df[treat_col] == 1][weight_col])
        wt_ctrl_mean = np.average(df[df[treat_col] == 0][cov], weights=df[df[treat_col] == 0][weight_col])
        wt_smd = (wt_treat_mean - wt_ctrl_mean) / pooled_std
        
        balance_data.append({'Covariável': cov, 'Original (SMD)': abs(smd), 'Ponderado (SMD)': abs(wt_smd)})
        
    if balance_data:
        df_balance = pd.DataFrame(balance_data)
        
        plt.figure(figsize=(8, len(covariates)*0.6 + 2))
        plt.plot(df_balance['Original (SMD)'], df_balance['Covariável'], 'bo', label='Original (Enviesada)')
        plt.plot(df_balance['Ponderado (SMD)'], df_balance['Covariável'], 'ro', label='Ponderada (IPW)', markersize=8)
        
        plt.axvline(x=0.1, color='gray', linestyle='--', alpha=0.7)
        plt.title(title)
        plt.xlabel('Standardized Mean Difference (Absolute SMD)')
        plt.legend()
        plt.tight_layout()
        os.makedirs('output_tcc', exist_ok=True)
        plt.savefig(f'output_tcc/saeb_em_love_plot_{safe_fn(title.replace("Love Plot: ", ""))}.png', bbox_inches='tight')
        plt.show()

def estimate_ipw(df, treat_col, outcome_col, confounders_ps, title=""):
    \"\"\"
    Estimador WLS Ponderado com análise de balanceamento (Love Plot).
    \"\"\"
    covariates_clean = [c.replace('C(', '').replace(')', '') for c in confounders_ps]

    formula_ps = f"{treat_col} ~ {' + '.join(confounders_ps)}"
    ps_model = smf.logit(formula=formula_ps, data=df).fit(disp=False)
    df['PS'] = ps_model.predict(df)
    
    df['PS'] = np.clip(df['PS'], 0.01, 0.99)
    
    df['IPW_Weight'] = np.where(
        df[treat_col] == 1,
        1 / df['PS'],
        1 / (1 - df['PS'])
    )
    
    plot_positivity(df, 'PS', treat_col, title)
    plot_covariate_balance(df, covariates_clean, treat_col, 'IPW_Weight', title=f"Love Plot: {title}")
    
    formula_wls = f"{outcome_col} ~ {treat_col}"
    wls_model = smf.wls(formula_wls, data=df, weights=df['IPW_Weight']).fit(cov_type='HC3')
    
    print("-" * 60)
    print(f"ANÁLISE CAUSAL: Efeito de '{treat_col}' sobre '{outcome_col}'")
    print("-" * 60)
    print(f"Efeito Causal Estimado (ATE): {wls_model.params[treat_col]:.2f} pontos na proficiência.")
    print(f"P-valor: {wls_model.pvalues[treat_col]:.4f}")
    print(f"Intervalo de Confiança (95%): [{wls_model.conf_int()[0][treat_col]:.2f}, {wls_model.conf_int()[1][treat_col]:.2f}]")
    print("-" * 60)
    
    return wls_model
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Carregamento de Dados (Microdados Reais SAEB 2023 - ENSINO MÉDIO)
"""))

cells.append(nbf.v4.new_code_cell("""\
# 1. Carregar Alunos (Ensino Médio)
cols_aluno = ['ID_ESCOLA', 'ID_TURMA', 'IN_PUBLICA', 'ID_LOCALIZACAO', 'INSE_ALUNO', 'TX_RESP_Q01', 
              'TX_RESP_Q08', 'TX_RESP_Q12b', 'TX_RESP_Q17', 'TX_RESP_Q21d', 'PROFICIENCIA_MT_SAEB']

df_aluno = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ALUNO_34EM.csv', sep=';', 
                       usecols=cols_aluno, na_values=['*', '.', ' '], encoding='latin-1')

print(f"Total de alunos originais (EM): {len(df_aluno)}")

df_aluno = df_aluno[df_aluno['IN_PUBLICA'] == 1]
df_aluno = df_aluno.dropna(subset=['PROFICIENCIA_MT_SAEB', 'INSE_ALUNO'])
print(f"Alunos da Rede Pública com proficiência válida: {len(df_aluno)}")

# 2. Engenharia de Variáveis
df_aluno['Sexo_Masculino'] = (df_aluno['TX_RESP_Q01'] == 'A').astype(int)

def map_escolaridade(x):
    if x in ['A', 'B', 'C']: return 0
    elif x == 'D': return 1
    elif x == 'E': return 2
    else: return np.nan

df_aluno['Escolaridade_Mae'] = df_aluno['TX_RESP_Q08'].apply(map_escolaridade)
df_aluno['Tem_Computador'] = df_aluno['TX_RESP_Q12b'].isin(['B', 'C', 'D']).astype(int)
df_aluno['Ed_Infantil'] = df_aluno['TX_RESP_Q17'].isin(['A', 'B']).astype(int)
df_aluno['Trabalho_Adolescente'] = df_aluno['TX_RESP_Q21d'].isin(['B', 'C', 'D']).astype(int)

# 3. Carregar Escolas (Usando PC_FORMACAO_DOCENTE_MEDIO)
cols_escola = ['ID_ESCOLA', 'PC_FORMACAO_DOCENTE_MEDIO']
df_escola = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_ESCOLA.csv', sep=';', 
                        usecols=cols_escola, na_values=['*', '.', ' '], encoding='latin-1')

# 3.5 Carregar Professores (Grau Acadêmico)
cols_prof = ['ID_TURMA', 'TX_Q020']
df_prof = pd.read_csv('MICRODADOS_SAEB_2023/DADOS/TS_PROFESSOR.csv', sep=';', 
                      usecols=cols_prof, na_values=['*', '.', ' '], encoding='latin-1')
df_prof['Prof_PosGraduacao'] = df_prof['TX_Q020'].isin(['C', 'D', 'E']).astype(int)
df_prof_turma = df_prof.groupby('ID_TURMA')['Prof_PosGraduacao'].max().reset_index()

# 4. Merge
df_saeb = pd.merge(df_aluno, df_escola, on='ID_ESCOLA', how='inner')
df_saeb = pd.merge(df_saeb, df_prof_turma, on='ID_TURMA', how='inner')

# Variaveis Escolares
df_saeb['Formacao_Adequada'] = (df_saeb['PC_FORMACAO_DOCENTE_MEDIO'] >= 50).astype(int)
df_saeb['Localizacao_Urbana'] = (df_saeb['ID_LOCALIZACAO'] == 1).astype(int)

df_saeb = df_saeb.dropna(subset=['Escolaridade_Mae', 'Formacao_Adequada', 'INSE_ALUNO', 'Prof_PosGraduacao'])

print(f"Base final para as análises causais: {len(df_saeb)} alunos.")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Análise 1: Efeito da Educação Infantil no Desempenho Futuro
"""))
cells.append(nbf.v4.new_code_cell("""\
confounders_1 = ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana"]
_ = estimate_ipw(df_saeb, 'Ed_Infantil', 'PROFICIENCIA_MT_SAEB', confounders_ps=confounders_1, title="Educação Infantil")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Análise 2: Impacto do Trabalho Adolescente no Ensino Médio
"""))
cells.append(nbf.v4.new_code_cell("""\
confounders_2 = ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana", "Sexo_Masculino"]
_ = estimate_ipw(df_saeb, 'Trabalho_Adolescente', 'PROFICIENCIA_MT_SAEB', confounders_ps=confounders_2, title="Trabalho Adolescente")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Análise 3: Efeito do Acesso à Tecnologia (Exclusão Digital)
"""))
cells.append(nbf.v4.new_code_cell("""\
confounders_3 = ["INSE_ALUNO", "C(Escolaridade_Mae)", "Localizacao_Urbana"]
_ = estimate_ipw(df_saeb, 'Tem_Computador', 'PROFICIENCIA_MT_SAEB', confounders_ps=confounders_3, title="Acesso a Computador")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Análise 4: Impacto da Adequação da Formação Docente (Ensino Médio)
"""))
cells.append(nbf.v4.new_code_cell("""\
confounders_4 = ["INSE_ALUNO", "Localizacao_Urbana"]
_ = estimate_ipw(df_saeb, 'Formacao_Adequada', 'PROFICIENCIA_MT_SAEB', confounders_ps=confounders_4, title="Formação Docente Adequada")
"""))

cells.append(nbf.v4.new_markdown_cell("""\
### Análise 5: O Efeito Causal da Pós-Graduação do Professor
"""))
cells.append(nbf.v4.new_code_cell("""\
confounders_5 = ["INSE_ALUNO", "Localizacao_Urbana"]
_ = estimate_ipw(df_saeb, 'Prof_PosGraduacao', 'PROFICIENCIA_MT_SAEB', confounders_ps=confounders_5, title="Professor com Pós-Graduação")
"""))

nb['cells'] = cells

with open('Analise_Causal_SAEB_2023_Real_EM.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
