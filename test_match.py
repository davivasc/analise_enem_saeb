import pandas as pd
import numpy as np

part_cols = ['Q002', 'Q006', 'NU_INSCRICAO']
df_part = pd.read_csv('microdados_enem_2024/DADOS/PARTICIPANTES_2024.csv', sep=';', encoding='latin1', usecols=part_cols)
res_cols = ['NU_NOTA_MT', 'TP_PRESENCA_MT', 'TP_DEPENDENCIA_ADM_ESC', 'NU_SEQUENCIAL']
df_res = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=res_cols)

print(f"Linhas em Part: {len(df_part)}")
print(f"Linhas em Res: {len(df_res)}")

# Verifica se os IDs batem sequencialmente
print("\nVerificando IDs de inscricao (se existem e se correspondem):")
if 'NU_INSCRICAO' in df_part.columns and 'NU_SEQUENCIAL' in df_res.columns:
    print(df_part['NU_INSCRICAO'].head())
    print(df_res['NU_SEQUENCIAL'].head())

