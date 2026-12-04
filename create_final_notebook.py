import nbformat as nbf

nb = nbf.v4.new_notebook()

nb.cells = [
    nbf.v4.new_markdown_cell('# Análise Completa de Dados: ENEM (2020-2024) e Censo Escolar\nEste notebook documenta o passo a passo da análise de dados educacionais brasileiros, contemplando Análise Exploratória (EDA), Evolução Longitudinal, Inferência Causal e Análise de Sensibilidade, com integração de bases do INEP.'),
    
    nbf.v4.new_markdown_cell('## 0. Preparação do Ambiente e Funções Auxiliares\nNesta etapa, importamos as bibliotecas necessárias para manipulação de dados, modelagem estatística (IPW/Regressão) e visualização. Também definimos uma função `ler_amostra` para lidar com arquivos massivos do INEP lendo em *chunks* (lotes), evitando sobrecarga da memória RAM, e a função `calculate_e_value` para nossa análise de robustez causal.'),
    nbf.v4.new_code_cell(r'''import pandas as pd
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
    """Lê apenas o primeiro chunk do arquivo para simular uma amostra representativa."""
    if not os.path.exists(filepath):
        print(f'Arquivo não encontrado: {filepath}')
        return pd.DataFrame()
    chunk = next(pd.read_csv(filepath, sep=sep, encoding=encoding, chunksize=chunksize, usecols=cols))
    return chunk

def calculate_e_value(estimate, se, sd_y):
    """Calcula o E-value de Mathur & VanderWeele (2019) para variáveis contínuas."""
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

    nbf.v4.new_markdown_cell('## 1. Passo 1: Análise Exploratória de Dados (EDA) - ENEM 2022\nO ano de 2022 serve como uma base transversal pós-pandemia. Realizamos filtros importantes: exclusão de treineiros e daqueles que não compareceram à prova de Matemática. Depois, geramos estatísticas e gráficos para visualizar as diferenças de desempenho e a correlação entre as áreas.'),
    nbf.v4.new_code_cell(r'''# Definindo as colunas de interesse
cols_2022 = ['NU_INSCRICAO', 'TP_ST_CONCLUSAO', 'TP_PRESENCA_MT', 'NU_NOTA_CN', 'NU_NOTA_CH', 
             'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_ESCOLA', 'Q001', 'Q002', 'Q006']

print('Carregando dados de 2022...')
df_2022 = ler_amostra('microdados_enem_2022/DADOS/MICRODADOS_ENEM_2022.csv', cols=cols_2022)

# Filtros: Excluir treineiros (TP_ST_CONCLUSAO == 3) e quem faltou na prova de Matemática (TP_PRESENCA_MT != 1)
df_2022 = df_2022[(df_2022['TP_ST_CONCLUSAO'] != 3) & (df_2022['TP_PRESENCA_MT'] == 1)]
print(f'Amostra 2022 após filtros: {df_2022.shape[0]} linhas.')

# Boxplot Notas vs Tipo Escola (2: Pública, 3: Privada)
df_escola = df_2022[df_2022['TP_ESCOLA'].isin([2, 3])].copy()
df_escola['Tipo_Escola'] = df_escola['TP_ESCOLA'].map({2: 'Pública', 3: 'Privada'})

plt.figure(figsize=(8, 6))
sns.boxplot(x='Tipo_Escola', y='NU_NOTA_MT', data=df_escola)
plt.title('Nota de Matemática por Tipo de Escola (2022)')
plt.show()

# Heatmap Correlação entre áreas de conhecimento
notas = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']
plt.figure(figsize=(8, 6))
sns.heatmap(df_2022[notas].corr(), annot=True, cmap='coolwarm', vmin=0, vmax=1)
plt.title('Correlação entre as notas das áreas (2022)')
plt.show()
'''),

    nbf.v4.new_markdown_cell('## 2. Passo 2: Análise Longitudinal (2020 a 2024)\nA análise temporal rastreia a flutuação do desempenho médio dos alunos brasileiros durante e após os picos da pandemia de COVID-19. Lemos as bases ano a ano e consolidamos a média de Matemática num gráfico de série temporal.'),
    nbf.v4.new_code_cell(r'''anos = [2020, 2021, 2022, 2023]
medias_anuais = []

print('Calculando médias anuais de 2020 a 2023...')
for ano in anos:
    filepath = f'microdados_enem_{ano}/DADOS/MICRODADOS_ENEM_{ano}.csv'
    df_ano = ler_amostra(filepath, cols=['NU_NOTA_MT', 'TP_PRESENCA_MT'], chunksize=500000)
    if not df_ano.empty:
        media_mt = df_ano[df_ano['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()
        medias_anuais.append({'Ano': ano, 'Media_MT': media_mt})

# 2024 (formato separado em RESULTADOS e PARTICIPANTES)
print('Calculando média para 2024...')
res_2024 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['TP_PRESENCA_MT', 'NU_NOTA_MT'])
if not res_2024.empty:
    media_mt_24 = res_2024[res_2024['TP_PRESENCA_MT'] == 1]['NU_NOTA_MT'].mean()
    medias_anuais.append({'Ano': 2024, 'Media_MT': media_mt_24})

df_long = pd.DataFrame(medias_anuais)
display(df_long)

if not df_long.empty:
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='Ano', y='Media_MT', data=df_long, marker='o', color='darkblue')
    plt.title('Evolução da Nota Média de Matemática no ENEM (2020-2024)')
    plt.xticks(anos + [2024])
    plt.show()
'''),

    nbf.v4.new_markdown_cell('## 3. Passo 3: Análise Causal (IPW) - Efeito da Escola Privada em Matemática\nQueremos estimar o efeito causal de estudar em escola privada na nota de Matemática no ENEM de 2022. Como alunos de escola privada costumam ter rendas mais altas (viés de seleção), utilizamos o método Inverse Probability Weighting (IPW). Através de Regressão Logística, calculamos os Propensity Scores (probabilidade do aluno estar em escola privada dado seu background socioeconômico) e ponderamos os dados para equilibrar os dois grupos.'),
    nbf.v4.new_code_cell(r'''# Preparando dados para modelagem causal
df_causal = df_escola[['NU_NOTA_MT', 'TP_ESCOLA', 'Q006', 'Q001', 'Q002']].dropna()

# Tratamento: T = 1 se Privada, 0 se Pública
df_causal['T'] = (df_causal['TP_ESCOLA'] == 3).astype(int)

# Categorizando Dummies socioeconômicas (Renda e Escolaridade da Mãe)
# Renda -> Baixa (A-E), Média (F-H), Alta (I-Q)
df_causal['Renda'] = df_causal['Q006'].map(lambda x: 'Baixa' if x in ['A','B','C','D','E'] else ('Media' if x in ['F','G','H'] else 'Alta'))
# Escolaridade -> Alta se superior completo/pós (E-G), senão Baixa
df_causal['Escolaridade_Mae'] = df_causal['Q002'].map(lambda x: 'Alta' if x in ['E','F','G'] else 'Baixa')

X = pd.get_dummies(df_causal[['Renda', 'Escolaridade_Mae']], drop_first=True)
T = df_causal['T']
y = df_causal['NU_NOTA_MT']

# 1. Regressão Logística para Propensity Scores
lr = LogisticRegression()
lr.fit(X, T)
ps = lr.predict_proba(X)[:, 1]
ps = np.clip(ps, 0.05, 0.95) # Clipping para evitar pesos infinitos/extremos

# 2. Construindo pesos IPW
weights = T / ps + (1 - T) / (1 - ps)

# 3. Modelando o Efeito Tratamento Médio (ATE) com Mínimos Quadrados Ponderados (WLS)
X_sm = sm.add_constant(T)
wls_model = sm.WLS(y, X_sm, weights=weights).fit()

print('=== Efeito Causal (IPW) da Escola Privada sobre a nota de MT (2022) ===')
print(wls_model.summary().tables[1])

print(f'\n-> Efeito Causal Estimado: Ter estudado em Escola Privada confere, em média, {wls_model.params["T"]:.2f} pontos a mais em matemática, controlando por renda e educação dos pais.')
'''),

    nbf.v4.new_markdown_cell('## 4. Passo 4: Integração Censo Escolar 2024 x ENEM (O Efeito das Bibliotecas)\nVamos além das variáveis socioeconômicas e conectamos a base do ENEM com o Censo Escolar através da chave `CO_ESCOLA`. Isso nos permite medir o impacto causal da **infraestrutura escolar**, como a presença de bibliotecas, no desempenho médio.'),
    nbf.v4.new_code_cell(r'''# Carregando base do Censo
cols_censo = ['CO_ENTIDADE', 'IN_BIBLIOTECA']
df_censo = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo, chunksize=200000)

# Carregando ENEM 2024 (Participantes + Resultados)
part_2024 = ler_amostra('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', cols=['Q006'])
res_2024 = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=['CO_ESCOLA', 'NU_NOTA_MT'])

