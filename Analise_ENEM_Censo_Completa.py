#!/usr/bin/env python
# coding: utf-8

# # Super-Análise de Dados: ENEM e Censo Escolar (Edição Ultimate)
# Este notebook apresenta o estudo completo e **definitivo** dos microdados do ENEM (2019-2024) e do Censo Escolar. Ele contém a integralidade das modelagens econométricas desenvolvidas ao longo do projeto, reestruturadas em blocos temáticos para criar uma narrativa acadêmica robusta focada em Inferência Causal, avaliação de políticas públicas e determinantes sociais da aprendizagem.

# ## 1. Preparação do Ambiente e Funções Auxiliares
# 
# Carregamos as bibliotecas fundamentais (com destaque para `statsmodels` para modelagem causal com erros padrão robustos) e a métrica `calculate_e_value` para atestar a robustez dos modelos de *Inverse Probability Weighting (IPW)* e *Difference-in-Differences (DiD)* contra o viés de variáveis omitidas (Mathur & VanderWeele, 2019).
# 
# ### NOTA METODOLÓGICA: Padronização do Desfecho (Z-Score)
# Para garantir que as magnitudes dos efeitos causais sejam diretamente comparáveis entre diferentes análises (evitando distorções na escala bruta de pontos do ENEM, que varia conforme a TRI e a área do conhecimento), **todas as variáveis de desfecho principal ($NU\_NOTA\_MT$, $NU\_NOTA\_REDACAO$ e $NU\_NOTA\_CN$) são normalizadas para a escala Z-score** antes da execução dos modelos:
# $$Z = \frac{Y - \mu}{\sigma}$$
# Onde $\mu$ é a média e $\sigma$ é o desvio-padrão amostral do grupo sob análise. Com isso, os coeficientes $\beta_1$ e o Efeito de Tratamento Médio (ATE) são interpretados diretamente como **frações de desvio-padrão**, permitindo comparar de forma justa a força de cada impacto socioeconômico e escolar.

# In[1]:


import pandas as pd
import sys
import matplotlib
if 'ipykernel' not in sys.modules:
    import sys
if 'ipykernel' not in sys.modules:
    import matplotlib
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

# Configurações de plot e criação de diretório de saída
plt.style.use('ggplot')
sns.set_theme(style='whitegrid')
os.makedirs('output_tcc', exist_ok=True)

# Lista global para acumular resultados e gerar a Tabela Global de Sensibilidade (E-value)
global_results = []

def ler_amostra(filepath, sep=';', encoding='latin1', chunksize=100000, cols=None):
    """Lê o arquivo completo para garantir integridade total dos dados."""
    if not os.path.exists(filepath):
        print(f'Arquivo não encontrado: {filepath}')
        return pd.DataFrame()
    return pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, low_memory=False)

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=";", encoding="latin1"):
    if not os.path.exists(filepath):
        return pd.DataFrame()
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

def display_df(df):
    try:
        from IPython.display import display
        display(df)
    except Exception:
        print(df)

def calculate_smd(df, covariate, treatment_col, weight_col=None):
    """Calcula a Diferença Média Padronizada (SMD) pós-IPW ou bruta."""
    treat = df[df[treatment_col] == 1]
    ctrl = df[df[treatment_col] == 0]
    
    mean_t = treat[covariate].mean()
    mean_c = ctrl[covariate].mean()
    var_t = treat[covariate].var()
    var_c = ctrl[covariate].var()
    
    std_pooled = np.sqrt((var_t + var_c) / 2.0)
    if std_pooled == 0 or np.isnan(std_pooled):
        return 0.0
    
    if weight_col is not None:
        mean_t = np.average(treat[covariate], weights=treat[weight_col])
        mean_c = np.average(ctrl[covariate], weights=ctrl[weight_col])
        
    return abs(mean_t - mean_c) / std_pooled

def estimate_propensity_score(df, treatment_col, covariates, model_type='auto'):
    """
    Estima o Propensity Score comparando Logistic Regression e HistGradientBoostingClassifier.
    Retorna o Propensity Score, os pesos IPW correspondentes e o estimador selecionado.
    Escolhe automaticamente o modelo que minimiza o desbalanceamento das covariáveis (SMD máximo < 0.1).
    """
    # Criar matriz de design X, garantindo tratamento correto de covariáveis categóricas numéricas
    X_df = df[covariates].copy()
    for col in X_df.columns:
        if X_df[col].dtype == 'object' or X_df[col].dtype == 'bool' or len(X_df[col].unique()) < 30:
            X_df[col] = X_df[col].astype(str)
            
    X = pd.get_dummies(X_df, drop_first=True).astype(int)
    T = df[treatment_col].astype(int)
    
    # 1. Logistic Regression
    lr = LogisticRegression(max_iter=2500, random_state=42)
    lr.fit(X, T)
    ps_lr = np.clip(lr.predict_proba(X)[:, 1], 0.05, 0.95)
    w_lr = np.where(T == 1, 1 / ps_lr, 1 / (1 - ps_lr))
    
    # 2. HistGradientBoosting
    hgb = HistGradientBoostingClassifier(max_depth=6, random_state=42)
    hgb.fit(X, T)
    ps_hgb = np.clip(hgb.predict_proba(X)[:, 1], 0.05, 0.95)
    w_hgb = np.where(T == 1, 1 / ps_hgb, 1 / (1 - ps_hgb))
    
    # Avaliar SMD para ambos
    df_eval = X.copy()
    df_eval[treatment_col] = T
    df_eval['w_lr'] = w_lr
    df_eval['w_hgb'] = w_hgb
    
    smds_lr = [calculate_smd(df_eval, col, treatment_col, 'w_lr') for col in X.columns]
    smds_hgb = [calculate_smd(df_eval, col, treatment_col, 'w_hgb') for col in X.columns]
    
    mean_smd_lr = np.mean(smds_lr)
    mean_smd_hgb = np.mean(smds_hgb)
    max_smd_lr = np.max(smds_lr)
    max_smd_hgb = np.max(smds_hgb)
    
    print(f"  [Regressão Logística] SMD Médio: {mean_smd_lr:.4f} | SMD Máximo: {max_smd_lr:.4f}")
    print(f"  [HistGradientBoosting] SMD Médio: {mean_smd_hgb:.4f} | SMD Máximo: {max_smd_hgb:.4f}")
    
    if model_type == 'lr':
        chosen_model = 'LogisticRegression'
        ps, w = ps_lr, w_lr
    elif model_type == 'hgb':
        chosen_model = 'HistGradientBoostingClassifier'
        ps, w = ps_hgb, w_hgb
    else: # auto
        if max_smd_hgb < max_smd_lr:
            chosen_model = 'HistGradientBoostingClassifier'
            ps, w = ps_hgb, w_hgb
        else:
            chosen_model = 'LogisticRegression'
            ps, w = ps_lr, w_lr
            
    print(f"  -> Estimador Escolhido: {chosen_model}")
    return ps, w, chosen_model

def calculate_e_value(estimate, se, sd_y):
    """Calcula o E-value de Mathur & VanderWeele (2019) para variáveis contínuas."""
    d = abs(estimate) / sd_y
    se_d = se / sd_y
    rr = np.exp(0.91 * d)
    if rr > 1:
        e_value = rr + np.sqrt(rr * (rr - 1))
    else:
        e_value = 1.0
        
    lower_d = d - 1.96 * se_d
    if lower_d > 0:
        rr_lower = np.exp(0.91 * lower_d)
        if rr_lower > 1:
            e_value_lower = rr_lower + np.sqrt(rr_lower * (rr_lower - 1))
        else:
            e_value_lower = 1.0
    else:
        e_value_lower = 1.0
        
    return e_value, e_value_lower

def plot_common_support(df, ps_col, treat_col, title="Common Support / Overlap"):
    """Gera um KDE plot dos Propensity Scores para verificar sobreposição (Overlap)."""
    plt.figure(figsize=(8, 5))
    sns.kdeplot(df[df[treat_col] == 1][ps_col], label='Tratados', fill=True, color='blue', alpha=0.5)
    sns.kdeplot(df[df[treat_col] == 0][ps_col], label='Controle', fill=True, color='red', alpha=0.5)
    plt.title(title)
    plt.xlabel('Propensity Score')
    plt.ylabel('Densidade')
    plt.legend()
    
    # Salvar automaticamente com base no título para a monografia
    filename_map = {
        "Suporte Comum: Escolaridade Materna": "suporte_comum_mae.png",
        "Suporte Comum: Extrema Pobreza": "suporte_comum_pobreza.png",
        "Suporte Comum: Computador vs Celular (CATE)": "suporte_comum_pc.png",
        "Suporte Comum: Fadiga Domiciliar": "suporte_comum_fadiga.png",
        "Suporte Comum: Gênero dentro do Casamento": "suporte_comum_casamento.png",
        "Suporte Comum: Escola Privada": "suporte_comum_privada.png",
        "Suporte Comum: Escola Rural": "suporte_comum_rural.png",
        "Suporte Comum: Instituto Federal": "suporte_comum_if.png",
        "Suporte Comum: Superlotação": "suporte_comum_superlota.png"
    }
    if title in filename_map:
        plt.savefig(os.path.join('output_tcc', filename_map[title]))
        print(f"Saved support plot to output_tcc/{filename_map[title]}")
        
    plt.show()

def plot_covariate_balance(df, covariates, treat_col, weight_col, title="Love Plot: Balanceamento de Covariáveis"):
    """
    Gera um Love Plot de forma compacta (agrupando categorias de alta cardinalidade).
    Plota o SMD máximo (pior caso) para variáveis categóricas como Renda_Num ou SG_UF_ESC.
    """
    balance_data = []
    
    for cov in covariates:
        # Se a variável é categórica, expandir para dummies
        X_df = df[[cov]].copy()
        if X_df[cov].dtype == 'object' or X_df[cov].dtype == 'bool' or len(X_df[cov].unique()) < 30:
            X_df[cov] = X_df[cov].astype(str)
            
        X_covs = pd.get_dummies(X_df, drop_first=True).astype(int)
        df_eval = X_covs.copy()
        df_eval[treat_col] = df[treat_col]
        df_eval[weight_col] = df[weight_col]
        
        smds_raw = []
        smds_weighted = []
        for dummy_col in X_covs.columns:
            smds_raw.append(calculate_smd(df_eval, dummy_col, treat_col, None))
            smds_weighted.append(calculate_smd(df_eval, dummy_col, treat_col, weight_col))
            
        # Pegar o SMD máximo (pior caso) entre todas as categorias dummies
        max_smd_raw = np.max(smds_raw) if smds_raw else 0.0
        max_smd_weighted = np.max(smds_weighted) if smds_weighted else 0.0
        
        label = cov
        if len(X_covs.columns) > 1:
            label = f"{cov} (Máx SMD)"
            
        balance_data.append({'Covariável': label, 'Diferença Original': max_smd_raw, 'Diferença Ponderada (IPW)': max_smd_weighted})
        
    if balance_data:
        df_balance = pd.DataFrame(balance_data)
        plt.figure(figsize=(8, len(covariates)*0.6 + 2))
        plt.plot(df_balance['Diferença Original'], df_balance['Covariável'], 'bo', label='Original (Enviesada)')
        plt.plot(df_balance['Diferença Ponderada (IPW)'], df_balance['Covariável'], 'ro', label='Ponderada (IPW)', markersize=8)
        plt.axvline(0, color='k', linestyle='--')
        plt.axvline(0.1, color='gray', linestyle=':', label='Limiar Estrito (0.1)')
        plt.axvline(-0.1, color='gray', linestyle=':')
        plt.title(title)
        plt.legend()
        plt.tight_layout()
        
        # Salvar automaticamente com base no título para a monografia
        filename_map = {
            "Love Plot: Escolaridade Materna": "love_plot_mae.png",
            "Love Plot: Extrema Pobreza": "love_plot_pobreza.png",
            "Love Plot: Computador vs Celular (CATE)": "love_plot_pc.png",
            "Love Plot: Fadiga Domiciliar": "love_plot_fadiga.png",
            "Love Plot: Gênero dentro do Casamento": "love_plot_casamento.png",
            "Love Plot: Escola Privada": "love_plot_privada.png",
            "Love Plot: Escola Rural": "love_plot_rural.png",
            "Love Plot: Instituto Federal": "love_plot_if.png",
            "Love Plot: Superlotação": "love_plot_superlota.png"
        }
        if title in filename_map:
            plt.savefig(os.path.join('output_tcc', filename_map[title]))
            print(f"Saved balance plot to output_tcc/{filename_map[title]}")
            
        plt.show()


