import pandas as pd

cols_censo = ['CO_ENTIDADE', 'QT_MAT_MED', 'QT_DOC_MED', 'TP_DEPENDENCIA']
censo_path = 'microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv'
df_censo = pd.read_csv(censo_path, sep=';', encoding='latin1', usecols=cols_censo)
df_censo = df_censo[df_censo['QT_MAT_MED'] > 0]
df_censo['QT_MAT_MED'] = pd.to_numeric(df_censo['QT_MAT_MED'], errors='coerce')
df_censo['QT_DOC_MED'] = pd.to_numeric(df_censo['QT_DOC_MED'], errors='coerce')
df_censo = df_censo[(df_censo['QT_DOC_MED'] > 0)].dropna()
df_censo['ALUNO_POR_PROF'] = df_censo['QT_MAT_MED'] / df_censo['QT_DOC_MED']
df_censo['SUPERLOTADA'] = (df_censo['ALUNO_POR_PROF'] > 35).astype(int)
df_censo['Escola_Privada'] = (df_censo['TP_DEPENDENCIA'] == 4).astype(int)

print(pd.crosstab(df_censo['Escola_Privada'], df_censo['SUPERLOTADA']))
