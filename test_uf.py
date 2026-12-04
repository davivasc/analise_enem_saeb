import pandas as pd
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=['SG_UF_PROVA'])
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['SG_UF_PROVA'])

df = pd.concat([df_part, df_res], axis=1)
df.columns = ['UF_PART', 'UF_RES']
print(f"Total de linhas: {len(df)}")
matches = (df['UF_PART'] == df['UF_RES']).sum()
print(f"Linhas onde as UFs batem: {matches}")