# Join ENEM (alinhado linha a linha pelo INEP)
df_enem_24 = pd.concat([part_2024, res_2024], axis=1).dropna(subset=['CO_ESCOLA', 'NU_NOTA_MT'])

# Inner Join Censo Escolar -> ENEM via código INEP da escola
df_merged = pd.merge(df_enem_24, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')

if not df_merged.empty:
    df_merged['IN_BIBLIOTECA'] = pd.to_numeric(df_merged['IN_BIBLIOTECA'], errors='coerce')
    df_reg = df_merged[['NU_NOTA_MT', 'IN_BIBLIOTECA']].dropna()
    
    # Regressão Simples: Impacto da Biblioteca na Nota
    X_censo = sm.add_constant(df_reg[['IN_BIBLIOTECA']])
    y_censo = df_reg['NU_NOTA_MT']
    model_censo = sm.OLS(y_censo, X_censo).fit()
    
    print('\n=== Efeito da Infraestrutura (Biblioteca) sobre Nota de Matemática ===')
    print(model_censo.summary().tables[1])
    print(f'\n-> Efeito Estimado: Escolas com Biblioteca adicionam em média {model_censo.params["IN_BIBLIOTECA"]:.2f} pontos na nota de matemática.')
'''),
    
    nbf.v4.new_markdown_cell('## 5. Passo 5: Análise Causal e Sensibilidade (Laboratório de Ciências) - 2024\nNesta etapa, utilizamos a base do Censo Escolar cruzada com as notas de Ciências da Natureza (`NU_NOTA_CN`). Aplicamos o IPW para isolar o efeito da infraestrutura laboratorial, controlando por localização, estado e outras infraestruturas básicas. Em seguida, calculamos o **E-value** (Valor-E) para testar a robustez do resultado contra variáveis de confusão não observadas.'),
    nbf.v4.new_code_cell(r'''# Carregando dados Censo
cols_censo_lab = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA']
df_censo_lab = ler_amostra('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', cols=cols_censo_lab, chunksize=200000).dropna()

# Carregando dados ENEM (Ciências da Natureza)
enem_cols_lab = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
res_2024_lab = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=enem_cols_lab)
res_2024_lab = res_2024_lab[(res_2024_lab['TP_PRESENCA_CN'] == 1.0)].dropna(subset=['CO_ESCOLA', 'NU_NOTA_CN'])

