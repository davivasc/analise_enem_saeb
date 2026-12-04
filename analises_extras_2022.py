import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.linear_model import LogisticRegression
import matplotlib.pyplot as plt
import seaborn as sns
import os

plt.style.use('ggplot')
sns.set_theme(style='whitegrid')
os.makedirs('output_tcc', exist_ok=True)

# Função otimizada para ler grandes arquivos em chunks e filtrar na leitura
def ler_amostra_chunks(filepath, cols, chunksize=250000, filter_query=None, sep=';', encoding='latin1'):
    if not os.path.exists(filepath):
        print(f"Arquivo não encontrado: {filepath}")
        return pd.DataFrame()
    
    print(f"Lendo {filepath} em chunks...")
    chunks = []
    for chunk in pd.read_csv(filepath, sep=sep, encoding=encoding, usecols=cols, chunksize=chunksize, low_memory=False):
        if filter_query:
            chunk = chunk.query(filter_query)
        chunks.append(chunk)
    
    if chunks:
        df_final = pd.concat(chunks, ignore_index=True)
        print(f"Leitura concluída. Linhas carregadas: {len(df_final)}")
        return df_final
    return pd.DataFrame()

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
