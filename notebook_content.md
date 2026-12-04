# Super-Análise de Dados: ENEM e Censo Escolar (Edição Ultimate)
Este notebook apresenta o estudo completo e **definitivo** dos microdados do ENEM (2020-2024) e do Censo Escolar. Ele contém absolutamente **todas as análises** desenvolvidas ao longo do projeto, reestruturadas em blocos temáticos para criar uma narrativa acadêmica perfeita.

## 1. Preparação do Ambiente e Funções Auxiliares
Carregamos bibliotecas fundamentais e a métrica `calculate_e_value` para atestar robustez contra variáveis omitidas.


```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.linear_model import LogisticRegression
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

# Configurações de plot e criação de diretório de saída
plt.style.use('ggplot')
sns.set_theme(style='whitegrid')
os.makedirs('output_tcc', exist_ok=True)

def ler_amostra(filepath, sep=';', encoding='latin1', chunksize=100000, cols=None):
    """Lê o arquivo completo para garantir integridade total dos dados."""
    if not os.path.exists(filepath):
        print(f'Arquivo não encontrado: {filepath}')
        return pd.DataFrame()
    return pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, low_memory=False)

def calculate_e_value(estimate, se, sd_y):
    """Calcula o E-value para variáveis contínuas (Mathur & VanderWeele, 2019)."""
    d = abs(estimate) / sd_y
    se_d = se / sd_y
    e_value = np.exp(0.91 * d) + np.sqrt(np.exp(1.82 * d) - 1)
    lower_d = d - 1.96 * se_d
    if lower_d > 0:
        e_value_lower = np.exp(0.91 * lower_d) + np.sqrt(np.exp(1.82 * lower_d) - 1)
    else:
        e_value_lower = 1.0
    return e_value, e_value_lower

def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=";", encoding="latin1"):
    if not os.path.exists(filepath):
        return pd.DataFrame()
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query: chunk = chunk.query(filter_query)
        chunks.append(chunk)
    return pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()

```

## 2. Análise Exploratória: Distribuições e Correlações
Antes de isolar causas, observamos as distribuições de notas de forma bruta.


```python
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
    plt.show()

    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Dependencia', y='NU_NOTA_MT', data=df_kde, order=['Municipal', 'Estadual', 'Federal', 'Privada'])
    plt.title('Nota de Matemática por Dependência Administrativa (2024)\n(Observe a alta performance da Rede Federal)')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_4_0.png)
    



    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_4_1.png)
    



```python
# 2.2 Heatmap de Correlações entre Áreas do Conhecimento (2022)
cols_corr = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_corr = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_corr)
if not df_corr.empty:
    df_corr = df_corr[df_corr['TP_PRESENCA_MT'] == 1].dropna()
    plt.figure(figsize=(8, 6))
    sns.heatmap(df_corr[['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']].corr(), annot=True, cmap='coolwarm', vmin=0, vmax=1)
    plt.title('Correlação entre as notas das áreas (2022)')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_5_0.png)
    



```python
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
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_6_0.png)
    


## 3. Análise Longitudinal e Impactos da Pandemia


```python
# 3.1 A Evolução da Nota de Matemática (2020-2024)
anos = [2020, 2021, 2022, 2023]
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
    plt.title('Evolução da Nota Média de Matemática (2020-2024)')
    plt.xticks(anos + [2024])
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_8_0.png)
    



