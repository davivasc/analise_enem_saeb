import pandas as pd

xls = pd.ExcelFile('MICRODADOS_SAEB_2023/DICIONÁRIO/Dicionario_Saeb_2023.xlsx')
df_prof = pd.read_excel(xls, 'TS_PROFESSOR', header=2)

qs = df_prof[df_prof['Variável'].astype(str).str.startswith('TX_Q')]

print("--- Questões sobre o Professor (TS_PROFESSOR) ---")
for _, row in qs.iterrows():
    desc = str(row['Descrição'])
    if any(word in desc.lower() for word in ['formação', 'graduação', 'pós', 'curso', 'licenciatura', 'especialização']):
        print(f"{row['Variável']}: {desc}")