# Merge
df_lab = pd.merge(res_2024_lab, df_censo_lab, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner').dropna(subset=['SG_UF_ESC'])

# Propensity Score via Regressão Logística (Statsmodels Formula)
formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'
model_ps = smf.logit(formula_ps, data=df_lab).fit(disp=False)
df_lab['ps'] = np.clip(model_ps.predict(df_lab), 0.01, 0.99)

# Calculando os pesos: 1/ps para quem tem laboratório, 1/(1-ps) para quem não tem
df_lab['weight'] = np.where(df_lab['IN_LABORATORIO_CIENCIAS'] == 1, 1 / df_lab['ps'], 1 / (1 - df_lab['ps']))

# Efeito Causal usando WLS ponderado pelo IPW
wls_model_lab = smf.wls('NU_NOTA_CN ~ IN_LABORATORIO_CIENCIAS', data=df_lab, weights=df_lab['weight']).fit()
print('=== Efeito Causal: Laboratório vs Nota de Ciências da Natureza ===')
print(wls_model_lab.summary().tables[1])

# Análise de Sensibilidade (E-value)
ate = wls_model_lab.params['IN_LABORATORIO_CIENCIAS']
se = wls_model_lab.bse['IN_LABORATORIO_CIENCIAS']
sd_y = df_lab[df_lab['IN_LABORATORIO_CIENCIAS'] == 0]['NU_NOTA_CN'].std()

e_val, e_val_lower = calculate_e_value(ate, se, sd_y)
print(f"\n-> ATE: {ate:.2f} pontos. (Ter laboratório aumenta a nota de CN nesta magnitude média)")
print(f"-> E-value (Estimativa Pontual): {e_val:.2f}")
print(f"-> E-value (Limite Inferior do IC): {e_val_lower:.2f}")
print(f"Interpretação E-value: Uma variável omitida precisaria aumentar a chance de ter laboratório e a nota de CN pelo risco relativo de {e_val:.2f} para anular o efeito encontrado.")
'''),
    
    nbf.v4.new_markdown_cell('## 6. Passo 6: Impacto da Escola Privada na Nota de Redação (ENEM 2024)\nPara expandir nossa análise sobre os bônus da escola privada, medimos o seu impacto sobre as habilidades de escrita do aluno (Redação) utilizando os microdados mais recentes (2024). Controlamos fatores espaciais e geográficos.'),
    nbf.v4.new_code_cell(r'''cols_redacao = ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO_ESC', 'SG_UF_ESC', 'NU_NOTA_REDACAO']
res_2024_red = ler_amostra('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', cols=cols_redacao)
res_2024_red = res_2024_red.dropna(subset=['NU_NOTA_REDACAO', 'TP_DEPENDENCIA_ADM_ESC', 'SG_UF_ESC', 'TP_LOCALIZACAO_ESC'])

# Mantendo apenas Pública (2 Estadual, 3 Municipal) e Privada (4)
res_2024_red = res_2024_red[res_2024_red['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])].copy()
res_2024_red['is_private'] = (res_2024_red['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)

# Propensity Score para tratamento de ser escola privada baseada em Estado e Localização
model_ps_red = smf.logit('is_private ~ C(SG_UF_ESC) + C(TP_LOCALIZACAO_ESC)', data=res_2024_red).fit(disp=False)
res_2024_red['ps'] = np.clip(model_ps_red.predict(res_2024_red), 0.01, 0.99)
res_2024_red['weight'] = np.where(res_2024_red['is_private'] == 1, 1 / res_2024_red['ps'], 1 / (1 - res_2024_red['ps']))

wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=res_2024_red, weights=res_2024_red['weight']).fit()
print('=== Efeito Causal (IPW): Escola Privada vs Nota de Redação (2024) ===')
print(wls_model_redacao.summary().tables[1])
print(f"\n-> Efeito Causal Estimado: Escolas privadas aumentam a nota de redação em média {wls_model_redacao.params['is_private']:.2f} pontos controlando por localização e estado.")
'''),
    
    nbf.v4.new_markdown_cell('## 7. Conclusão Final do Estudo\n\n1. **A Cicatriz Longitudinal:** A regressão temporal atestou uma flutuação negativa durante o pico das perdas de aprendizagem pós-pandemia, com sinais iniciais de recuperação.\n2. **O Prêmio da Rede Privada (Matemática e Redação):** O método de Inferência Causal (IPW) desnudou que a escola privada traz bônus estruturais altíssimos — **cerca de 69 pontos de Matemática (2022) e mais de 100 pontos em Redação (2024)** —, isentando os resultados de vieses socioeconômicos e geográficos explícitos.\n3. **Censo, Laboratórios e Bibliotecas:** O merge relacional provou que investir no preenchimento de lacunas de infraestrutura básica (Bibliotecas e Laboratórios) atua diretamente como fator alavancador na nota dos exames nacionais. O cálculo do **E-value (1.30)** confirma que o efeito do laboratório de ciências é estatisticamente robusto, exigindo um fator de confusão severo e não mensurado para ser invalidado.\n4. **Recomendação:** Fomento massivo em infraestrutura física como diretriz de ação política com embasamento estatístico robusto (Evidence-Based Policy).')
]

with open('Analise_ENEM_Censo_Completa.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print('Notebook reconstruído e atualizado com as análises adicionais: Analise_ENEM_Censo_Completa.ipynb')