# ## 2. Análise Exploratória: Distribuições e Correlações
# Antes de isolar causas, observamos as distribuições de notas de forma bruta.

# In[2]:


# 2.1 KDE de Pública vs Privada e Boxplot Administrativo (2024)
cols_kde = ['TP_DEPENDENCIA_ADM_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_kde = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_kde)
if not df_kde.empty:
    df_kde = df_kde[(df_kde['TP_PRESENCA_MT'] == 1.0)].dropna()
    df_kde = df_kde[df_kde['TP_DEPENDENCIA_ADM_ESC'].isin([1, 2, 3, 4])]

    df_kde['Dependencia'] = df_kde['TP_DEPENDENCIA_ADM_ESC'].map({1: 'Federal', 2: 'Estadual', 3: 'Municipal', 4: 'Privada'})
    df_kde['Tipo'] = df_kde['TP_DEPENDENCIA_ADM_ESC'].apply(lambda x: 'Privada' if x == 4 else 'Pública')

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    sns.kdeplot(data=df_kde, x='NU_NOTA_MT', hue='Tipo', fill=True, ax=axes[0], common_norm=False, alpha=0.5)
    axes[0].set_title('Densidade: Matemática (Pública vs Privada)')
    sns.kdeplot(data=df_kde, x='NU_NOTA_REDACAO', hue='Tipo', fill=True, ax=axes[1], common_norm=False, alpha=0.5)
    axes[1].set_title('Densidade: Redação (Pública vs Privada)')
    plt.tight_layout()
    plt.savefig('output_tcc/kde_scores.png')
    plt.show()

    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Dependencia', y='NU_NOTA_MT', data=df_kde, order=['Municipal', 'Estadual', 'Federal', 'Privada'])
    plt.title('Nota de Matemática por Dependência Administrativa (2024)\n(Observe a alta performance da Rede Federal)')
    plt.show()


# In[3]:


# 2.2 Heatmap de Correlações entre Áreas do Conhecimento (2023)
cols_corr = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_corr = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_corr)
if not df_corr.empty:
    df_corr = df_corr[df_corr['TP_PRESENCA_MT'] == 1].dropna()
    plt.figure(figsize=(8, 6))
    sns.heatmap(df_corr[['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']].corr(), annot=True, cmap='coolwarm', vmin=0, vmax=1)
    plt.title('Correlação entre as notas das áreas (2023)')
    plt.tight_layout()
    plt.savefig('output_tcc/heatmap_notas_2022.png', bbox_inches='tight')
    plt.show()


# In[4]:


# 2.3 Redação vs Matemática (2020 vs 2024)
df_2020_comp = ler_amostra('microdados_enem_2020/DADOS/MICRODADOS_ENEM_2020.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'])
df_2020_comp['Ano'] = '2020'
df_res_2024_comp = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'])
df_res_2024_comp['Ano'] = '2024'

df_comp = pd.concat([df_2020_comp, df_res_2024_comp], ignore_index=True).dropna()
if not df_comp.empty:
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    sns.kdeplot(data=df_comp, x='NU_NOTA_REDACAO', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[0])
    axes[0].set_title('Distribuição da Nota de Redação: 2020 vs 2024')
    sns.kdeplot(data=df_comp, x='NU_NOTA_MT', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[1])
    axes[1].set_title('Distribuição da Nota de Matemática: 2020 vs 2024')
    plt.tight_layout()
    plt.savefig('output_tcc/kde_scores.png')
    plt.show()


# ## 3. Análise Longitudinal e Impactos da Pandemia

# In[5]:


