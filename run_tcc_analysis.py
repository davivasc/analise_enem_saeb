import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.linear_model import LogisticRegression
import statsmodels.api as sm
import os
import gc

# Configurações de plot
plt.style.use('ggplot')
sns.set_theme(style="whitegrid")
os.makedirs('output_tcc', exist_ok=True)

print("Iniciando análises...")

def ler_amostra(filepath, sep=';', encoding='latin1', chunksize=100000, cols=None):
    if not os.path.exists(filepath):
        return pd.DataFrame()
    chunk = next(pd.read_csv(filepath, sep=sep, encoding=encoding, chunksize=chunksize, usecols=cols))
    return chunk

# ==========================================
# PASSO 1: Análise Exploratória (EDA) - 2022
# ==========================================
print("\n--- PASSO 1: EDA ENEM 2022 ---")
cols_2022 = ['NU_INSCRICAO', 'TP_ST_CONCLUSAO', 'TP_PRESENCA_CN', 'TP_PRESENCA_CH', 'TP_PRESENCA_LC', 'TP_PRESENCA_MT',
             'NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_ESCOLA', 
             'Q001', 'Q002', 'Q006', 'Q025']
df_2022 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_2022)

# Filtros: Excluir treineiros e quem faltou tudo
df_2022 = df_2022[df_2022['TP_ST_CONCLUSAO'] != 3] # TP_ST_CONCLUSAO == 3 é treineiro
df_2022['PRESENTE_MT'] = df_2022['TP_PRESENCA_MT'] == 1
df_2022 = df_2022[df_2022['PRESENTE_MT']]

# Média geral
notas = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']
df_2022['MEDIA_GERAL'] = df_2022[notas].mean(axis=1)

print(f"Amostra 2022 shape após filtros: {df_2022.shape}")

# Boxplot Notas vs Tipo Escola (2: Pública, 3: Privada)
df_escola = df_2022[df_2022['TP_ESCOLA'].isin([2, 3])].copy()
df_escola['Tipo_Escola'] = df_escola['TP_ESCOLA'].map({2: 'Pública', 3: 'Privada'})

plt.figure(figsize=(8, 6))
sns.boxplot(x='Tipo_Escola', y='NU_NOTA_MT', data=df_escola)
plt.title('Nota de Matemática por Tipo de Escola (2022)')
plt.savefig('output_tcc/boxplot_escola_2022.png')
plt.close()
print("Gráfico de boxplot gerado: output_tcc/boxplot_escola_2022.png")

# Heatmap Correlação
plt.figure(figsize=(8, 6))
sns.heatmap(df_2022[notas].corr(), annot=True, cmap='coolwarm', vmin=0, vmax=1)
plt.title('Correlação entre as notas das áreas (2022)')
plt.savefig('output_tcc/heatmap_notas_2022.png')
plt.close()
print("Gráfico de heatmap gerado: output_tcc/heatmap_notas_2022.png")


# ==========================================
# PASSO 2: Análise Longitudinal (2020 a 2024)
# ==========================================
print("\n--- PASSO 2: Longitudinal 2020-2024 ---")
anos = [2020, 2021, 2022, 2023]
medias_anuais = []