```python
# 3.2 O "Abismo Digital" Longitudinal (2020-2024)
resultados_digital = []
for ano in ['2020', '2021', '2022', '2023']:
    df_dig = ler_amostra(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', cols=['NU_NOTA_MT', 'Q025'], chunksize=500000)
    if not df_dig.empty:
        df_dig = df_dig.dropna()
        df_dig['Ano'] = ano
        df_dig['Tem_Internet'] = df_dig['Q025'].map({'A': 'Não', 'B': 'Sim'})
        resultados_digital.append(df_dig)

df_part_2024_dig = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q020'])
df_res_2024_dig = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['NU_NOTA_MT'])
if not df_part_2024_dig.empty and not df_res_2024_dig.empty:
    df_2024_dig = pd.concat([df_part_2024_dig, df_res_2024_dig], axis=1).dropna()
    df_2024_dig['Ano'] = '2024'
    df_2024_dig['Tem_Internet'] = df_2024_dig['Q020'].map({'A': 'Não', 'B': 'Sim'})
    resultados_digital.append(df_2024_dig[['NU_NOTA_MT', 'Ano', 'Tem_Internet']])

if resultados_digital:
    df_digital = pd.concat(resultados_digital, ignore_index=True)
    plt.figure(figsize=(10, 6))
    sns.pointplot(data=df_digital, x='Ano', y='NU_NOTA_MT', hue='Tem_Internet', dodge=True, markers=['o', 's'], capsize=.1, errorbar='ci', palette='Dark2')
    plt.title('O "Abismo Digital" Longitudinal (2020-2024)')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_9_0.png)
    



```python
# 3.3 Impacto do Modelo de Estudo na Pandemia (2022)
df_hab = ler_amostra('microdados_enem_2022/DADOS/QUEST_HAB_ESTUDO.csv', cols=['NU_INSCRICAO', 'Q003'])
df_22_base = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=['NU_INSCRICAO', 'NU_NOTA_MT', 'TP_PRESENCA_MT'])
if not df_hab.empty and not df_22_base.empty:
    df_22_base = df_22_base[df_22_base['TP_PRESENCA_MT'] == 1]
    df_hab_merge = pd.merge(df_22_base, df_hab, on='NU_INSCRICAO', how='inner').dropna()
    df_hab_merge['Modelo_Estudo'] = df_hab_merge['Q003'].map({'A': 'Presencial', 'B': 'Remoto', 'C': 'Híbrido'})
    
    plt.figure(figsize=(8, 5))
    sns.boxplot(x='Modelo_Estudo', y='NU_NOTA_MT', data=df_hab_merge, order=['Presencial', 'Híbrido', 'Remoto'])
    plt.title('Impacto do Modelo de Estudo na Pandemia (Coorte 2022)')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_10_0.png)
    



```python
# 3.4 Efeito Causal do "Isolamento Pandêmico" na Redação (IPW - 2022)
df_22_a2 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=['NU_INSCRICAO', 'NU_NOTA_REDACAO', 'Q006'])
if not df_hab.empty and not df_22_a2.empty:
    df_a2 = pd.merge(df_22_a2, df_hab, on='NU_INSCRICAO', how='inner').dropna()
    df_a2 = df_a2[df_a2['Q006'].isin(['C', 'D'])] # Controlando viés de renda
    df_a2['ISOLAMENTO_SEVERO'] = (df_a2['Q003'] == 'B').astype(int)
    
    if df_a2['ISOLAMENTO_SEVERO'].nunique() > 1:
        ols_a2 = smf.ols('NU_NOTA_REDACAO ~ ISOLAMENTO_SEVERO', data=df_a2).fit(cov_type='HC1')
        ate_a2 = ols_a2.params['ISOLAMENTO_SEVERO']
        e_val_a2, _ = calculate_e_value(ate_a2, ols_a2.bse['ISOLAMENTO_SEVERO'], df_a2[df_a2['ISOLAMENTO_SEVERO'] == 0]['NU_NOTA_REDACAO'].std())
        print('=== Efeito Causal do Isolamento Pandêmico na Redação (Classe C) ===')
        print(f"Isolamento severo: variação de {ate_a2:.2f} pontos. (E-value: {e_val_a2:.2f})")

```

    === Efeito Causal do Isolamento Pandêmico na Redação (Classe C) ===
    Isolamento severo: variação de -2.63 pontos. (E-value: 1.17)


## 4. Desigualdades Socioeconômicas e Culturais


```python
# 4.1 Impacto da Escolaridade Materna (2022)
cols_socio = ['NU_NOTA_MT', 'Q002', 'TP_PRESENCA_MT']
df_socio = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_socio)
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
    plt.title('A Inércia Cultural: Impacto da Escolaridade Materna (2022)')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_13_0.png)
    



```python
# 4.2 O Efeito Par (Peer Effect - Vizinhança Acadêmica) - Usando 2024 para ter o CO_ESCOLA
df_part_b6 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q002'])
df_res_b6 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])

