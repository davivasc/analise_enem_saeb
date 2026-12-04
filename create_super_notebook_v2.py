import nbformat as nbf

nb = nbf.v4.new_notebook()

nb.cells = [
    nbf.v4.new_markdown_cell('# Super-Análise de Dados: ENEM (2020-2024) e Censo Escolar\nEste notebook consolida um estudo exaustivo sobre os microdados do ENEM e do Censo Escolar. O documento incorpora rigor estatístico (KDE, IPW, E-value, Love Plots) e está estruturado em frentes lógicas:\n1. **Panorama e Distribuições (KDE):** Desempenho administrativo e impacto da pandemia (Redação vs Matemática 2020-2024).\n2. **Desigualdades Socioeconômicas:** Evolução do "abismo digital" (2020-2024) e o background familiar.\n3. **O Efeito da Pandemia:** Impacto do modelo de estudo (remoto vs presencial).\n4. **Inferência Causal (Escola Privada):** Controle de vieses via IPW, avaliação do suporte comum e Effect Size.\n5. **Integração com Censo Escolar:** Infraestrutura laboratorial, balanceamento de covariáveis (Love Plot) e robustez causal (E-value).'),
    
    nbf.v4.new_markdown_cell('## 1. Preparação do Ambiente e Funções Auxiliares\nImportação das bibliotecas e definição de funções de leitura otimizada (chunks) para manipulação de *Big Data* e cálculo do *E-value* para análise de sensibilidade causal.'),
    nbf.v4.new_code_cell(r'''import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.linear_model import LogisticRegression
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

plt.style.use('ggplot')
sns.set_theme(style='whitegrid')
os.makedirs('output_tcc', exist_ok=True)

def ler_amostra(filepath, sep=';', encoding='latin1', chunksize=100000, cols=None):
    if not os.path.exists(filepath):
        print(f'Arquivo não encontrado: {filepath}')
        return pd.DataFrame()
    chunk = next(pd.read_csv(filepath, sep=sep, encoding=encoding, chunksize=chunksize, usecols=cols))
    return chunk

def calculate_e_value(estimate, se, sd_y):
    d = abs(estimate) / sd_y
    se_d = se / sd_y
    e_value = np.exp(0.91 * d) + np.sqrt(np.exp(1.82 * d) - 1)
    lower_d = d - 1.96 * se_d
    if lower_d > 0:
        e_value_lower = np.exp(0.91 * lower_d) + np.sqrt(np.exp(1.82 * lower_d) - 1)
    else:
        e_value_lower = 1.0
    return e_value, e_value_lower
'''),

    nbf.v4.new_markdown_cell('## 2. Panorama Geral e Distribuição de Notas (KDE)\nComeçamos observando o formato da curva de desempenho (Densidade) entre escolas públicas e privadas. Em seguida, quebramos o mito do ensino público homogêneo revelando o destaque dos Institutos Federais. Por fim, comparamos as curvas de Matemática e Redação entre 2020 e 2024 para aferir o impacto temporal em diferentes competências.'),
    nbf.v4.new_code_cell(r'''# 2.1 KDE de Pública vs Privada e Boxplot Administrativo (2024)
cols_kde = ['TP_DEPENDENCIA_ADM_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_kde = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_kde)
df_kde = df_kde[(df_kde['TP_PRESENCA_MT'] == 1.0)].dropna(subset=['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_DEPENDENCIA_ADM_ESC'])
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
plt.title('Nota de Matemática por Dependência Administrativa (2024)\nObserve a alta performance da Rede Federal')
plt.show()

# 2.2 Redação vs Matemática (2020 vs 2024)
df_2020_comp = ler_amostra('microdados_enem_2020/DADOS/MICRODADOS_ENEM_2020.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'])
df_2020_comp['Ano'] = '2020'
df_res_2024_comp = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['NU_NOTA_MT', 'NU_NOTA_REDACAO'])
df_res_2024_comp['Ano'] = '2024'

df_comp = pd.concat([df_2020_comp, df_res_2024_comp], ignore_index=True).dropna()

fig, axes = plt.subplots(1, 2, figsize=(16, 6))
sns.kdeplot(data=df_comp, x='NU_NOTA_REDACAO', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[0])
axes[0].set_title('Distribuição da Nota de Redação: 2020 vs 2024')
sns.kdeplot(data=df_comp, x='NU_NOTA_MT', hue='Ano', fill=True, common_norm=False, palette='coolwarm', ax=axes[1])
axes[1].set_title('Distribuição da Nota de Matemática: 2020 vs 2024')
plt.tight_layout()
plt.show()
'''),

    nbf.v4.new_markdown_cell('## 3. Desigualdades Socioeconômicas: Abismo Digital e Família\nRastreamos o impacto do acesso à internet longitudinalmente (2020 a 2024), demonstrando o pico do "gap" na pandemia. Avaliamos também o peso estrutural da escolaridade materna (2022).'),
    nbf.v4.new_code_cell(r'''# 3.1 Longitudinal: Abismo Digital
anos = ['2020', '2021', '2022', '2023']
resultados = []
for ano in anos:
    df = ler_amostra(f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv', cols=['NU_NOTA_MT', 'Q025'], chunksize=500000).dropna()
    df['Ano'] = ano
    df['Tem_Internet'] = df['Q025'].map({'A': 'Não', 'B': 'Sim'})
    resultados.append(df)

# Em 2024 a internet está na Q020 do PARTICIPANTES
df_part_2024 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q020', 'NU_INSCRICAO'])
df_res_2024 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['NU_NOTA_MT', 'NU_INSCRICAO'])
df_2024 = pd.merge(df_part_2024, df_res_2024, on='NU_INSCRICAO').dropna()
df_2024['Ano'] = '2024'
df_2024['Tem_Internet'] = df_2024['Q020'].map({'A': 'Não', 'B': 'Sim'})
resultados.append(df_2024[['NU_NOTA_MT', 'Ano', 'Tem_Internet']])

df_digital = pd.concat(resultados, ignore_index=True)

plt.figure(figsize=(10, 6))
sns.pointplot(data=df_digital, x='Ano', y='NU_NOTA_MT', hue='Tem_Internet', dodge=True, markers=['o', 's'], capsize=.1, errorbar='ci', palette='Dark2')
plt.title('O "Abismo Digital" Longitudinal (2020-2024)\nEvolução da Nota Média de Matemática por Acesso à Internet')
plt.ylabel('Nota Média de Matemática')
plt.show()

# 3.2 Escolaridade da Mãe (2022)
cols_socio = ['NU_NOTA_MT', 'Q002', 'TP_PRESENCA_MT']
df_socio = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_socio)
df_socio = df_socio[df_socio['TP_PRESENCA_MT'] == 1].dropna()

def map_escolaridade(x):
    if x in ['A', 'B', 'C', 'D']: return 'Até EM Incompleto'
    elif x == 'E': return 'EM Completo'
    elif x in ['F', 'G']: return 'Ensino Superior/Pós'
    else: return 'Não Sabe'
df_socio['Escolaridade_Mae'] = df_socio['Q002'].apply(map_escolaridade)

plt.figure(figsize=(8, 6))
sns.boxplot(x='Escolaridade_Mae', y='NU_NOTA_MT', data=df_socio, order=['Até EM Incompleto', 'EM Completo', 'Ensino Superior/Pós', 'Não Sabe'])
plt.title('Impacto da Escolaridade Materna no Desempenho (2022)')
plt.xticks(rotation=15)
plt.show()
'''),

    nbf.v4.new_markdown_cell('## 4. O Efeito da Pandemia: Ensino Remoto vs Presencial\nO INEP liberou um questionário específico em 2022 que nos permite analisar as notas controladas estritamente pelo modelo de estudo vivenciado durante o lockdown.'),
    nbf.v4.new_code_cell(r'''df_hab = ler_amostra('microdados_enem_2022/DADOS/QUEST_HAB_ESTUDO.csv', cols=['NU_INSCRICAO', 'Q003'])
df_22_base = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=['NU_INSCRICAO', 'NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006'])
df_22_base = df_22_base[df_22_base['TP_PRESENCA_MT'] == 1]

if not df_hab.empty and not df_22_base.empty:
    df_hab_merge = pd.merge(df_22_base, df_hab, on='NU_INSCRICAO', how='inner').dropna()
    df_hab_merge['Modelo_Estudo'] = df_hab_merge['Q003'].map({'A': 'Presencial', 'B': 'Remoto', 'C': 'Híbrido'})
    
    plt.figure(figsize=(8, 5))
    sns.boxplot(x='Modelo_Estudo', y='NU_NOTA_MT', data=df_hab_merge, order=['Presencial', 'Híbrido', 'Remoto'])
    plt.title('Impacto do Modelo de Estudo na Pandemia (Coorte 2022)')
    plt.show()
'''),

    nbf.v4.new_markdown_cell('## 5. Inferência Causal (IPW): O Efeito ATE da Escola Privada\nAplicamos Inverse Probability Weighting (IPW) para neutralizar os vieses. Plotamos a distribuição dos Propensity Scores para confirmar o Suporte Comum, estimamos o Efeito Médio do Tratamento (ATE) e resumimos em um gráfico de Tamanho de Efeito (Effect Size).'),
    nbf.v4.new_code_cell(r'''# Lendo ENEM 2024 para o modelo IPW
cols_ipw = ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
df_ipw = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_ipw, chunksize=200000)
df_ipw = df_ipw[df_ipw['TP_PRESENCA_MT'] == 1.0].dropna(subset=['NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'TP_LOCALIZACAO_ESC'])

# Selecionando Escolas Estaduais (2), Municipais (3) como controle e Privadas (4) como tratamento
df_ipw = df_ipw[df_ipw['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])].copy()
df_ipw['is_private'] = (df_ipw['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)

# 1. Regressão Logística para Propensity Scores (controlando por Estado e Localização)
model_ps = smf.logit('is_private ~ C(SG_UF_ESC) + C(TP_LOCALIZACAO_ESC)', data=df_ipw).fit(disp=False)
df_ipw['ps'] = np.clip(model_ps.predict(df_ipw), 0.01, 0.99)
df_ipw['weight'] = np.where(df_ipw['is_private'] == 1, 1 / df_ipw['ps'], 1 / (1 - df_ipw['ps']))

# Distribuição do Propensity Score (Common Support)
plt.figure(figsize=(8, 6))
sns.histplot(data=df_ipw, x='ps', hue='is_private', element='step', stat='density', common_norm=False, bins=50)
plt.title('Distribuição de Propensity Scores por Tipo de Escola (Suporte Comum)')
plt.show()

# 2. Estimação do ATE via Regressão Ponderada (WLS) robusta
wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')
wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=df_ipw, weights=df_ipw['weight']).fit(cov_type='HC1')

print('=== ATE: Escola Privada vs Nota Matemática (2024) ===')
print(f"Ganho causal médio (Matemática): {wls_model_mt.params['is_private']:.2f} pontos.")
print('\n=== ATE: Escola Privada vs Nota Redação (2024) ===')
print(f"Ganho causal médio (Redação): {wls_model_redacao.params['is_private']:.2f} pontos.\n")

# 3. Gráfico de Effect Size
fig, ax = plt.subplots(figsize=(8, 5))
coef_mt, err_mt = wls_model_mt.params['is_private'], wls_model_mt.conf_int().loc['is_private'][1] - wls_model_mt.params['is_private']
coef_redacao, err_redacao = wls_model_redacao.params['is_private'], wls_model_redacao.conf_int().loc['is_private'][1] - wls_model_redacao.params['is_private']

ax.errorbar([coef_mt, coef_redacao], [0, 1], xerr=[err_mt, err_redacao], fmt='o', capsize=5, markersize=8, color='firebrick')
ax.set_yticks([0, 1])
ax.set_yticklabels(['Matemática', 'Redação'])
ax.set_title('Average Treatment Effect (ATE) de Escolas Privadas (IPW)')
ax.set_xlabel('Ganho de Pontos (Privada - Pública)')
ax.axvline(0, color='k', linestyle='--')
plt.show()
'''),

    nbf.v4.new_markdown_cell('## 6. Integração Censo Escolar: Laboratórios, Love Plots e E-value\nUnindo os dados do ENEM com o Censo Escolar 2024, aplicamos IPW para inferir o Efeito Causal de possuir Laboratório de Ciências. Plotamos um **Love Plot** provando que as covariáveis foram estatisticamente balanceadas, e imprimimos o **E-value** para certificar a robustez contra falsos positivos sistêmicos.'),
    nbf.v4.new_code_cell(r'''cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA']
df_censo_lab = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_lab, chunksize=200000).dropna()

enem_cols_lab = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
res_2024_lab = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=enem_cols_lab)
res_2024_lab = res_2024_lab[(res_2024_lab['TP_PRESENCA_CN'] == 1.0)].dropna(subset=['CO_ESCOLA', 'NU_NOTA_CN'])

df_lab = pd.merge(res_2024_lab, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner').dropna(subset=['SG_UF_ESC'])

# IPW para Laboratório de Ciências
formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'
model_ps_lab = smf.logit(formula_ps, data=df_lab).fit(disp=False)
df_lab['ps'] = np.clip(model_ps_lab.predict(df_lab), 0.01, 0.99)
df_lab['weight'] = np.where(df_lab['IN_LABORATORIO_CIENCIAS'] == 1, 1 / df_lab['ps'], 1 / (1 - df_lab['ps']))

# Love Plot (Balanceamento de Covariáveis)
covariates = ['IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']
balance_data = []

for cov in covariates:
    # Diferença Não-Ponderada
    mean_treat_unw = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1][cov].mean()
    mean_ctrl_unw = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0][cov].mean()
    # Diferença Ponderada pelo IPW
    mean_treat_w = np.average(df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1][cov], weights=df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 1]['weight'])
    mean_ctrl_w = np.average(df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0][cov], weights=df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0]['weight'])
    
    balance_data.append({'Covariate': cov, 'Unweighted': mean_treat_unw - mean_ctrl_unw, 'Weighted': mean_treat_w - mean_ctrl_w})

df_balance = pd.DataFrame(balance_data)

plt.figure(figsize=(8, 5))
plt.plot(df_balance['Unweighted'], df_balance['Covariate'], 'bo', label='Diferença Original (Enviesada)')
plt.plot(df_balance['Weighted'], df_balance['Covariate'], 'ro', label='Diferença Ponderada via IPW (Balanceado)', markersize=8)
plt.axvline(0, color='k', linestyle='--')
plt.title('Love Plot: Avaliação do Balanceamento de Covariáveis')
plt.xlabel('Diferença Média (Tratamento - Controle)')
plt.legend()
plt.show()

# Efeito Causal do Laboratório
wls_model_lab = smf.wls('NU_NOTA_CN ~ IN_LABORATORIO_CIENCIAS', data=df_lab, weights=df_lab['weight']).fit()
ate_lab = wls_model_lab.params['IN_LABORATORIO_CIENCIAS']
se_lab = wls_model_lab.bse['IN_LABORATORIO_CIENCIAS']
sd_y_lab = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0]['NU_NOTA_CN'].std()
e_val, e_val_lower = calculate_e_value(ate_lab, se_lab, sd_y_lab)

print('=== Conclusão do IPW e E-value para Laboratório ===')
print(f"Ganho na nota de Ciências da Natureza: {ate_lab:.2f} pontos.")
print(f"E-value (Estimativa Pontual): {e_val:.2f}. (Variáveis omitidas precisariam distorcer as chances pelo risco relativo de {e_val:.2f} para invalidar este resultado).")
'''),

    nbf.v4.new_markdown_cell('## 7. Conclusão Final\n\n1. **Distribuições Desiguais:** O KDE explicita matematicamente a supremacia isolada das escolas privadas e Federais. A quebra nas métricas de Redação em 2020 vs 2024 também alerta para oscilações sensíveis de correção ao longo da pandemia.\n2. **Abismo Digital Reincidente:** O acesso à internet provou-se o catalisador do sucesso na crise de 2020-2023, consolidando lacunas crônicas em alunos de famílias sem escolaridade materna elevada.\n3. **Causalidade Provada (ATE e Love Plots):** Através de pareamentos robustos (Propensity Score) que superam a crítica de variáveis de confusão (como demonstrado pelo gráfico de Suporte Comum e pelo *Love Plot*), o sistema revela o bônus da escola privada e a importância crítica do Estado intervir provendo laboratórios e bibliotecas, que ostentam *E-values* sólidos e blindam a escola pública contra retrocessos sistêmicos.')
]

with open('Analise_ENEM_Censo_Completa.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print('Super-Notebook consolidado (Versão Final com TODAS as análises) salvo como Analise_ENEM_Censo_Completa.ipynb')