for ano in anos:
    filepath = f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv'
    cols_ano = ['NU_NOTA_MT', 'TP_PRESENCA_MT']
    try:
        df_ano = ler_amostra(filepath, cols=cols_ano, chunksize=500000)
        if not df_ano.empty:
            media_mt = df_ano[df_ano['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()
            medias_anuais.append({'Ano': ano, 'Media_MT': media_mt})
    except Exception as e:
        print(f"Erro lendo ano {ano}: {e}")

# 2024 é diferente (separado)
try:
    res_2024 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['TP_PRESENCA_MT', 'NU_NOTA_MT'])
    if not res_2024.empty:
        media_mt_24 = res_2024[res_2024['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()
        medias_anuais.append({'Ano': 2024, 'Media_MT': media_mt_24})
except Exception as e:
    print(f"Erro lendo ano 2024: {e}")

df_long = pd.DataFrame(medias_anuais)
print(df_long)

if not df_long.empty:
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='Ano', y='Media_MT', data=df_long, marker='o')
    plt.title('Evolução da Nota Média de Matemática no ENEM (2020-2024)')
    plt.xticks(anos + [2024])
    plt.savefig('output_tcc/longitudinal_mt.png')
    plt.close()
    print("Gráfico longitudinal gerado: output_tcc/longitudinal_mt.png")

# ==========================================
# PASSO 3: Análise Causal (IPW - Inverse Probability Weighting)
# ==========================================
print("\n--- PASSO 3: Análise Causal (IPW) - ENEM 2022 ---")
# Impacto de Escola Privada (Tratamento) vs Pública (Controle)
df_causal = df_escola[['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q001', 'Q002']].dropna()

# Tratamento: T = 1 se Privada, 0 se Pública
df_causal['T'] = (df_causal['TP_ESCOLA'] == 3).astype(int)

# Transformar variáveis socioeconômicas em Dummies
# Q006: Renda (A até Q). Vamos simplificar: A-E=Baixa, F-H=Média, I-Q=Alta
df_causal['Renda'] = df_causal['Q006'].map(lambda x: 'Baixa' if x in ['A','B','C','D','E'] else ('Media' if x in ['F','G','H'] else 'Alta'))
# Q001 e Q002: Escolaridade pais
df_causal['Escolaridade_Mae'] = df_causal['Q002'].map(lambda x: 'Alta' if x in ['E','F','G'] else 'Baixa')

X = pd.get_dummies(df_causal[['Renda', 'Escolaridade_Mae']], drop_first=True)
T = df_causal['T']
y = df_causal['NU_NOTA_MT']

# Regressão Logística para Propensity Scores
lr = LogisticRegression(max_iter=1000)
lr.fit(X, T)
ps = lr.predict_proba(X)[:, 1]
# Clipping para evitar pesos extremos
ps = np.clip(ps, 0.05, 0.95)

# Calculando pesos IPW
weights = T / ps + (1 - T) / (1 - ps)

# ATE usando WLS (Weighted Least Squares)
X_sm = sm.add_constant(T) # Queremos o efeito do Tratamento
wls_model = sm.WLS(y, X_sm, weights=weights)
results = wls_model.fit()
print("Efeito Causal (IPW) da Escola Privada sobre a nota de MT:")
print(results.summary().tables[1])

ate = results.params['T']
print(f"-> Efeito causal médio estimado (ATE): {ate:.2f} pontos a mais.")

# ==========================================
# PASSO 4: Integração Censo Escolar 2024
# ==========================================
print("\n--- PASSO 4: Integração ENEM x Censo Escolar 2024 ---")
# 1. Carregar Amostra Censo 2024
cols_censo = ['CO_ENTIDADE', 'IN_BIBLIOTECA', 'IN_INTERNET']
try:
    df_censo = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo, chunksize=200000)
    print(f"Censo shape: {df_censo.shape}")
except Exception as e:
    print(f"Erro ao ler censo: {e}")
    df_censo = pd.DataFrame()

try:
    part_2024 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
    res_2024 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])
    
    if not part_2024.empty and not res_2024.empty:
        df_enem_24 = pd.concat([part_2024, res_2024], axis=1)
        df_enem_24 = df_enem_24.dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])
        
        # Merge ENEM com Censo
        df_merged = pd.merge(df_enem_24, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
        print(f"Amostra Cruzada ENEM-Censo 2024 shape: {df_merged.shape}")
        
        if not df_merged.empty:
            # Regressão Simples: Nota_MT ~ Biblioteca + Renda
            df_merged['IN_BIBLIOTECA'] = pd.to_numeric(df_merged['IN_BIBLIOTECA'], errors='coerce')
            df_merged['Renda_Alta'] = df_merged['Q006'].isin(['I','J','K','L','M','N','O','P','Q']).astype(int)
            df_reg = df_merged[['NU_NOTA_MT', 'IN_BIBLIOTECA', 'Renda_Alta']].dropna()
            
            X_censo = sm.add_constant(df_reg[['IN_BIBLIOTECA', 'Renda_Alta']])
            y_censo = df_reg['NU_NOTA_MT']
            model_censo = sm.OLS(y_censo, X_censo).fit()
            print("\nEfeito de ter Biblioteca na Escola sobre Nota_MT (Controlando por Renda Alta):")
            print(model_censo.summary().tables[1])
except Exception as e:
    print(f"Erro na integração 2024: {e}")

print("\nAnálise Concluída.")