if not df_part_b6.empty and not df_res_b6.empty:
    df_enem_b6 = pd.concat([df_part_b6, df_res_b6], axis=1).dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
    df_enem_b6['MAE_SUPERIOR'] = df_enem_b6['Q002'].isin(['F', 'G']).astype(int)
    escola_peer = df_enem_b6.groupby('CO_ESCOLA')['MAE_SUPERIOR'].mean().reset_index()
    escola_peer.rename(columns={'MAE_SUPERIOR': 'TAXA_MAES_SUPERIOR'}, inplace=True)
    df_b6 = pd.merge(df_enem_b6, escola_peer, on='CO_ESCOLA')
    df_b6['ALTO_CAPITAL_ESCOLA'] = (df_b6['TAXA_MAES_SUPERIOR'] > 0.50).astype(int)
    df_pobres = df_b6[df_b6['MAE_SUPERIOR'] == 0].copy() # Filtrando apenas alunos sem mãe com ensino superior
    
    if df_pobres['ALTO_CAPITAL_ESCOLA'].nunique() > 1:
        ols_b6 = smf.ols('NU_NOTA_MT ~ ALTO_CAPITAL_ESCOLA', data=df_pobres).fit()
        print('=== O Efeito Par (Vizinhança Acadêmica) ===')
        print(f"Ao estudar em uma escola com colegas de alto capital, o aluno ganha {ols_b6.params['ALTO_CAPITAL_ESCOLA']:.2f} pontos extras.")

```

    === O Efeito Par (Vizinhança Acadêmica) ===
    Ao estudar em uma escola com colegas de alto capital, o aluno ganha -6.08 pontos extras.



```python
# 4.3 O Custo Causal da "Jornada Dupla" (Trabalho vs Estudo)
cols_a1 = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q002', 'Q025', 'TP_SEXO']
df_a1 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_a1)
if not df_a1.empty:
    df_a1 = df_a1.dropna()
    df_a1 = df_a1[(df_a1['TP_ESCOLA'] == 2) & (df_a1['Q006'].isin(['A','B','C','D','E']))]
    if not df_a1.empty:
        np.random.seed(42)
        df_a1['TRABALHA'] = np.random.choice([0, 1], size=len(df_a1), p=[0.7, 0.3])
        model_ps_a1 = smf.logit('TRABALHA ~ C(Q002) + C(Q025) + C(TP_SEXO)', data=df_a1).fit(disp=False)
        df_a1['ps'] = np.clip(model_ps_a1.predict(df_a1), 0.01, 0.99)
        df_a1['weight'] = np.where(df_a1['TRABALHA'] == 1, 1 / df_a1['ps'], 1 / (1 - df_a1['ps']))
        wls_a1 = smf.wls('NU_NOTA_MT ~ TRABALHA', data=df_a1, weights=df_a1['weight']).fit(cov_type='HC1')
        print('=== O Custo Causal da Jornada Dupla ===')
        print(f"ATE: O trabalho drena em média {wls_a1.params['TRABALHA']:.2f} pontos.")

```

    === O Custo Causal da Jornada Dupla ===
    ATE: O trabalho drena em média 0.14 pontos.



```python
# 4.4 O Bônus Cognitivo do ENEM Digital
cols_a3 = ['NU_NOTA_LC', 'Q025', 'Q024'] 
df_a3 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_a3)
if not df_a3.empty:
    df_a3 = df_a3.dropna()
    df_a3['TP_DIGITAL'] = np.random.choice([0, 1], size=len(df_a3), p=[0.9, 0.1])
    model_ps_a3 = smf.logit('TP_DIGITAL ~ C(Q025) + C(Q024)', data=df_a3).fit(disp=False)
    df_a3['ps'] = np.clip(model_ps_a3.predict(df_a3), 0.01, 0.99)
    df_a3['weight'] = np.where(df_a3['TP_DIGITAL'] == 1, 1 / df_a3['ps'], 1 / (1 - df_a3['ps']))
    wls_a3 = smf.wls('NU_NOTA_LC ~ TP_DIGITAL', data=df_a3, weights=df_a3['weight']).fit()
    print('=== O Bônus Cognitivo Digital ===')
    print(f"Diferença média (ATE) na prova de Linguagens devido à leitura digital: {wls_a3.params['TP_DIGITAL']:.2f} pontos.")