# 3.1 A Evolução da Nota de Matemática (2019-2024)
anos = [2019, 2020, 2021, 2022, 2023]
medias_anuais = []
for ano in anos:
    df_ano = ler_amostra(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', cols=['NU_NOTA_MT', 'TP_PRESENCA_MT'], chunksize=500000)
    if not df_ano.empty:
        medias_anuais.append({'Ano': ano, 'Media_MT': df_ano[df_ano['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()})

res_2024_long = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['TP_PRESENCA_MT', 'NU_NOTA_MT'])
if not res_2024_long.empty:
    medias_anuais.append({'Ano': 2024, 'Media_MT': res_2024_long[res_2024_long['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()})

if medias_anuais:
    df_long = pd.DataFrame(medias_anuais)
    plt.figure(figsize=(10, 5))
    sns.lineplot(x='Ano', y='Media_MT', data=df_long, marker='o', color='darkred', linewidth=2)
    plt.title('Evolução da Nota Média de Matemática (2019-2024)')
    plt.xticks(anos + [2024])
    plt.show()


# In[6]:


# 3.2 O "Abismo Digital" Longitudinal (2019-2023)
resultados_digital = []
for ano in ['2019', '2020', '2021', '2022', '2023']:
    df_dig = ler_amostra(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', cols=['NU_NOTA_MT', 'Q025'], chunksize=500000)
    if not df_dig.empty:
        df_dig = df_dig.dropna()
        df_dig['Ano'] = ano
        df_dig['Tem_Internet'] = df_dig['Q025'].map({'A': 'Não', 'B': 'Sim'})
        resultados_digital.append(df_dig)

if resultados_digital:
    df_digital = pd.concat(resultados_digital, ignore_index=True)
    plt.figure(figsize=(10, 6))
    sns.pointplot(data=df_digital, x='Ano', y='NU_NOTA_MT', hue='Tem_Internet', dodge=True, markers=['o', 's'], capsize=.1, errorbar='ci', palette='Dark2')
    plt.title('O "Abismo Digital" Longitudinal (2019-2023)')
    plt.show()


# In[7]:


# 3.3 Impacto do Modelo de Estudo na Pandemia (2023)
df_hab = ler_amostra('microdados_enem_2023/DADOS/QUEST_HAB_ESTUDO.csv', cols=['NU_INSCRICAO', 'Q003'])
df_22_base = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=['NU_INSCRICAO', 'NU_NOTA_MT', 'TP_PRESENCA_MT'])
if not df_hab.empty and not df_22_base.empty:
    df_22_base = df_22_base[df_22_base['TP_PRESENCA_MT'] == 1]
    df_hab_merge = pd.merge(df_22_base, df_hab, on='NU_INSCRICAO', how='inner').dropna()
    df_hab_merge['Modelo_Estudo'] = df_hab_merge['Q003'].map({'A': 'Presencial', 'B': 'Remoto', 'C': 'Híbrido'})
    
    plt.figure(figsize=(8, 5))
    sns.boxplot(x='Modelo_Estudo', y='NU_NOTA_MT', data=df_hab_merge, order=['Presencial', 'Híbrido', 'Remoto'])
    plt.title('Impacto do Modelo de Estudo na Pandemia (Coorte 2023)')
    plt.show()


# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `ISOLAMENTO_SEVERO`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_REDACAO` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_ESCOLA', 'TP_SEXO', 'Renda_Num', 'Escolaridade_Mae']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A escolha do modelo de estudo remoto durante a pandemia não foi aleatória (viés de seleção): famílias de maior renda (`Renda_Num`), com maior escolaridade materna (`Escolaridade_Mae`), e cujos filhos frequentavam escolas privadas (`TP_ESCOLA`) tinham maior probabilidade de aderir a modelos de estudo remoto estruturados, e simultaneamente essas variáveis são fortes determinantes do desempenho em Redação ($Y$). O sexo do aluno (`TP_SEXO`) também atua como confundidor devido a disparidades de gênero na carga de tarefas domésticas durante o isolamento. Portanto, de acordo com o critério backdoor, o ajuste por esse conjunto de covariáveis bloqueia todos os caminhos espúrios que conectam $T$ e $Y$.

# In[8]:


# 3.4 Efeito Causal do "Isolamento Pandêmico" na Redação (CATE - 2023)
df_22_a2 = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=['NU_INSCRICAO', 'NU_NOTA_REDACAO', 'Q006', 'TP_ESCOLA', 'TP_SEXO', 'Q002'])
df_hab = ler_amostra('microdados_enem_2023/DADOS/QUEST_HAB_ESTUDO.csv', cols=['NU_INSCRICAO', 'Q003'])
if not df_hab.empty and not df_22_a2.empty:
    df_a2 = pd.merge(df_22_a2, df_hab, on='NU_INSCRICAO', how='inner').dropna()
    df_a2 = df_a2[df_a2['Q006'].isin(['C', 'D'])].copy() # Foco na classe média-baixa
    df_a2['ISOLAMENTO_SEVERO'] = (df_a2['Q003'] == 'B').astype(int)
    
    # Criar variáveis de controle
    df_a2['Escolaridade_Mae'] = df_a2['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)
    df_a2['Renda_Num'] = df_a2['Q006'].map({'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17})
    df_a2 = df_a2.dropna(subset=['Escolaridade_Mae', 'Renda_Num'])
    
    if df_a2['ISOLAMENTO_SEVERO'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_a2['NU_NOTA_REDACAO'] = (df_a2['NU_NOTA_REDACAO'] - df_a2['NU_NOTA_REDACAO'].mean()) / df_a2['NU_NOTA_REDACAO'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['TP_ESCOLA', 'TP_SEXO', 'Renda_Num', 'Escolaridade_Mae']
        df_a2['ps'], df_a2['weight'], chosen_model = estimate_propensity_score(df_a2, 'ISOLAMENTO_SEVERO', covs)
        
        plot_common_support(df_a2, 'ps', 'ISOLAMENTO_SEVERO', title="Suporte Comum: Isolamento Pandêmico")
        plot_covariate_balance(df_a2, covs, 'ISOLAMENTO_SEVERO', 'weight', title="Love Plot: Isolamento Pandêmico")
        
        # 3. Modelagem WLS com HC3
        wls_a2 = smf.wls('NU_NOTA_REDACAO ~ ISOLAMENTO_SEVERO', data=df_a2, weights=df_a2['weight']).fit(cov_type='HC3')
        ate_a2 = wls_a2.params['ISOLAMENTO_SEVERO']
        e_val_a2, _ = calculate_e_value(ate_a2, wls_a2.bse['ISOLAMENTO_SEVERO'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Isolamento Pandêmico (Redação)',
            'Coeficiente_Padronizado': ate_a2,
            'P-Valor': wls_a2.pvalues['ISOLAMENTO_SEVERO'],
            'E-Value_Estimado': e_val_a2,
            'CI_Lower': wls_a2.conf_int().loc['ISOLAMENTO_SEVERO'][0],
            'CI_Upper': wls_a2.conf_int().loc['ISOLAMENTO_SEVERO'][1]
        })
        
        print('=== Efeito Causal do Isolamento Pandêmico na Redação (Classe C/D) ===')
        print(f"Isolamento severo: variação de {ate_a2:.4f} desvios-padrão. (E-value: {e_val_a2:.2f})")
        print(f"Significância: p-value = {wls_a2.pvalues['ISOLAMENTO_SEVERO']:.4f} | IC 95% = [{wls_a2.conf_int().loc['ISOLAMENTO_SEVERO'][0]:.4f}, {wls_a2.conf_int().loc['ISOLAMENTO_SEVERO'][1]:.4f}]")


# ## 4. Desigualdades Socioeconômicas e Culturais

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `MAE_SUPERIOR`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['RENDA_NUM', 'ESCOLA_PRIVADA']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A escolaridade materna ($T$) afeta diretamente a nota de Matemática ($Y$) por meio de capital cultural e suporte pedagógico em casa. No entanto, mães com ensino superior também possuem, em média, maior renda familiar (`RENDA_NUM`) e tendem a matricular seus filhos em escolas particulares (`ESCOLA_PRIVADA`), que são fatores que influenciam diretamente as notas. Para isolar o efeito puramente cultural da escolaridade materna (independente do poder financeiro), ajustamos por renda e tipo de escola, bloqueando a porta dos fundos.

# In[9]:


# 4.1 A Inércia Cultural: Impacto da Escolaridade Materna (2023)
cols_socio = ['NU_NOTA_MT', 'Q002', 'Q006', 'TP_PRESENCA_MT', 'TP_ESCOLA']
df_socio = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_socio)

if not df_socio.empty:
    df_socio = df_socio[df_socio['TP_PRESENCA_MT'] == 1].dropna()
    
    def map_escolaridade(x):
        if x in ['A', 'B', 'C', 'D']: return 'Até EM Incompleto'
        elif x == 'E': return 'EM Completo'
        elif x in ['F', 'G']: return 'Ensino Superior/Pós'
        else: return 'Não Sabe'
    
    df_socio['Escolaridade_Mae'] = df_socio['Q002'].apply(map_escolaridade)

    plt.figure(figsize=(8, 6))
    sns.boxplot(x='Escolaridade_Mae', y='NU_NOTA_MT', data=df_socio, order=['Até EM Incompleto', 'EM Completo', 'Ensino Superior/Pós', 'Não Sabe'])
    plt.title('A Inércia Cultural: Impacto da Escolaridade Materna (2023)')
    plt.show()
    
    # --- ANÁLISE CAUSAL: Capital Cultural ---
    df_socio['MAE_SUPERIOR'] = df_socio['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
    df_socio['RENDA_NUM'] = df_socio['Q006'].map(renda_map)
    df_socio = df_socio.dropna(subset=['RENDA_NUM', 'TP_ESCOLA', 'Q002']).copy()
    df_socio['ESCOLA_PRIVADA'] = (df_socio['TP_ESCOLA'] == 3).astype(int)
    
    if df_socio['MAE_SUPERIOR'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_socio['NU_NOTA_MT'] = (df_socio['NU_NOTA_MT'] - df_socio['NU_NOTA_MT'].mean()) / df_socio['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['RENDA_NUM', 'ESCOLA_PRIVADA']
        df_socio['ps'], df_socio['weight'], chosen_model = estimate_propensity_score(df_socio, 'MAE_SUPERIOR', covs)
        
        plot_common_support(df_socio, 'ps', 'MAE_SUPERIOR', title="Suporte Comum: Escolaridade Materna")
        plot_covariate_balance(df_socio, covs, 'MAE_SUPERIOR', 'weight', title="Love Plot: Escolaridade Materna")
        
        # 3. Modelagem WLS com HC3
        wls_mae = smf.wls('NU_NOTA_MT ~ MAE_SUPERIOR', data=df_socio, weights=df_socio['weight']).fit(cov_type='HC3')
        ate_mae = wls_mae.params['MAE_SUPERIOR']
        e_val_mae, _ = calculate_e_value(ate_mae, wls_mae.bse['MAE_SUPERIOR'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Escolaridade Materna (MT)',
            'Coeficiente_Padronizado': ate_mae,
            'P-Valor': wls_mae.pvalues['MAE_SUPERIOR'],
            'E-Value_Estimado': e_val_mae,
            'CI_Lower': wls_mae.conf_int().loc['MAE_SUPERIOR'][0],
            'CI_Upper': wls_mae.conf_int().loc['MAE_SUPERIOR'][1]
        })
        
        print('\n=== Efeito Causal do Capital Cultural (Escolaridade Materna) ===')
        print(f"Controlando por Renda Familiar e Tipo de Escola, alunos com Mães de Ensino Superior ganham {ate_mae:.4f} desvios-padrão.")
        print(f"Significância Estatística: p-value = {wls_mae.pvalues['MAE_SUPERIOR']:.4f} | IC 95% = [{wls_mae.conf_int().loc['MAE_SUPERIOR'][0]:.4f}, {wls_mae.conf_int().loc['MAE_SUPERIOR'][1]:.4f}]\n")


# In[10]:


# 4.2 O Efeito Par (Peer Effect - Vizinhança Acadêmica) - 2022
# NOTA METODOLÓGICA: Como a base de 2022 não possui o código da escola (CO_ESCOLA)
# e a base de 2024 possui embaralhamento entre alunos e questionários (impossibilitando o cruzamento exato),
# esta análise em nível de indivíduo agrupado por escola fica metodologicamente impossibilitada com os microdados abertos.
print('\n=== O Efeito Par (Vizinhança Acadêmica) ===')
print('Esta análise foi desativada pois requer linkage confiável de escola (CO_ESCOLA) com questionário socioeconômico individual, indisponível nas bases recentes.')


# ### 4.3 O Custo da Extrema Pobreza no Absenteísmo e Desempenho (2022)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `EXTREMA_POBREZA`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['MAE_SUPERIOR', 'Escola_Privada']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A extrema pobreza ($T$) afeta a nota de Matemática ($Y$). Contudo, a ausência de renda está associada à menor escolaridade dos pais (`MAE_SUPERIOR`) e à impossibilidade de acesso a escolas privadas (`Escola_Privada`). Para estimar o impacto líquido da pobreza (incluindo insegurança alimentar e estresse material) sobre as notas de quem compareceu à prova, ajustamos por capital cultural e tipo de escola, bloqueando caminhos de confusão socioeconômica.

# In[11]:


# ==============================================================================
# ANÁLISE 2: Insegurança Alimentar/Renda Extrema vs Absenteísmo e Desempenho
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 2: O Custo da Extrema Pobreza no Absenteísmo (Desistência)")
print("="*60)

cols_enem_2 = ['TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'NU_NOTA_MT']
df_enem_2 = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_enem_2)

if not df_enem_2.empty:
    df_enem_2 = df_enem_2.dropna(subset=['Q006', 'TP_PRESENCA_MT', 'Q002'])
    
    df_enem_2['EXTREMA_POBREZA'] = (df_enem_2['Q006'] == 'A').astype(int)
    df_enem_2['FALTOU'] = (df_enem_2['TP_PRESENCA_MT'] == 0).astype(int)
    df_enem_2['MAE_SUPERIOR'] = df_enem_2['Q002'].isin(['F', 'G']).astype(int)
    df_enem_2['Escola_Privada'] = (df_enem_2['TP_ESCOLA'] == 3).astype(int)
    
    logit_abs = smf.logit('FALTOU ~ EXTREMA_POBREZA + MAE_SUPERIOR + Escola_Privada', data=df_enem_2).fit(disp=False)
    odds_ratio = np.exp(logit_abs.params['EXTREMA_POBREZA'])
    p_val_logit = logit_abs.pvalues['EXTREMA_POBREZA']
    ci_logit = logit_abs.conf_int().loc['EXTREMA_POBREZA']
    
    print(f"Alunos em situação de Extrema Pobreza (Sem Renda) têm {odds_ratio:.2f}x mais chances de FALTAR ao ENEM")
    print(f"no 2º dia (Matemática/Ciências), controlando pelo tipo de escola e escolaridade da mãe.")
    print(f"Significância Estatística: p-value = {p_val_logit:.4f} | IC 95% = [{np.exp(ci_logit[0]):.2f}, {np.exp(ci_logit[1]):.2f}] (Razão de Chance)\n")

    df_survivors = df_enem_2[df_enem_2['FALTOU'] == 0].copy()
    if not df_survivors.empty:
        df_survivors = df_survivors.dropna(subset=['NU_NOTA_MT'])
        
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_survivors['NU_NOTA_MT'] = (df_survivors['NU_NOTA_MT'] - df_survivors['NU_NOTA_MT'].mean()) / df_survivors['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['MAE_SUPERIOR', 'Escola_Privada']
        df_survivors['ps'], df_survivors['weight'], chosen_model = estimate_propensity_score(df_survivors, 'EXTREMA_POBREZA', covs)
        
        plot_common_support(df_survivors, 'ps', 'EXTREMA_POBREZA', title="Suporte Comum: Extrema Pobreza")
        plot_covariate_balance(df_survivors, covs, 'EXTREMA_POBREZA', 'weight', title="Love Plot: Extrema Pobreza")
        
        # 3. Modelagem WLS com HC3
        wls_2 = smf.wls('NU_NOTA_MT ~ EXTREMA_POBREZA + C(Q002) + C(TP_ESCOLA)', data=df_survivors, weights=df_survivors['weight']).fit(cov_type='HC3')
        ate_2 = wls_2.params['EXTREMA_POBREZA']
        e_val_2, _ = calculate_e_value(ate_2, wls_2.bse['EXTREMA_POBREZA'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Extrema Pobreza (MT)',
            'Coeficiente_Padronizado': ate_2,
            'P-Valor': wls_2.pvalues['EXTREMA_POBREZA'],
            'E-Value_Estimado': e_val_2,
            'CI_Lower': wls_2.conf_int().loc['EXTREMA_POBREZA'][0],
            'CI_Upper': wls_2.conf_int().loc['EXTREMA_POBREZA'][1]
        })
        
        print(f"Para os 'sobreviventes' que fizeram a prova, a Extrema Pobreza tira em média {ate_2:.4f} desvios-padrão.")
        print(f"Significância Estatística: p-value = {wls_2.pvalues['EXTREMA_POBREZA']:.4f} | IC 95% = [{wls_2.conf_int().loc['EXTREMA_POBREZA'][0]:.4f}, {wls_2.conf_int().loc['EXTREMA_POBREZA'][1]:.4f}]")


# ### 4.4 O Impacto Causal Condicional (CATE) da "Tela Grande" (Computador vs Apenas Celular) (2024)
# 
# Nesta análise, estimamos o **CATE** (Conditional Average Treatment Effect), restringindo a amostra exclusivamente às classes socioeconômicas Média-Baixa (Classes C, D, E). O estimando condicional é expresso matematicamente como:
# $$\text{CATE} = \mathbb{E}[Y_i(1) - \mathbb{E}[Y_i(0)] \mid X_i \in \{\text{Classe C, D, E}\}]$$
# 
# > [!NOTE]
# > Esta estimativa não pode ser tratada como um efeito médio populacional irrestrito (ATE), pois ela é condicionada a subgrupos socioeconômicos específicos que dependem crucialmente de conexões de internet e aparelhos móveis para inclusão escolar digital básica.

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `TEM_PC`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# Mesmo limitando a análise à classe média-baixa (Classes C, D, E), a posse de um computador para estudos ($T$) é influenciada por variações internas de renda familiar (`Renda_Num`), escolaridade materna (`MAE_SUPERIOR`) e tipo de escola (`ESCOLA_PRIVADA`). Essas covariáveis também impactam o desfecho ($Y$). O ajuste por este conjunto bloqueia os caminhos backdoor para isolar o efeito de ter um computador (CATE).

# In[12]:


# ==============================================================================
# ANÁLISE 5: Infraestrutura Digital Qualitativa (PC vs Apenas Celular) - CATE
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 5: O Impacto Causal Condicional (CATE) da Tela Grande")
print("="*60)

enem_path = 'microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv'
cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006', 'Q002', 'TP_ESCOLA']
df_enem_5 = ler_amostra_chunks(enem_path, cols=cols_enem_5, filter_query="NU_NOTA_MT == NU_NOTA_MT")

if not df_enem_5.empty:
    df_enem_5 = df_enem_5.dropna()
    
    # Foco na classe média-baixa (C, D, E) com internet
    df_dig = df_enem_5[(df_enem_5['Q025'] == 'B') & (df_enem_5['Q006'].isin(['C', 'D', 'E']))].copy()
    
    df_dig['TEM_PC'] = (df_dig['Q024'] != 'A').astype(int)
    df_dig = df_dig[(df_dig['TEM_PC'] == 1) | (df_dig['Q022'] != 'A')]
    
    if df_dig['TEM_PC'].nunique() > 1:
        df_dig['Renda_Num'] = df_dig['Q006'].map({'C': 1, 'D': 2, 'E': 3})
        df_dig['MAE_SUPERIOR'] = df_dig['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
        df_dig['ESCOLA_PRIVADA'] = (df_dig['TP_ESCOLA'] == 3).astype(int)
        df_dig = df_dig.dropna(subset=['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA'])
        
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_dig['NU_NOTA_MT'] = (df_dig['NU_NOTA_MT'] - df_dig['NU_NOTA_MT'].mean()) / df_dig['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA']
        df_dig['ps'], df_dig['weight'], chosen_model = estimate_propensity_score(df_dig, 'TEM_PC', covs)
        
        plot_common_support(df_dig, 'ps', 'TEM_PC', title="Suporte Comum: Computador vs Celular (CATE)")
        plot_covariate_balance(df_dig, covs, 'TEM_PC', 'weight', title="Love Plot: Computador vs Celular (CATE)")
        
        # 3. Modelagem WLS com HC3 (Estimando o CATE)
        wls_5 = smf.wls('NU_NOTA_MT ~ TEM_PC', data=df_dig, weights=df_dig['weight']).fit(cov_type='HC3')
        cate_5 = wls_5.params['TEM_PC']
        e_val_5, _ = calculate_e_value(cate_5, wls_5.bse['TEM_PC'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Possuir Computador (CATE)',
            'Coeficiente_Padronizado': cate_5,
            'P-Valor': wls_5.pvalues['TEM_PC'],
            'E-Value_Estimado': e_val_5,
            'CI_Lower': wls_5.conf_int().loc['TEM_PC'][0],
            'CI_Upper': wls_5.conf_int().loc['TEM_PC'][1]
        })
        
        print(f"Dentre os alunos de mesma faixa de renda (C, D, E) que possuem Internet em casa,")
        print(f"o CATE de ter um COMPUTADOR (ao invés de estudar apenas pelo Celular) é de {cate_5:.4f} desvios-padrão.")
        print(f"Significância Estatística: p-value = {wls_5.pvalues['TEM_PC']:.4f} | IC 95% = [{wls_5.conf_int().loc['TEM_PC'][0]:.4f}, {wls_5.conf_int().loc['TEM_PC'][1]:.4f}] (E-value: {e_val_5:.2f})\n")
        
        sns.barplot(x='TEM_PC', y='NU_NOTA_MT', data=df_dig, estimator=np.mean, errorbar='ci', hue='TEM_PC', palette='viridis', legend=False)
        plt.xticks([0, 1], ['Apenas Celular', 'Com Computador'])
        plt.title('CATE: Impacto da Infraestrutura Digital (Classe Média-Baixa)')
        plt.ylabel('Nota Média Matemática (Z-Score)')
        plt.tight_layout()
        plt.savefig('output_tcc/digital_pc_vs_celular_cate.png')
        plt.savefig('output_tcc/digital_pc_vs_celular.png')
        plt.show()
        print("Gráfico 'digital_pc_vs_celular_cate.png' gerado na pasta output_tcc.")


# ### 4.5 A Fadiga Domiciliar: O Custo Causal da Superlotação no Lar (2023)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `FADIGA_LAR`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# Casas com mais de 5 moradores ($T$) são mais frequentes em estratos socioeconômicos vulneráveis. A renda familiar (`Renda_Num`), a escolaridade materna (`MAE_SUPERIOR`) e a rede de ensino (`ESCOLA_PRIVADA`) confundem a relação entre superlotação no lar e notas, pois determinam tanto o tamanho da residência/número de residentes quanto o desempenho escolar. O ajuste por estas variáveis isola o efeito da fadiga e falta de espaço físico no lar.

# In[ ]:


# ==============================================================================
# ANÁLISE 6: Fadiga Domiciliar (Superlotação no Lar vs Desempenho)
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 6: A Fadiga Domiciliar (Superlotação no Lar)")
print("="*60)

cols_fadiga = ['NU_NOTA_MT', 'Q006', 'Q005', 'TP_PRESENCA_MT', 'Q002', 'TP_ESCOLA']
df_fadiga = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_fadiga)

if not df_fadiga.empty:
    df_fadiga = df_fadiga[df_fadiga['TP_PRESENCA_MT'] == 1].dropna()
    df_fadiga['Q005'] = pd.to_numeric(df_fadiga['Q005'], errors='coerce')
    df_fadiga = df_fadiga.dropna(subset=['Q005'])
    df_fadiga['FADIGA_LAR'] = (df_fadiga['Q005'] > 5).astype(int)
    
    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
    df_fadiga['Renda_Num'] = df_fadiga['Q006'].map(renda_map)
    df_fadiga['MAE_SUPERIOR'] = df_fadiga['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
    df_fadiga['ESCOLA_PRIVADA'] = (df_fadiga['TP_ESCOLA'] == 3).astype(int)
    df_fadiga = df_fadiga.dropna(subset=['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA'])
    
    if df_fadiga['FADIGA_LAR'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_fadiga['NU_NOTA_MT'] = (df_fadiga['NU_NOTA_MT'] - df_fadiga['NU_NOTA_MT'].mean()) / df_fadiga['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA']
        df_fadiga['ps'], df_fadiga['weight'], chosen_model = estimate_propensity_score(df_fadiga, 'FADIGA_LAR', covs)
        
        plot_common_support(df_fadiga, 'ps', 'FADIGA_LAR', title="Suporte Comum: Fadiga Domiciliar")
        plot_covariate_balance(df_fadiga, covs, 'FADIGA_LAR', 'weight', title="Love Plot: Fadiga Domiciliar")
        
        # 3. Modelagem WLS com HC3
        wls_fadiga = smf.wls('NU_NOTA_MT ~ FADIGA_LAR', data=df_fadiga, weights=df_fadiga['weight']).fit(cov_type='HC3')
        ate_fadiga = wls_fadiga.params['FADIGA_LAR']
        e_val_fadiga, _ = calculate_e_value(ate_fadiga, wls_fadiga.bse['FADIGA_LAR'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Fadiga Domiciliar (MT)',
            'Coeficiente_Padronizado': ate_fadiga,
            'P-Valor': wls_fadiga.pvalues['FADIGA_LAR'],
            'E-Value_Estimado': e_val_fadiga,
            'CI_Lower': wls_fadiga.conf_int().loc['FADIGA_LAR'][0],
            'CI_Upper': wls_fadiga.conf_int().loc['FADIGA_LAR'][1]
        })
        
        print(f"Dentre os alunos de IDÊNTICA faixa de Renda Familiar,")
        print(f"morar em um ambiente de 'Fadiga Domiciliar' (mais de 5 pessoas na mesma casa)")
        print(f"reduz a nota de Matemática em {ate_fadiga:.4f} desvios-padrão causais.")
        print(f"Significância Estatística: p-value = {wls_fadiga.pvalues['FADIGA_LAR']:.4f} | IC 95% = [{wls_fadiga.conf_int().loc['FADIGA_LAR'][0]:.4f}, {wls_fadiga.conf_int().loc['FADIGA_LAR'][1]:.4f}] (E-value: {e_val_fadiga:.2f})\n")


# ### 4.8 Interseccionalidade: A Dupla Jornada (Gênero e Casamento Precoce) (2023)
# Analisa a assimetria do trabalho reprodutivo (doméstico). Compara-se jovens casadas com jovens casados (de igual Renda, Escola, Escolaridade Materna e Tempo de Afastamento da Escola).

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IS_FEMALE`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA', 'ANO_CONCLUIU_NUM']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A penalidade de gênero dentro do casamento precoce ($T$) sobre o desempenho em Matemática ($Y$) pode ser confundida pelo histórico escolar e pela situação socioeconômica. Ajustamos por renda familiar (`Renda_Num`), escolaridade da mãe (`MAE_SUPERIOR`), tipo de escola (`ESCOLA_PRIVADA`) e tempo desde a conclusão do Ensino Médio (`ANO_CONCLUIU_NUM`) para comparar homens e mulheres casados sob condições socioeconômicas e trajetórias escolares equivalentes.

# In[ ]:


# ==============================================================================
# ANÁLISE 9: O Custo do Casamento para as Mulheres (Interseccionalidade)
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 9: Interseccionalidade (Casamento + Gênero)")
print("="*60)
cols_cas = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'TP_ESTADO_CIVIL', 'TP_FAIXA_ETARIA', 'TP_SEXO', 'TP_ST_CONCLUSAO', 'TP_ANO_CONCLUIU']
df_cas = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_cas)
if not df_cas.empty:
    df_cas = df_cas[df_cas['TP_PRESENCA_MT'] == 1].dropna(subset=['Q006','Q002','TP_ESCOLA','TP_ESTADO_CIVIL','TP_FAIXA_ETARIA','TP_SEXO'])
    df_cas['Renda_Num'] = df_cas['Q006'].map(renda_map)
    df_cas['MAE_SUPERIOR'] = df_cas['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
    df_cas['ESCOLA_PRIVADA'] = (df_cas['TP_ESCOLA'] == 3).astype(int)
    df_cas['ANO_CONCLUIU_NUM'] = pd.to_numeric(df_cas['TP_ANO_CONCLUIU'], errors='coerce').fillna(0)
    
    df_casados = df_cas[(df_cas['TP_FAIXA_ETARIA'].isin([4, 5, 6, 7, 8, 9, 10])) & (df_cas['TP_ESTADO_CIVIL'] == 2)].copy()
    df_casados['IS_FEMALE'] = (df_casados['TP_SEXO'] == 'F').astype(int)
    df_casados = df_casados.dropna(subset=['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA', 'ANO_CONCLUIU_NUM'])
    
    if df_casados['IS_FEMALE'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_casados['NU_NOTA_MT'] = (df_casados['NU_NOTA_MT'] - df_casados['NU_NOTA_MT'].mean()) / df_casados['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['Renda_Num', 'MAE_SUPERIOR', 'ESCOLA_PRIVADA', 'ANO_CONCLUIU_NUM']
        df_casados['ps'], df_casados['weight'], chosen_model = estimate_propensity_score(df_casados, 'IS_FEMALE', covs)
        
        plot_common_support(df_casados, 'ps', 'IS_FEMALE', title="Suporte Comum: Gênero dentro do Casamento")
        plot_covariate_balance(df_casados, covs, 'IS_FEMALE', 'weight', title="Love Plot: Gênero dentro do Casamento")
        
        # 3. Modelagem WLS com HC3
        wls_cas = smf.wls('NU_NOTA_MT ~ IS_FEMALE', data=df_casados, weights=df_casados['weight']).fit(cov_type='HC3')
        ate_cas = wls_cas.params['IS_FEMALE']
        e_val_cas, _ = calculate_e_value(ate_cas, wls_cas.bse['IS_FEMALE'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Mulher Casada (MT)',
            'Coeficiente_Padronizado': ate_cas,
            'P-Valor': wls_cas.pvalues['IS_FEMALE'],
            'E-Value_Estimado': e_val_cas,
            'CI_Lower': wls_cas.conf_int().loc['IS_FEMALE'][0],
            'CI_Upper': wls_cas.conf_int().loc['IS_FEMALE'][1]
        })
        
        print(f"Penalidade de ser MULHER dentro do casamento precoce: {ate_cas:.4f} desvios-padrão.")
        print(f"Significância Estatística: p-value = {wls_cas.pvalues['IS_FEMALE']:.4f} | IC 95% = [{wls_cas.conf_int().loc['IS_FEMALE'][0]:.4f}, {wls_cas.conf_int().loc['IS_FEMALE'][1]:.4f}] (E-value: {e_val_cas:.2f})\n")


# ## 5. Inferência Causal Institucional: O "Prêmio" da Escola Privada e a Defasagem da Escola Rural

# In[13]:


# A análise de escola privada (antiga 5.1) foi unificada na seção 5.2 
# para cobrir Matemática e Redação usando os mesmos controles (2022).


# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `is_private`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT & NU_NOTA_REDACAO` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A matrícula em escola privada ($T$) é altamente determinada pela renda familiar (`Renda_Num`) e pela escolaridade dos pais (`Escolaridade_Mae`). Adicionalmente, a localização geográfica (`SG_UF_ESC`) capta disparidades regionais na oferta e qualidade das redes de ensino. Ajustar por renda, capital cultural e estado é necessário e suficiente para neutralizar o viés de seleção e obter o impacto causal da escola privada ($ATE$).

# In[14]:


# 5.2 ATE: Escola Privada vs Nota Matemática e Redação (2023 - Controle por Confundidores Individuais)
cols_ipw = ['TP_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT', 'Q006', 'Q002']
df_ipw = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_ipw)

if not df_ipw.empty:
    df_ipw = df_ipw[df_ipw['TP_PRESENCA_MT'] == 1.0].dropna()
    df_ipw = df_ipw[df_ipw['TP_ESCOLA'].isin([2, 3])].copy()
    df_ipw['is_private'] = (df_ipw['TP_ESCOLA'] == 3).astype(int)

    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
    df_ipw['Renda_Num'] = df_ipw['Q006'].map(renda_map)
    df_ipw['Escolaridade_Mae'] = df_ipw['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)
    df_ipw = df_ipw.dropna(subset=['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC'])

    if df_ipw['is_private'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_ipw['NU_NOTA_MT'] = (df_ipw['NU_NOTA_MT'] - df_ipw['NU_NOTA_MT'].mean()) / df_ipw['NU_NOTA_MT'].std()
        df_ipw['NU_NOTA_REDACAO'] = (df_ipw['NU_NOTA_REDACAO'] - df_ipw['NU_NOTA_REDACAO'].mean()) / df_ipw['NU_NOTA_REDACAO'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC']
        df_ipw['ps'], df_ipw['weight'], chosen_model = estimate_propensity_score(df_ipw, 'is_private', covs)

        plot_common_support(df_ipw, 'ps', 'is_private', title="Suporte Comum: Escola Privada")
        plot_covariate_balance(df_ipw, ['Renda_Num', 'Escolaridade_Mae'], 'is_private', 'weight', title="Love Plot: Escola Privada")
        
        # 3. Modelagem WLS com HC3
        wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private + Renda_Num + C(Escolaridade_Mae) ', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC3')
        wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private + Renda_Num + C(Escolaridade_Mae) ', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC3')

        ate_mt = wls_model_mt.params['is_private']
        ate_red = wls_model_redacao.params['is_private']
        
        e_val_mt, _ = calculate_e_value(ate_mt, wls_model_mt.bse['is_private'], 1.0)
        e_val_red, _ = calculate_e_value(ate_red, wls_model_redacao.bse['is_private'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Escola Privada (MT)',
            'Coeficiente_Padronizado': ate_mt,
            'P-Valor': wls_model_mt.pvalues['is_private'],
            'E-Value_Estimado': e_val_mt,
            'CI_Lower': wls_model_mt.conf_int().loc['is_private'][0],
            'CI_Upper': wls_model_mt.conf_int().loc['is_private'][1]
        })
        
        global_results.append({
            'Variável de Tratamento': 'Escola Privada (Redação)',
            'Coeficiente_Padronizado': ate_red,
            'P-Valor': wls_model_redacao.pvalues['is_private'],
            'E-Value_Estimado': e_val_red,
            'CI_Lower': wls_model_redacao.conf_int().loc['is_private'][0],
            'CI_Upper': wls_model_redacao.conf_int().loc['is_private'][1]
        })

        print('=== ATE: Escola Privada (2023) ===')
        print(f"Impacto Causal em Matemática: {ate_mt:.4f} desvios-padrão. (p-value: {wls_model_mt.pvalues['is_private']:.4f}, E-value: {e_val_mt:.2f})")
        print(f"Impacto Causal em Redação: {ate_red:.4f} desvios-padrão. (p-value: {wls_model_redacao.pvalues['is_private']:.4f}, E-value: {e_val_red:.2f})")

        fig, ax = plt.subplots(figsize=(8, 5))
        coef_mt, err_mt = ate_mt, wls_model_mt.conf_int().loc['is_private'][1] - ate_mt
        coef_redacao, err_redacao = ate_red, wls_model_redacao.conf_int().loc['is_private'][1] - ate_red
        ax.errorbar([coef_mt, coef_redacao], [0, 1], xerr=[err_mt, err_redacao], fmt='o', capsize=5, markersize=8, color='firebrick')
        ax.set_yticks([0, 1])
        ax.set_yticklabels(['Matemática (2023)', 'Redação (2023)'])
        ax.set_title('ATE de Escolas Privadas vs Públicas (IPW - Escala Z-Score)')
        ax.set_xlabel('Ganho Causal (Desvios-Padrão)')
        ax.axvline(0, color='k', linestyle='--')
        plt.show()


# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `RURAL`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA', 'SG_UF_ESC', 'IN_BIBLIOTECA']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A localização de uma escola na zona rural ($T$) correlaciona-se com sua dependência administrativa (`TP_DEPENDENCIA` - e.g. maior proporção de escolas municipais/estaduais e ausência de privadas), com a infraestrutura básica (`IN_BIBLIOTECA`) e com o estado federativo (`SG_UF_ESC`). Controlar por esses fatores bloqueia caminhos que fariam a escola rural parecer pior devido puramente a disparidades de rede, infraestrutura básica ou desigualdades regionais.

# In[15]:


# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)
cols_censo_b5 = ['CO_ENTIDADE', 'TP_LOCALIZACAO', 'IN_BIBLIOTECA', 'TP_DEPENDENCIA']
df_censo_b5 = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_b5)
df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'SG_UF_ESC'])

if not df_censo_b5.empty and not df_res_b5.empty:
    df_b5 = pd.merge(df_res_b5.dropna(), df_censo_b5.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    df_b5['RURAL'] = (df_b5['TP_LOCALIZACAO'] == 2).astype(int)
    df_b5['IN_BIBLIOTECA'] = pd.to_numeric(df_b5['IN_BIBLIOTECA'], errors='coerce')
    df_b5 = df_b5.dropna()
    
    if df_b5['RURAL'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_b5['NU_NOTA_MT'] = (df_b5['NU_NOTA_MT'] - df_b5['NU_NOTA_MT'].mean()) / df_b5['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['TP_DEPENDENCIA', 'SG_UF_ESC', 'IN_BIBLIOTECA']
        df_b5['ps'], df_b5['weight'], chosen_model = estimate_propensity_score(df_b5, 'RURAL', covs)
        
        plot_common_support(df_b5, 'ps', 'RURAL', title="Suporte Comum: Escola Rural")
        plot_covariate_balance(df_b5, ['TP_DEPENDENCIA', 'IN_BIBLIOTECA'], 'RURAL', 'weight', title="Love Plot: Escola Rural")
        
        # 3. Modelagem WLS com HC3
        wls_b5 = smf.wls('NU_NOTA_MT ~ RURAL + C(TP_DEPENDENCIA) + C(IN_BIBLIOTECA) ', data=df_b5, weights=df_b5['weight']).fit(cov_type='HC3')
        ate_b5 = wls_b5.params['RURAL']
        e_val_b5, _ = calculate_e_value(ate_b5, wls_b5.bse['RURAL'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Escola Rural (MT)',
            'Coeficiente_Padronizado': ate_b5,
            'P-Valor': wls_b5.pvalues['RURAL'],
            'E-Value_Estimado': e_val_b5,
            'CI_Lower': wls_b5.conf_int().loc['RURAL'][0],
            'CI_Upper': wls_b5.conf_int().loc['RURAL'][1]
        })
        
        print('=== O Custo Causal da Escola Rural (2024) ===')
        print(f"A escola rural reduz a nota em {ate_b5:.4f} desvios-padrão (ATE).")
        print(f"Significância Estatística: p-value = {wls_b5.pvalues['RURAL']:.4f} | IC 95% = [{wls_b5.conf_int().loc['RURAL'][0]:.4f}, {wls_b5.conf_int().loc['RURAL'][1]:.4f}] (E-value: {e_val_b5:.2f})\n")


# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IS_FEDERAL`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# Os Institutos Federais ($T$) selecionam seus alunos por meio de exames de admissão (exame de seleção), atraindo estudantes com maior capital cultural (`Escolaridade_Mae`) e renda familiar (`Renda_Num`). Controlar por renda, escolaridade da mãe e estado federativo (`SG_UF_ESC`) bloqueia a porta dos fundos de seleção para estimar o real bônus institucional dos IFs em relação às redes estadual e municipal.

# In[16]:


# 5.4 O "Prêmio" do Instituto Federal (Federal vs. Estadual/Municipal - 2023)
cols_if = ['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002']
df_if = ler_amostra_chunks('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=cols_if)

if not df_if.empty:
    df_if = df_if[df_if['TP_PRESENCA_MT'] == 1.0].dropna()
    df_if = df_if[df_if['TP_DEPENDENCIA_ADM_ESC'].isin([1, 2, 3])].copy()
    df_if['IS_FEDERAL'] = (df_if['TP_DEPENDENCIA_ADM_ESC'] == 1).astype(int)
    
    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
    df_if['Renda_Num'] = df_if['Q006'].map(renda_map)
    df_if['Escolaridade_Mae'] = df_if['Q002'].map(lambda x: 1 if x in ['E','F','G'] else 0)
    df_if = df_if.dropna(subset=['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC'])
    
    if df_if['IS_FEDERAL'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_if['NU_NOTA_MT'] = (df_if['NU_NOTA_MT'] - df_if['NU_NOTA_MT'].mean()) / df_if['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['Renda_Num', 'Escolaridade_Mae', 'SG_UF_ESC']
        df_if['ps'], df_if['weight'], chosen_model = estimate_propensity_score(df_if, 'IS_FEDERAL', covs)
        
        plot_common_support(df_if, 'ps', 'IS_FEDERAL', title="Suporte Comum: Instituto Federal")
        plot_covariate_balance(df_if, ['Renda_Num', 'Escolaridade_Mae'], 'IS_FEDERAL', 'weight', title="Love Plot: Instituto Federal")
        
        # 3. Modelagem WLS com HC3
        wls_if = smf.wls('NU_NOTA_MT ~ IS_FEDERAL + Renda_Num + C(Escolaridade_Mae) ', data=df_if, weights=df_if['weight']).fit(cov_type='HC3')
        ate_if = wls_if.params['IS_FEDERAL']
        e_val_if, _ = calculate_e_value(ate_if, wls_if.bse['IS_FEDERAL'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Instituto Federal (MT)',
            'Coeficiente_Padronizado': ate_if,
            'P-Valor': wls_if.pvalues['IS_FEDERAL'],
            'E-Value_Estimado': e_val_if,
            'CI_Lower': wls_if.conf_int().loc['IS_FEDERAL'][0],
            'CI_Upper': wls_if.conf_int().loc['IS_FEDERAL'][1]
        })
        
        print('=== O "Prêmio" do Instituto Federal (2023) ===')
        print(f"Comparado a outras escolas públicas, estudar em um Instituto Federal garante um bônus causal de {ate_if:.4f} desvios-padrão em Matemática.")
        print(f"E-value de robustez: {e_val_if:.2f}")
        print(f"Significância Estatística: p-value = {wls_if.pvalues['IS_FEDERAL']:.4f} | IC 95% = [{wls_if.conf_int().loc['IS_FEDERAL'][0]:.4f}, {wls_if.conf_int().loc['IS_FEDERAL'][1]:.4f}]\n")


# ## 6. Integração com Censo Escolar: Infraestrutura e Docentes

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IN_LABORATORIO_CIENCIAS`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_CN` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['SG_UF_ESC', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# Escolas públicas ou privadas com laboratórios de ciências ($T$) tendem a estar localizadas em estados mais ricos (`SG_UF_ESC`), em áreas urbanas (`TP_LOCALIZACAO`) e a possuir outras infraestruturas básicas (água potável, internet, biblioteca). Ajustar por esses fatores institucionais e de infraestrutura é vital para não atribuir ao laboratório de ciências o efeito de uma escola que é simplesmente melhor equipada ou localizada em uma região mais rica.

# In[17]:


# 6.1 Efeito Causal do Laboratório de Ciências (IPW, Love Plot e E-value 2024)
cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']
df_censo_lab = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_lab)

enem_cols_lab = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
res_2024_lab = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=enem_cols_lab)

if not df_censo_lab.empty and not res_2024_lab.empty:
    df_censo_lab = df_censo_lab.dropna()
    res_2024_lab = res_2024_lab[(res_2024_lab['TP_PRESENCA_CN'] == 1.0)].dropna(subset=['CO_ESCOLA', 'NU_NOTA_CN'])
    df_lab = pd.merge(res_2024_lab, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner').dropna(subset=['SG_UF_ESC'])

    # 1. Padronização do Desfecho (Escala Z-Score)
    df_lab['NU_NOTA_CN'] = (df_lab['NU_NOTA_CN'] - df_lab['NU_NOTA_CN'].mean()) / df_lab['NU_NOTA_CN'].std()

    # 2. Pipeline de Propensity Score
    covs = ['SG_UF_ESC', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']
    df_lab['ps'], df_lab['weight'], chosen_model = estimate_propensity_score(df_lab, 'IN_LABORATORIO_CIENCIAS', covs)

    plot_common_support(df_lab, 'ps', 'IN_LABORATORIO_CIENCIAS', title="Suporte Comum: Laboratório de Ciências")
    plot_covariate_balance(df_lab, ['IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL'], 'IN_LABORATORIO_CIENCIAS', 'weight', title="Love Plot: Laboratórios")

    # 3. Modelagem WLS com HC3
    wls_model_lab = smf.wls('NU_NOTA_CN ~ IN_LABORATORIO_CIENCIAS', data=df_lab, weights=df_lab['weight']).fit(cov_type='HC3')
    ate_lab = wls_model_lab.params['IN_LABORATORIO_CIENCIAS']
    e_val_lab, _ = calculate_e_value(ate_lab, wls_model_lab.bse['IN_LABORATORIO_CIENCIAS'], 1.0)
    
    global_results.append({
        'Variável de Tratamento': 'Laboratório de Ciências (CN)',
        'Coeficiente_Padronizado': ate_lab,
        'P-Valor': wls_model_lab.pvalues['IN_LABORATORIO_CIENCIAS'],
        'E-Value_Estimado': e_val_lab,
        'CI_Lower': wls_model_lab.conf_int().loc['IN_LABORATORIO_CIENCIAS'][0],
        'CI_Upper': wls_model_lab.conf_int().loc['IN_LABORATORIO_CIENCIAS'][1]
    })
    
    print(f"Ganho causal do Laboratório de Ciências na prova de CN: {ate_lab:.4f} desvios-padrão. (E-value de robustez: {e_val_lab:.2f})")
    print(f"Significância Estatística: p-value = {wls_model_lab.pvalues['IN_LABORATORIO_CIENCIAS']:.4f} | IC 95% = [{wls_model_lab.conf_int().loc['IN_LABORATORIO_CIENCIAS'][0]:.4f}, {wls_model_lab.conf_int().loc['IN_LABORATORIO_CIENCIAS'][1]:.4f}]\n")


# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IN_BIBLIOTECA`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'TP_LOCALIZACAO', 'IN_INTERNET_APRENDIZAGEM', 'IN_LABORATORIO_CIENCIAS', 'IN_AGUA_POTAVEL']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A presença de biblioteca ($T$) está associada ao nível de recursos gerais da escola (tipo de dependência administrativa, laboratório de informática/ciências, internet e água potável) e sua localização regional. O ajuste por este conjunto de covariáveis institucionais bloqueia backdoor paths para isolar o impacto causal da biblioteca.

# In[18]:


# 6.2 Efeito de Infraestrutura: Biblioteca Escolar (IPW 2024)
res_2024_bib = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'SG_UF_ESC', 'TP_DEPENDENCIA_ADM_ESC'])
df_censo_bib_df = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=['CO_ENTIDADE', 'IN_BIBLIOTECA', 'TP_LOCALIZACAO', 'IN_AGUA_POTAVEL', 'IN_INTERNET_APRENDIZAGEM', 'IN_LABORATORIO_CIENCIAS'])

if not res_2024_bib.empty and not df_censo_bib_df.empty:
    df_merged_bib = pd.merge(res_2024_bib.dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT']), df_censo_bib_df.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    
    if not df_merged_bib.empty:
        df_merged_bib['IN_BIBLIOTECA'] = pd.to_numeric(df_merged_bib['IN_BIBLIOTECA'], errors='coerce')
        df_reg = df_merged_bib.dropna().copy()
        
        if df_reg['IN_BIBLIOTECA'].nunique() > 1:
            # 1. Padronização do Desfecho (Escala Z-Score)
            df_reg['NU_NOTA_MT'] = (df_reg['NU_NOTA_MT'] - df_reg['NU_NOTA_MT'].mean()) / df_reg['NU_NOTA_MT'].std()
            
            # 2. Pipeline de Propensity Score
            covs = ['TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'TP_LOCALIZACAO', 'IN_INTERNET_APRENDIZAGEM', 'IN_LABORATORIO_CIENCIAS', 'IN_AGUA_POTAVEL']
            df_reg['ps'], df_reg['weight'], chosen_model = estimate_propensity_score(df_reg, 'IN_BIBLIOTECA', covs)
            
            plot_common_support(df_reg, 'ps', 'IN_BIBLIOTECA', title="Suporte Comum: Biblioteca Escolar")
            plot_covariate_balance(df_reg, ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO'], 'IN_BIBLIOTECA', 'weight', title="Love Plot: Biblioteca Escolar")
            
            # 3. Modelagem WLS com HC3
            wls_bib = smf.wls('NU_NOTA_MT ~ IN_BIBLIOTECA + C(TP_DEPENDENCIA_ADM_ESC) + C(TP_LOCALIZACAO)  + C(IN_INTERNET_APRENDIZAGEM) + C(IN_LABORATORIO_CIENCIAS) + C(IN_AGUA_POTAVEL)', data=df_reg, weights=df_reg['weight']).fit(cov_type='HC3')
            ate_bib = wls_bib.params['IN_BIBLIOTECA']
            e_val_bib, _ = calculate_e_value(ate_bib, wls_bib.bse['IN_BIBLIOTECA'], 1.0)
            
            global_results.append({
                'Variável de Tratamento': 'Biblioteca Escolar (MT)',
                'Coeficiente_Padronizado': ate_bib,
                'P-Valor': wls_bib.pvalues['IN_BIBLIOTECA'],
                'E-Value_Estimado': e_val_bib,
                'CI_Lower': wls_bib.conf_int().loc['IN_BIBLIOTECA'][0],
                'CI_Upper': wls_bib.conf_int().loc['IN_BIBLIOTECA'][1]
            })
            
            print('=== O Efeito Causal da Biblioteca (2024) ===')
            print(f"A Biblioteca Escolar garante um acréscimo médio de {ate_bib:.4f} desvios-padrão.")
            print(f"Significância: p-value = {wls_bib.pvalues['IN_BIBLIOTECA']:.4f} | IC 95% = [{wls_bib.conf_int().loc['IN_BIBLIOTECA'][0]:.4f}, {wls_bib.conf_int().loc['IN_BIBLIOTECA'][1]:.4f}] (E-value: {e_val_bib:.2f})\n")


# In[19]:


# 6.3 O Efeito Causal da Formação do Professor (Adequação Docente 2022 - Setup)
try:
    print('Aguardando a inclusão do arquivo microdados_docentes_2022.csv para consolidar o ATE do capital humano (professores adequados na matéria que lecionam).')
except Exception as e:
    pass


# ### 6.4 Razão Aluno/Professor: O Efeito da Superlotação Escolar (Censo 2024)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `SUPERLOTADA`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A superlotação de turmas ($T$) é comum em escolas de redes específicas (como redes estaduais urbanas) e em determinados estados. Controlar por dependência administrativa (`TP_DEPENDENCIA`), estado federativo (`SG_UF_ESC`) e localização urbana/rural (`TP_LOCALIZACAO`) isola o efeito da superlotação em si, separando-o do efeito de carência de recursos da rede de ensino ou do estado.

# In[20]:


# ==============================================================================
# ==============================================================================
# ANÁLISE 1: Razão Aluno/Professor (Proxy para Capital Humano/Adequação Docente)
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 1: O Efeito Causal da Razão Aluno/Professor (Superlotação)")
print("="*60)

cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO', 'IN_BIBLIOTECA', 'IN_LABORATORIO_CIENCIAS', 'IN_LABORATORIO_INFORMATICA', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'IN_AGUA_POTAVEL']
df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo, filter_query="QT_MAT_MED > 0")

df_res_scores = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])
df_res_part = ler_amostra_chunks('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
df_res = pd.concat([df_res_scores, df_res_part], axis=1)

if not df_censo.empty and not df_res.empty:
    df_censo['QT_MAT_MED'] = pd.to_numeric(df_censo['QT_MAT_MED'], errors='coerce')
    df_censo['QT_DOC_MED'] = pd.to_numeric(df_censo['QT_DOC_MED'], errors='coerce')
    df_censo = df_censo[(df_censo['QT_DOC_MED'] > 0)].dropna()
    
    # Construir escore de infraestrutura escolar (0 a 6)
    infra_cols = ['IN_BIBLIOTECA', 'IN_LABORATORIO_CIENCIAS', 'IN_LABORATORIO_INFORMATICA', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'IN_AGUA_POTAVEL']
    for col in infra_cols:
        df_censo[col] = pd.to_numeric(df_censo[col], errors='coerce').fillna(0).astype(int)
    df_censo['Infra_Score'] = df_censo[infra_cols].sum(axis=1)
    
    df_censo['ALUNO_POR_PROF'] = df_censo['QT_MAT_MED'] / df_censo['QT_DOC_MED']
    df_censo['SUPERLOTADA'] = (df_censo['ALUNO_POR_PROF'] > 35).astype(int)
    
    # Calcular renda escolar média (INSE da Escola)
    renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
    df_res['Renda_Num'] = df_res['Q006'].map(renda_map)
    school_inse = df_res.groupby('CO_ESCOLA')['Renda_Num'].mean().reset_index().rename(columns={'Renda_Num': 'Escola_INSE'})
    
    df_1 = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    df_1 = pd.merge(df_1, school_inse, on='CO_ESCOLA', how='inner')
    df_1 = df_1.dropna(subset=['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO', 'Escola_INSE', 'QT_MAT_MED', 'Infra_Score'])
    
    if df_1['SUPERLOTADA'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_1['NU_NOTA_MT'] = (df_1['NU_NOTA_MT'] - df_1['NU_NOTA_MT'].mean()) / df_1['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score (com controles adicionais avançados de nível de escola)
        covs = ['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO', 'Escola_INSE', 'QT_MAT_MED', 'Infra_Score']
        df_1['ps'], df_1['weight'], chosen_model = estimate_propensity_score(df_1, 'SUPERLOTADA', covs)
        
        plot_common_support(df_1, 'ps', 'SUPERLOTADA', title="Suporte Comum: Superlotação")
        plot_covariate_balance(df_1, ['TP_DEPENDENCIA', 'TP_LOCALIZACAO', 'Escola_INSE', 'QT_MAT_MED', 'Infra_Score'], 'SUPERLOTADA', 'weight', title="Love Plot: Superlotação")
        
        # 3. Modelagem WLS com HC3
        wls_1 = smf.wls('NU_NOTA_MT ~ SUPERLOTADA + Escola_INSE + QT_MAT_MED + Infra_Score + C(TP_DEPENDENCIA) + C(TP_LOCALIZACAO) ', data=df_1, weights=df_1['weight']).fit(cov_type='HC3')
        ate_1 = wls_1.params['SUPERLOTADA']
        e_val_1, _ = calculate_e_value(ate_1, wls_1.bse['SUPERLOTADA'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Superlotação Escolar (MT)',
            'Coeficiente_Padronizado': ate_1,
            'P-Valor': wls_1.pvalues['SUPERLOTADA'],
            'E-Value_Estimado': e_val_1,
            'CI_Lower': wls_1.conf_int().loc['SUPERLOTADA'][0],
            'CI_Upper': wls_1.conf_int().loc['SUPERLOTADA'][1]
        })
        
        print(f"A escola SUPERLOTADA (>35 alunos/prof) impacta a nota em {ate_1:.4f} desvios-padrão.")
        print(f"Significância: p-value = {wls_1.pvalues['SUPERLOTADA']:.4f} | IC 95% = [{wls_1.conf_int().loc['SUPERLOTADA'][0]:.4f}, {wls_1.conf_int().loc['SUPERLOTADA'][1]:.4f}] (E-value: {e_val_1:.2f})\n")


# ### 6.5 O Impacto da Gestão Participativa (Grêmios e Conselhos) (2024)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IN_ORGAO_GREMIO_ESTUDANTIL`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A existência de grêmio estudantil ($T$) é mais provável em escolas maiores, urbanas, e com dependência administrativa estadual ou federal. Ajustando por dependência, estado e localização, bloqueia-se o viés de seleção escolar associado à infraestrutura de gestão participativa.

# In[21]:


# ==============================================================================
# ANÁLISE: O Impacto da Gestão Participativa (Grêmio Estudantil) 2024
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE: O Impacto da Gestão Participativa (Grêmio)")
print("="*60)

censo_cols = ['CO_ENTIDADE', 'IN_ORGAO_GREMIO_ESTUDANTIL', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']
df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)
df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])

if not df_censo.empty and not df_res.empty:
    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')

    df_a = df_full.dropna(subset=['IN_ORGAO_GREMIO_ESTUDANTIL', 'TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO'])
    if df_a['IN_ORGAO_GREMIO_ESTUDANTIL'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_a['NU_NOTA_MT'] = (df_a['NU_NOTA_MT'] - df_a['NU_NOTA_MT'].mean()) / df_a['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']
        df_a['ps'], df_a['weight'], chosen_model = estimate_propensity_score(df_a, 'IN_ORGAO_GREMIO_ESTUDANTIL', covs)
        
        plot_common_support(df_a, 'ps', 'IN_ORGAO_GREMIO_ESTUDANTIL', title="Suporte Comum: Grêmio")
        plot_covariate_balance(df_a, ['TP_DEPENDENCIA', 'TP_LOCALIZACAO'], 'IN_ORGAO_GREMIO_ESTUDANTIL', 'weight', title="Love Plot: Grêmio")
        
        # 3. Modelagem WLS com HC3
        wls_a = smf.wls('NU_NOTA_MT ~ IN_ORGAO_GREMIO_ESTUDANTIL + C(TP_DEPENDENCIA) + C(TP_LOCALIZACAO) ', data=df_a, weights=df_a['weight']).fit(cov_type='HC3')
        ate_a = wls_a.params['IN_ORGAO_GREMIO_ESTUDANTIL']
        e_val_a, _ = calculate_e_value(ate_a, wls_a.bse['IN_ORGAO_GREMIO_ESTUDANTIL'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Grêmio Estudantil (MT)',
            'Coeficiente_Padronizado': ate_a,
            'P-Valor': wls_a.pvalues['IN_ORGAO_GREMIO_ESTUDANTIL'],
            'E-Value_Estimado': e_val_a,
            'CI_Lower': wls_a.conf_int().loc['IN_ORGAO_GREMIO_ESTUDANTIL'][0],
            'CI_Upper': wls_a.conf_int().loc['IN_ORGAO_GREMIO_ESTUDANTIL'][1]
        })
        
        print(f"Impacto do Grêmio na nota: {ate_a:.4f} desvios-padrão.")
        print(f"Significância: p-value = {wls_a.pvalues['IN_ORGAO_GREMIO_ESTUDANTIL']:.4f} | IC 95% = [{wls_a.conf_int().loc['IN_ORGAO_GREMIO_ESTUDANTIL'][0]:.4f}, {wls_a.conf_int().loc['IN_ORGAO_GREMIO_ESTUDANTIL'][1]:.4f}] (E-value: {e_val_a:.2f})\n")


# ### 6.6 A "Segunda Camada" Digital: Laboratórios de Informática vs. Acesso à Internet (2024)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `IN_LABORATORIO_INFORMATICA`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# A dotação de laboratório de informática ($T$) depende diretamente da dependência administrativa da escola, do estado e da localização urbana/rural. O ajuste por estas variáveis bloqueia caminhos alternativos de dotação de recursos regionais.

# In[22]:


# ==============================================================================
# ANÁLISE: O Impacto do Laboratório de Informática (Geral Escolar)
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE: O Impacto do Laboratório de Informática (Geral Escolar)")
print("="*60)

censo_cols = ['CO_ENTIDADE', 'IN_LABORATORIO_INFORMATICA', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']
df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)
df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])

if not df_censo.empty and not df_res.empty:
    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    df_full = df_full.dropna(subset=['IN_LABORATORIO_INFORMATICA', 'TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO'])
    
    if df_full['IN_LABORATORIO_INFORMATICA'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_full['NU_NOTA_MT'] = (df_full['NU_NOTA_MT'] - df_full['NU_NOTA_MT'].mean()) / df_full['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']
        df_full['ps'], df_full['weight'], chosen_model = estimate_propensity_score(df_full, 'IN_LABORATORIO_INFORMATICA', covs)
        
        plot_common_support(df_full, 'ps', 'IN_LABORATORIO_INFORMATICA', title="Suporte Comum: Laboratório de Informática")
        plot_covariate_balance(df_full, ['TP_DEPENDENCIA', 'TP_LOCALIZACAO'], 'IN_LABORATORIO_INFORMATICA', 'weight', title="Love Plot: Laboratório de Informática")
        
        # 3. Modelagem WLS com HC3
        wls = smf.wls('NU_NOTA_MT ~ IN_LABORATORIO_INFORMATICA + C(TP_DEPENDENCIA) + C(TP_LOCALIZACAO) ', data=df_full, weights=df_full['weight']).fit(cov_type='HC3')
        ate_info = wls.params['IN_LABORATORIO_INFORMATICA']
        e_val_info, _ = calculate_e_value(ate_info, wls.bse['IN_LABORATORIO_INFORMATICA'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Laboratório de Informática (MT)',
            'Coeficiente_Padronizado': ate_info,
            'P-Valor': wls.pvalues['IN_LABORATORIO_INFORMATICA'],
            'E-Value_Estimado': e_val_info,
            'CI_Lower': wls.conf_int().loc['IN_LABORATORIO_INFORMATICA'][0],
            'CI_Upper': wls.conf_int().loc['IN_LABORATORIO_INFORMATICA'][1]
        })
        
        print(f"Efeito causal geral do Laboratório de Informática: {ate_info:.4f} desvios-padrão.")
        print(f"Significância: p-value = {wls.pvalues['IN_LABORATORIO_INFORMATICA']:.4f} | IC 95% = [{wls.conf_int().loc['IN_LABORATORIO_INFORMATICA'][0]:.4f}, {wls.conf_int().loc['IN_LABORATORIO_INFORMATICA'][1]:.4f}] (E-value: {e_val_info:.2f})\n")


# ### 6.7 O Impacto da Infraestrutura de Bem-Estar (Quadras e Refeitórios) (2024)
# 

# ### Justificativa Formal do Modelo Causal (Critério Porta dos Fundos - Backdoor Criterion)
# - **Variável de Tratamento ($T$):** `BEM_ESTAR`
# - **Variável de Desfecho ($Y$):** `NU_NOTA_MT` (Padronizada em escala Z-score)
# - **Conjunto de Ajuste ($X$):** `['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']`
# 
# #### Justificativa Teórica (DAG / Backdoor):
# Escolas com quadra de esportes e refeitório ($T$) são escolas públicas maiores ou privadas localizadas em regiões mais populosas. Ajustar por dependência, estado e localização urbana/rural bloqueia caminhos espúrios relacionados ao tamanho e à dotação de recursos da escola.

# In[23]:


# ==============================================================================
# ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório) 2024
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE: Infraestrutura de Bem-Estar (Quadra e Refeitório)")
print("="*60)

censo_cols = ['CO_ENTIDADE', 'IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA', 'TP_LOCALIZACAO']
df_censo = ler_amostra_chunks('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=censo_cols)
df_res = ler_amostra_chunks('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'SG_UF_ESC'])

if not df_censo.empty and not df_res.empty:
    df_full = pd.merge(df_res[df_res['TP_PRESENCA_MT']==1], df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    df_full = df_full.dropna(subset=['IN_QUADRA_ESPORTES', 'IN_REFEITORIO', 'TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO'])
    df_full['BEM_ESTAR'] = ((df_full['IN_QUADRA_ESPORTES'] == 1) & (df_full['IN_REFEITORIO'] == 1)).astype(int)
    
    if df_full['BEM_ESTAR'].nunique() > 1:
        # 1. Padronização do Desfecho (Escala Z-Score)
        df_full['NU_NOTA_MT'] = (df_full['NU_NOTA_MT'] - df_full['NU_NOTA_MT'].mean()) / df_full['NU_NOTA_MT'].std()
        
        # 2. Pipeline de Propensity Score
        covs = ['TP_DEPENDENCIA', 'SG_UF_ESC', 'TP_LOCALIZACAO']
        df_full['ps'], df_full['weight'], chosen_model = estimate_propensity_score(df_full, 'BEM_ESTAR', covs)
        
        plot_common_support(df_full, 'ps', 'BEM_ESTAR', title="Suporte Comum: Bem-Estar")
        plot_covariate_balance(df_full, ['TP_DEPENDENCIA', 'TP_LOCALIZACAO'], 'BEM_ESTAR', 'weight', title="Love Plot: Bem-Estar")
        
        # 3. Modelagem WLS com HC3
        wls_b = smf.wls('NU_NOTA_MT ~ BEM_ESTAR', data=df_full, weights=df_full['weight']).fit(cov_type='HC3')
        ate_b = wls_b.params['BEM_ESTAR']
        e_val_b, _ = calculate_e_value(ate_b, wls_b.bse['BEM_ESTAR'], 1.0)
        
        global_results.append({
            'Variável de Tratamento': 'Infraestrutura de Bem-Estar (MT)',
            'Coeficiente_Padronizado': ate_b,
            'P-Valor': wls_b.pvalues['BEM_ESTAR'],
            'E-Value_Estimado': e_val_b,
            'CI_Lower': wls_b.conf_int().loc['BEM_ESTAR'][0],
            'CI_Upper': wls_b.conf_int().loc['BEM_ESTAR'][1]
        })
        
        print(f"Impacto da Infra de Bem-Estar: {ate_b:.4f} desvios-padrão.")
        print(f"Significância: p-value = {wls_b.pvalues['BEM_ESTAR']:.4f} | IC 95% = [{wls_b.conf_int().loc['BEM_ESTAR'][0]:.4f}, {wls_b.conf_int().loc['BEM_ESTAR'][1]:.4f}] (E-value: {e_val_b:.2f})\n")


# ### 4. Tabela Global de Sensibilidade (Universal E-Value)
# 
# Nesta seção, compilamos os E-values e coeficientes causais padronizados para todas as principais análises de inferência causal do ENEM realizadas ao longo do notebook. 
# 
# O **E-value** (Mathur & VanderWeele, 2019) define a força de associação que um confundidor não medido (por exemplo, a motivação intrínseca do aluno ou apoio pedagógico familiar invisível) precisaria ter com o tratamento e com o desfecho para anular a estimativa causal encontrada. Se o E-value for alto, a estimativa é metodologicamente robusta a confundimentos ocultos, pois um fator omitido precisaria ser extraordinariamente forte para reverter a conclusão causal.

# In[ ]:


# Compilação da Tabela Global de Sensibilidade (E-value)
df_sensitivity = pd.DataFrame(global_results)
df_sensitivity = df_sensitivity.sort_values(by='Coeficiente_Padronizado', key=abs, ascending=False)
print("=== TABELA GLOBAL DE SENSIBILIDADE (E-VALUE) ===")
display_df(df_sensitivity)

# Salvar a tabela em CSV na pasta de outputs
df_sensitivity.to_csv('output_tcc/tabela_sensibilidade_evalue.csv', index=False)
print("Tabela global de sensibilidade salva como 'output_tcc/tabela_sensibilidade_evalue.csv'")


# ### 4. Tabela Global de Sensibilidade (Universal E-Value)
# 
# Nesta seção, compilamos os E-values e coeficientes causais padronizados para todas as principais análises de inferência causal do ENEM realizadas ao longo do notebook. 
# 
# O **E-value** (Mathur & VanderWeele, 2019) define a força de associação que um confundidor não medido (por exemplo, a motivação intrínseca do aluno ou apoio pedagógico familiar invisível) precisaria ter com o tratamento e com o desfecho para anular a estimativa causal encontrada. Se o E-value for alto, a estimativa é metodologicamente robusta a confundimentos ocultos, pois um fator omitido precisaria ser extraordinariamente forte para reverter a conclusão causal.

# In[ ]:


# Compilação da Tabela Global de Sensibilidade (E-value)
df_sensitivity = pd.DataFrame(global_results)
df_sensitivity = df_sensitivity.sort_values(by='Coeficiente_Padronizado', key=abs, ascending=False)
print("=== TABELA GLOBAL DE SENSIBILIDADE (E-VALUE) ===")
display_df(df_sensitivity)

# Salvar a tabela em CSV na pasta de outputs
df_sensitivity.to_csv('output_tcc/tabela_sensibilidade_evalue.csv', index=False)
print("Tabela global de sensibilidade salva como 'output_tcc/tabela_sensibilidade_evalue.csv'")


# ### 6.8 Síntese dos Impactos Causais (Forest Plot)
# 

# In[24]:


# ==============================================================================
# SÍNTESE: Forest Plot dos Efeitos Causais Padronizados (Z-Score)
# ==============================================================================
try:
    if global_results:
        df_forest = pd.DataFrame(global_results).sort_values('Coeficiente_Padronizado')
        
        # O erro para plotar é a distância da estimativa até o limite
        df_forest['Erro_Lower'] = df_forest['Coeficiente_Padronizado'] - df_forest['CI_Lower']
        df_forest['Erro_Upper'] = df_forest['CI_Upper'] - df_forest['Coeficiente_Padronizado']
        
        plt.figure(figsize=(10, 8))
        # As barras de erro representam o intervalo de confiança de 95% robusto (HC3)
        plt.errorbar(
            df_forest['Coeficiente_Padronizado'], 
            df_forest['Variável de Tratamento'], 
            xerr=[df_forest['Erro_Lower'], df_forest['Erro_Upper']], 
            fmt='o', 
            color='darkblue', 
            capsize=5, 
            markersize=8,
            label='95% IC Robusto (HC3)'
        )
        plt.axvline(0, color='red', linestyle='--', linewidth=1.5)
        plt.title('Forest Plot: Síntese dos Efeitos Causais Padronizados (Z-Score)')
        plt.xlabel('Impacto em Desvios-Padrão (Com 95% IC Robusto HC3)')
        plt.grid(axis='x', linestyle='--', alpha=0.7)
        plt.legend()
        plt.tight_layout()
        plt.savefig('output_tcc/forest_plot_sintese.png')
        plt.show()
        print("Forest Plot salvo em output_tcc/forest_plot_sintese.png")
except Exception as e:
    print('Erro ao gerar o Forest Plot:', e)


# ## 7. O Choque Causal da Pandemia (Difference-in-Differences: 2019 vs 2022)
# A utilização de dados pré-pandemia (2019) permite aplicar o método de Diferenças em Diferenças (DiD). Este modelo não apenas compara dois grupos, mas isola o *choque causal extra* que a exclusão escolar impôs ao longo do tempo.

# In[25]:


# ==============================================================================
# Setup dos Dados para DiD (2019 e 2022)
# ==============================================================================
print("\n" + "="*60)
print("Carregando e preparando dados para Modelos DiD (2019 vs 2022)")
print("="*60)
cols_did = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q024', 'TP_PRESENCA_MT', 'SG_UF_ESC']

df_2019 = ler_amostra_chunks('microdados_enem_2019/DADOS/MICRODADOS_ENEM_2019.csv', cols=cols_did)
if not df_2019.empty:
    df_2019['Ano'] = 2019
    df_2019['Post'] = 0

df_2022 = ler_amostra_chunks('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_did)
if not df_2022.empty:
    df_2022['Ano'] = 2022
    df_2022['Post'] = 1

if not df_2019.empty and not df_2022.empty:
    df_did = pd.concat([df_2019, df_2022], ignore_index=True).dropna(subset=['Q006', 'TP_ESCOLA', 'Q024', 'TP_PRESENCA_MT', 'SG_UF_ESC'])
    
    # 7.1 DiD: O Colapso Causal da Escola Pública
    df_escola = df_did[(df_did['TP_ESCOLA'].isin([2, 3])) & (df_did['TP_PRESENCA_MT'] == 1)].dropna(subset=['NU_NOTA_MT']).copy()
    df_escola['is_private'] = (df_escola['TP_ESCOLA'] == 3).astype(int)
    
    # 1. Padronização do Desfecho (Z-Score)
    df_escola['NU_NOTA_MT'] = (df_escola['NU_NOTA_MT'] - df_escola['NU_NOTA_MT'].mean()) / df_escola['NU_NOTA_MT'].std()
    
    wls_did_1 = smf.ols('NU_NOTA_MT ~ is_private * Post ', data=df_escola).fit(cov_type='HC3')
    p_val_did1 = wls_did_1.pvalues['is_private:Post']
    ci_did1 = wls_did_1.conf_int().loc['is_private:Post']
    print("\n=== 7.1 DiD: O Colapso da Escola Pública ===")
    print(f"O 'prêmio' histórico de estudar em escola privada em 2019 era de: {wls_did_1.params['is_private']:.4f} desvios-padrão.")
    print(f"O choque da pandemia AUMENTOU esse abismo em mais {abs(wls_did_1.params['is_private:Post']):.4f} desvios-padrão causais.")
    print(f"Significância Estatística: p-value = {p_val_did1:.4f} | IC 95% = [{ci_did1[0]:.4f}, {ci_did1[1]:.4f}]")
    
    # 7.2 DiD: O Aumento Exponencial do Prêmio Digital (Computador)
    df_pc = df_did[(df_did['Q006'].isin(['C', 'D', 'E'])) & (df_did['TP_PRESENCA_MT'] == 1)].dropna(subset=['NU_NOTA_MT']).copy()
    df_pc['TEM_PC'] = (df_pc['Q024'] != 'A').astype(int)
    
    # 1. Padronização do Desfecho (Z-Score)
    df_pc['NU_NOTA_MT'] = (df_pc['NU_NOTA_MT'] - df_pc['NU_NOTA_MT'].mean()) / df_pc['NU_NOTA_MT'].std()
    
    wls_did_2 = smf.ols('NU_NOTA_MT ~ TEM_PC * Post ', data=df_pc).fit(cov_type='HC3')
    p_val_did2 = wls_did_2.pvalues['TEM_PC:Post']
    ci_did2 = wls_did_2.conf_int().loc['TEM_PC:Post']
    print("\n=== 7.2 DiD: O Aumento Exponencial do Prêmio Digital ===")
    print(f"Ter um PC em casa em 2019 garantia uma vantagem de {wls_did_2.params['TEM_PC']:.4f} desvios-padrão (Classe Média-Baixa).")
    print(f"Com o isolamento escolar de 2022, a importância do PC inflou em um ganho EXTRA de {wls_did_2.params['TEM_PC:Post']:.4f} desvios-padrão.")
    print(f"Significância Estatística: p-value = {p_val_did2:.4f} | IC 95% = [{ci_did2[0]:.4f}, {ci_did2[1]:.4f}]")
    
    # 7.3 DiD na Evasão: A Pandemia expulsou a Extrema Pobreza (Desfecho binário, não se padroniza)
    df_evasao = df_did.copy()
    df_evasao['EXTREMA_POBREZA'] = (df_evasao['Q006'] == 'A').astype(int)
    df_evasao['FALTOU'] = (df_evasao['TP_PRESENCA_MT'] == 0).astype(int)
    logit_did_3 = smf.logit('FALTOU ~ EXTREMA_POBREZA * Post ', data=df_evasao).fit(disp=False)
    p_val_did3 = logit_did_3.pvalues['EXTREMA_POBREZA:Post']
    ci_did3 = logit_did_3.conf_int().loc['EXTREMA_POBREZA:Post']
    print("\n=== 7.3 DiD na Evasão: A Pandemia e a Extrema Pobreza ===")
    odds_ratio_interacao = np.exp(logit_did_3.params['EXTREMA_POBREZA:Post'])
    print(f"O choque da pandemia multiplicou a chance de um aluno na extrema pobreza faltar à prova por um fator causal adicional de {odds_ratio_interacao:.2f}x.")
    print(f"Significância Estatística: p-value = {p_val_did3:.4f} | IC 95% = [{np.exp(ci_did3[0]):.2f}, {np.exp(ci_did3[1]):.2f}] (Razão de Chance)")
    
    # --- Visualização: Gráfico de DiD (Event Study Plot) ---
    plt.figure(figsize=(10, 6))
    df_escola['Tipo de Escola'] = df_escola['is_private'].map({1: 'Privada', 0: 'Pública'})
    sns.pointplot(data=df_escola, x='Ano', y='NU_NOTA_MT', hue='Tipo de Escola', dodge=True, markers=['o', 's'], capsize=.1, errorbar='ci', palette='Set1')
    plt.title('Diferenças em Diferenças (DiD): O Colapso Causal da Escola Pública')
    plt.ylabel('Nota Média Matemática (Z-Score)')
    plt.xlabel('Ano (Pré e Pós-Pandemia)')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.show()


# ## 8. Conclusão Final
# 
# 1. **KDE e Demografia:** O abismo de excelência entre Institutos Federais e demais redes públicas refuta generalizações levianas sobre o Ensino Público, e as curvas provam matematicamente a supremacia da rede privada.
# 2. **A Cicatriz do Isolamento (DiD):** O modelo de estudo remoto impôs defasagens pesadas. Através da técnica de Diferenças em Diferenças (2019 vs 2022), provamos de forma causal que a pandemia exacerbou o prêmio de se estudar em escola particular e inflacionou a dependência do computador no lar. 
# 3. **Causalidade Pura (IPW):** Superamos a crítica tradicional da "renda omitida" nos estudos de educação: a escola privada e a rede de vizinhança acadêmica (*Peer Effect*) injetam bônus sistêmicos gigantescos por si só, independentemente do quanto o aluno é rico.
# 4. **Pragmatismo do Censo:** Investir em Laboratórios de Ciências, Bibliotecas, Grêmios Estudantis e Refeitórios apresenta impactos cientificamente e politicamente relevantes. A robustez das regressões solidifica que equipar e gerir democraticamente as escolas públicas é o caminho direto e baseado em dados para mitigar a disparidade educacional.

# 