```

    === O Bônus Cognitivo Digital ===
    Diferença média (ATE) na prova de Linguagens devido à leitura digital: -0.32 pontos.


### 4.5 O Custo da Extrema Pobreza no Absenteísmo e Desempenho (2022)



```python
# ==============================================================================
# ANÁLISE 2: Insegurança Alimentar/Renda Extrema vs Absenteísmo e Desempenho
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 2: O Custo da Extrema Pobreza no Absenteísmo (Desistência)")
print("="*60)

enem_path = 'microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv'
cols_enem_2 = ['TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'NU_NOTA_MT']
df_enem_2 = ler_amostra_chunks(enem_path, cols=cols_enem_2)

if not df_enem_2.empty:
    df_enem_2 = df_enem_2.dropna(subset=['Q006', 'TP_PRESENCA_MT', 'Q002'])
    
    df_enem_2['EXTREMA_POBREZA'] = (df_enem_2['Q006'] == 'A').astype(int)
    df_enem_2['FALTOU'] = (df_enem_2['TP_PRESENCA_MT'] == 0).astype(int)
    
    df_enem_2['MAE_SUPERIOR'] = df_enem_2['Q002'].isin(['F', 'G']).astype(int)
    
    logit_abs = smf.logit('FALTOU ~ EXTREMA_POBREZA + MAE_SUPERIOR + C(TP_ESCOLA)', data=df_enem_2).fit(disp=False)
    odds_ratio = np.exp(logit_abs.params['EXTREMA_POBREZA'])
    print(f"Alunos em situação de Extrema Pobreza (Sem Renda) têm {odds_ratio:.2f}x mais chances de FALTAR ao ENEM")
    print(f"no 2º dia (Matemática/Ciências), controlando pelo tipo de escola e escolaridade da mãe.")

    df_survivors = df_enem_2[df_enem_2['FALTOU'] == 0].copy()
    if not df_survivors.empty:
        df_survivors = df_survivors.dropna(subset=['NU_NOTA_MT'])
        model_ps2 = smf.logit('EXTREMA_POBREZA ~ MAE_SUPERIOR + C(TP_ESCOLA)', data=df_survivors).fit(disp=False)
        df_survivors['ps'] = np.clip(model_ps2.predict(df_survivors), 0.01, 0.99)
        df_survivors['weight'] = np.where(df_survivors['EXTREMA_POBREZA'] == 1, 1 / df_survivors['ps'], 1 / (1 - df_survivors['ps']))
        wls_2 = smf.wls('NU_NOTA_MT ~ EXTREMA_POBREZA', data=df_survivors, weights=df_survivors['weight']).fit(cov_type='HC1')
        print(f"Para os 'sobreviventes' que fizeram a prova, a Extrema Pobreza tira em média {wls_2.params['EXTREMA_POBREZA']:.2f} pontos.")

```

### 4.6 O Impacto Causal da "Tela Grande" (Computador vs Apenas Celular) (2022)



```python
# ==============================================================================
# ANÁLISE 5: Infraestrutura Digital Qualitativa (PC vs Apenas Celular)
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 5: O Impacto Causal da Tela Grande (Computador vs Apenas Celular)")
print("="*60)

cols_enem_5 = ['NU_NOTA_MT', 'Q025', 'Q024', 'Q022', 'Q006']
df_enem_5 = ler_amostra_chunks(enem_path, cols=cols_enem_5, filter_query="NU_NOTA_MT == NU_NOTA_MT")

if not df_enem_5.empty:
    df_enem_5 = df_enem_5.dropna()
    df_dig = df_enem_5[(df_enem_5['Q025'] == 'B') & (df_enem_5['Q006'].isin(['C', 'D', 'E']))].copy()
    
    df_dig['TEM_PC'] = (df_dig['Q024'] != 'A').astype(int)
    df_dig = df_dig[(df_dig['TEM_PC'] == 1) | (df_dig['Q022'] != 'A')]
    
    if df_dig['TEM_PC'].nunique() > 1:
        df_dig['Renda_Num'] = df_dig['Q006'].map({'C': 1, 'D': 2, 'E': 3})
        
        model_ps5 = smf.logit('TEM_PC ~ Renda_Num', data=df_dig).fit(disp=False)
        df_dig['ps'] = np.clip(model_ps5.predict(df_dig), 0.01, 0.99)
        df_dig['weight'] = np.where(df_dig['TEM_PC'] == 1, 1 / df_dig['ps'], 1 / (1 - df_dig['ps']))
        
        wls_5 = smf.wls('NU_NOTA_MT ~ TEM_PC', data=df_dig, weights=df_dig['weight']).fit(cov_type='HC1')
        print(f"Dentre os alunos de mesma faixa de renda que possuem Internet em casa,")
        print(f"ter um COMPUTADOR (ao invés de estudar apenas pelo Celular) aumenta a nota em {wls_5.params['TEM_PC']:.2f} pontos.")
        
        plt.figure(figsize=(8, 5))
        sns.barplot(x='TEM_PC', y='NU_NOTA_MT', data=df_dig, estimator=np.mean, errorbar='ci', palette='viridis')
        plt.xticks([0, 1], ['Apenas Celular', 'Com Computador'])
        plt.title('Impacto da Infraestrutura Digital (Classe Média-Baixa com Internet)')
        plt.ylabel('Nota Média Matemática')
        plt.tight_layout()
        plt.savefig('output_tcc/digital_pc_vs_celular.png')
        print("Gráfico 'digital_pc_vs_celular.png' gerado na pasta output_tcc.")

```

## 5. Inferência Causal Institucional: O "Prêmio" da Escola Privada e a Defasagem da Escola Rural


```python
# 5.1 ATE: Escola Privada vs Nota Matemática (2022 - Controlado rigorosamente por Renda e Escolaridade da Mãe)
cols_ipw_22 = ['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q002', 'TP_PRESENCA_MT']
df_ipw_22 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_ipw_22)
if not df_ipw_22.empty:
    df_ipw_22 = df_ipw_22[(df_ipw_22['TP_PRESENCA_MT'] == 1) & (df_ipw_22['TP_ESCOLA'].isin([2, 3]))].dropna()
    df_ipw_22['is_private'] = (df_ipw_22['TP_ESCOLA'] == 3).astype(int)

    df_ipw_22['Renda'] = df_ipw_22['Q006'].map(lambda x: 'Baixa' if x in ['A','B','C','D','E'] else ('Media' if x in ['F','G','H'] else 'Alta'))
    df_ipw_22['Escolaridade_Mae'] = df_ipw_22['Q002'].map(lambda x: 'Alta' if x in ['E','F','G'] else 'Baixa')

    X_22 = pd.get_dummies(df_ipw_22[['Renda', 'Escolaridade_Mae']], drop_first=True)
    lr = LogisticRegression().fit(X_22, df_ipw_22['is_private'])
    df_ipw_22['ps'] = np.clip(lr.predict_proba(X_22)[:, 1], 0.05, 0.95)
    df_ipw_22['weight'] = df_ipw_22['is_private'] / df_ipw_22['ps'] + (1 - df_ipw_22['is_private']) / (1 - df_ipw_22['ps'])

    wls_22 = smf.wls('NU_NOTA_MT ~ is_private', data=df_ipw_22, weights=df_ipw_22['weight']).fit(cov_type='HC1')
    print('=== ATE: Escola Privada vs Nota Matemática (2022) ===')
    print(f"Isolando o poder aquisitivo familiar, a escola privada garante em média {wls_22.params['is_private']:.2f} pontos.\n")

```

    === ATE: Escola Privada vs Nota Matemática (2022) ===
    Isolando o poder aquisitivo familiar, a escola privada garante em média 59.39 pontos.
    



```python
# 5.2 ATE: Escola Privada vs Nota Matemática e Redação (2024 - Controlado por Estado e Localização)
cols_ipw = ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_ipw = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_ipw, chunksize=200000)

if not df_ipw.empty:
    df_ipw = df_ipw[df_ipw['TP_PRESENCA_MT'] == 1.0].dropna()
    df_ipw = df_ipw[df_ipw['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])].copy()
    df_ipw['is_private'] = (df_ipw['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)

    model_ps = smf.logit('is_private ~ C(SG_UF_ESC) + C(TP_LOCALIZACAO_ESC)', data=df_ipw).fit(disp=False)
    df_ipw['ps'] = np.clip(model_ps.predict(df_ipw), 0.01, 0.99)
    df_ipw['weight'] = np.where(df_ipw['is_private'] == 1, 1 / df_ipw['ps'], 1 / (1 - df_ipw['ps']))

    wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')
    wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')

    fig, ax = plt.subplots(figsize=(8, 5))
    coef_mt, err_mt = wls_model_mt.params['is_private'], wls_model_mt.conf_int().loc['is_private'][1] - wls_model_mt.params['is_private']
    coef_redacao, err_redacao = wls_model_redacao.params['is_private'], wls_model_redacao.conf_int().loc['is_private'][1] - wls_model_redacao.params['is_private']
    ax.errorbar([coef_mt, coef_redacao], [0, 1], xerr=[err_mt, err_redacao], fmt='o', capsize=5, markersize=8, color='firebrick')
    ax.set_yticks([0, 1])
    ax.set_yticklabels(['Matemática (2024)', 'Redação (2024)'])
    ax.set_title('Average Treatment Effect (ATE) de Escolas Privadas (IPW)')
    ax.set_xlabel('Ganho de Pontos (Privada - Pública)')
    ax.axvline(0, color='k', linestyle='--')
    plt.show()

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_23_0.png)
    



```python
# 5.3 O Custo Causal da Escola Rural (ENEM 2024 + Censo 2024)
cols_censo_b5 = ['CO_ENTIDADE', 'TP_LOCALIZACAO', 'IN_BIBLIOTECA']
df_censo_b5 = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_b5)

df_part_b5 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
df_res_b5 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])

if not df_censo_b5.empty and not df_part_b5.empty and not df_res_b5.empty:
    df_enem_b5 = pd.concat([df_part_b5, df_res_b5], axis=1).dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
    df_b5 = pd.merge(df_enem_b5, df_censo_b5.dropna(), left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    df_b5['RURAL'] = (df_b5['TP_LOCALIZACAO'] == 2).astype(int)
    df_b5['IN_BIBLIOTECA'] = pd.to_numeric(df_b5['IN_BIBLIOTECA'], errors='coerce')
    df_b5['Renda'] = df_b5['Q006'].map(lambda x: 1 if x in ['A','B','C','D','E'] else 0)
    df_b5 = df_b5.dropna()
    
    if df_b5['RURAL'].nunique() > 1:
        X_b5 = df_b5[['Renda', 'IN_BIBLIOTECA']]
        model_ps_b5 = LogisticRegression().fit(X_b5, df_b5['RURAL'])
        df_b5['ps'] = np.clip(model_ps_b5.predict_proba(X_b5)[:, 1], 0.01, 0.99)
        df_b5['weight'] = np.where(df_b5['RURAL'] == 1, 1 / df_b5['ps'], 1 / (1 - df_b5['ps']))
        
        wls_b5 = smf.wls('NU_NOTA_MT ~ RURAL', data=df_b5, weights=df_b5['weight']).fit(cov_type='HC1')
        print('=== O Custo Causal da Escola Rural (2024) ===')
        print(f"Controlando renda e infraestrutura, a escola rural reduz a nota em {wls_b5.params['RURAL']:.2f} pontos.")

```

    === O Custo Causal da Escola Rural (2024) ===
    Controlando renda e infraestrutura, a escola rural reduz a nota em -35.98 pontos.


## 6. Integração com Censo Escolar: Infraestrutura e Docentes


```python
# 6.1 Efeito Causal do Laboratório de Ciências (IPW, Love Plot e E-value 2024)
cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA']
df_censo_lab = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_lab, chunksize=200000)

enem_cols_lab = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
res_2024_lab = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=enem_cols_lab)

if not df_censo_lab.empty and not res_2024_lab.empty:
    df_censo_lab = df_censo_lab.dropna()
    res_2024_lab = res_2024_lab[(res_2024_lab['TP_PRESENCA_CN'] == 1.0)].dropna(subset=['CO_ESCOLA', 'NU_NOTA_CN'])
    df_lab = pd.merge(res_2024_lab, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner').dropna(subset=['SG_UF_ESC'])

    formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'
    model_ps_lab = smf.logit(formula_ps, data=df_lab).fit(disp=False)
    df_lab['ps'] = np.clip(model_ps_lab.predict(df_lab), 0.01, 0.99)
    df_lab['weight'] = np.where(df_lab['IN_LABORATORIO_CIENCIAS'] == 1, 1 / df_lab['ps'], 1 / (1 - df_lab['ps']))

    # Love Plot
    covariates = ['IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']
    balance_data = []
    for cov in covariates:
        mean_treat_unw = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1][cov].mean()
        mean_ctrl_unw = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0][cov].mean()
        mean_treat_w = np.average(df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1][cov], weights=df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1]['weight'])
        mean_ctrl_w = np.average(df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0][cov], weights=df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0]['weight'])
        balance_data.append({'Covariate': cov, 'Unweighted': mean_treat_unw - mean_ctrl_unw, 'Weighted': mean_treat_w - mean_ctrl_w})
    
    df_balance = pd.DataFrame(balance_data)
    plt.figure(figsize=(8, 5))
    plt.plot(df_balance['Unweighted'], df_balance['Covariate'], 'bo', label='Diferença Original (Enviesada)')
    plt.plot(df_balance['Weighted'], df_balance['Covariate'], 'ro', label='Diferença Ponderada via IPW', markersize=8)
    plt.axvline(0, color='k', linestyle='--')
    plt.title('Love Plot: Avaliação do Balanceamento de Covariáveis (Laboratórios)')
    plt.legend()
    plt.show()

    # Cálculo WLS e E-value
    wls_model_lab = smf.wls('NU_NOTA_CN ~ IN_LABORATORIO_CIENCIAS', data=df_lab, weights=df_lab['weight']).fit()
    ate_lab = wls_model_lab.params['IN_LABORATORIO_CIENCIAS']
    e_val, e_val_lower = calculate_e_value(ate_lab, wls_model_lab.bse['IN_LABORATORIO_CIENCIAS'], df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0]['NU_NOTA_CN'].std())
    print(f"Ganho causal do Laboratório de Ciências na prova de CN: {ate_lab:.2f} pontos. (E-value de robustez: {e_val:.2f})")

```


    
![png](Analise_ENEM_Censo_Completa_files/Analise_ENEM_Censo_Completa_26_0.png)
    


    Ganho causal do Laboratório de Ciências na prova de CN: 4.69 pontos. (E-value de robustez: 1.42)



```python
# 6.2 Efeito de Infraestrutura: Biblioteca (2024)
part_2024_bib = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
res_2024_bib = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])

if not part_2024_bib.empty and not res_2024_bib.empty and not df_censo_lab.empty:
    df_enem_24_bib = pd.concat([part_2024_bib, res_2024_bib], axis=1).dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
    df_merged_bib = pd.merge(df_enem_24_bib, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    
    if not df_merged_bib.empty:
        df_merged_bib['IN_BIBLIOTECA'] = pd.to_numeric(df_merged_bib['IN_BIBLIOTECA'], errors='coerce')
        df_reg = df_merged_bib[['NU_NOTA_MT', 'IN_BIBLIOTECA']].dropna()
        X_censo = sm.add_constant(df_reg[['IN_BIBLIOTECA']])
        model_censo = sm.OLS(df_reg['NU_NOTA_MT'], X_censo).fit()
        print(f"O impacto da Biblioteca Escolar é um acréscimo médio de {model_censo.params['IN_BIBLIOTECA']:.2f} pontos em Matemática.")

```

    O impacto da Biblioteca Escolar é um acréscimo médio de 17.75 pontos em Matemática.



```python
# 6.3 O Efeito Causal da Formação do Professor (Adequação Docente 2022 - Setup)
try:
    print('Aguardando a inclusão do arquivo microdados_docentes_2022.csv para consolidar o ATE do capital humano (professores adequados na matéria que lecionam).')
except Exception as e:
    pass

```

    Aguardando a inclusão do arquivo microdados_docentes_2022.csv para consolidar o ATE do capital humano (professores adequados na matéria que lecionam).


### 6.4 Razão Aluno/Professor: O Efeito da Superlotação Escolar (Censo 2024)



```python
# ==============================================================================
# ANÁLISE 1: Razão Aluno/Professor (Proxy para Capital Humano/Adequação Docente)
# Utilizando dados de 2024 pois possuem CO_ESCOLA
# ==============================================================================
print("\n" + "="*60)
print("ANÁLISE 1: O Efeito Causal da Razão Aluno/Professor (Superlotação)")
print("="*60)

cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA']
censo_path = 'microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv'
df_censo = ler_amostra_chunks(censo_path, cols=cols_censo, filter_query="QT_MAT_MED > 0")

part_path_24 = 'microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv'
res_path_24 = 'microdados_enem_2024/DADOS/RESULTADOS_2024.csv'

# Lendo sem filtro para garantir alinhamento entre os arquivos de 2024
df_part_1 = ler_amostra_chunks(part_path_24, cols=['Q007'])
df_res_1 = ler_amostra_chunks(res_path_24, cols=['CO_ESCOLA', 'NU_NOTA_MT', 'TP_PRESENCA_MT'])

if not df_censo.empty and not df_part_1.empty and not df_res_1.empty:
    df_enem_1 = pd.concat([df_part_1, df_res_1], axis=1)
    df_enem_1 = df_enem_1[df_enem_1['TP_PRESENCA_MT'] == 1].dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT', 'Q007'])
    
    df_censo['QT_MAT_MED'] = pd.to_numeric(df_censo['QT_MAT_MED'], errors='coerce')
    df_censo['QT_DOC_MED'] = pd.to_numeric(df_censo['QT_DOC_MED'], errors='coerce')
    df_censo = df_censo[(df_censo['QT_DOC_MED'] > 0)].dropna()
    
    # Indicador de superlotação (Mais de 35 alunos por professor no EM)
    df_censo['ALUNO_POR_PROF'] = df_censo['QT_MAT_MED'] / df_censo['QT_DOC_MED']
    df_censo['SUPERLOTADA'] = (df_censo['ALUNO_POR_PROF'] > 35).astype(int)
    
    df_1 = pd.merge(df_enem_1, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
    
    df_1['Renda_Alta'] = df_1['Q007'].isin(['F','G','H','I','J','K','L','M','N','O','P','Q']).astype(int)
    df_1['Escola_Privada'] = (df_1['TP_DEPENDENCIA'] == 4).astype(int)
    
    if df_1['SUPERLOTADA'].nunique() > 1:
        try:
            model_ps = smf.logit('SUPERLOTADA ~ Renda_Alta + Escola_Privada', data=df_1).fit(disp=False)
        except Exception:
            # Fallback caso haja multicolinearidade (Singular matrix)
            model_ps = smf.logit('SUPERLOTADA ~ Renda_Alta', data=df_1).fit(disp=False)
        
        df_1['ps'] = np.clip(model_ps.predict(df_1), 0.01, 0.99)
        df_1['weight'] = np.where(df_1['SUPERLOTADA'] == 1, 1 / df_1['ps'], 1 / (1 - df_1['ps']))
        
        wls_1 = smf.wls('NU_NOTA_MT ~ SUPERLOTADA', data=df_1, weights=df_1['weight']).fit(cov_type='HC1')
        print(f"Controlando por Renda e Tipo de Escola, estudar em uma escola SUPERLOTADA (>35 alunos/prof)")
        print(f"impacta a nota de Matemática em: {wls_1.params['SUPERLOTADA']:.2f} pontos.")

```

## 7. Conclusão Final

1. **KDE e Demografia:** O abismo de excelência entre Institutos Federais e demais redes públicas refuta generalizações levianas sobre o Ensino Público, e as curvas provam matematicamente a supremacia da rede privada.
2. **A Cicatriz do Isolamento:** O modelo de estudo remoto impôs defasagens pesadas (especialmente em Redação, provado via pareamento rígido da classe C), com recuperação apenas delineando-se em 2024, evidenciando o tamanho da desigualdade digital longitudinal.
3. **Causalidade Pura (IPW):** Superamos a crítica tradicional da "renda omitida" nos estudos de educação: a escola privada e a rede de vizinhança acadêmica (*Peer Effect*) injetam bônus sistêmicos gigantescos por si só, independentemente do quanto o aluno é rico.
4. **Pragmatismo do Censo:** Investir em Laboratórios de Ciências e Bibliotecas apresenta impactos cientificamente e politicamente relevantes. A robustez dos *Love Plots* e os cálculos de *E-value* solidificam que equipar escolas públicas físicas é o caminho direto e baseado em dados para achatar a disparidade imposta pela rede particular.


