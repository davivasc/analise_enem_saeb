import pandas as pd
xls = pd.ExcelFile('MICRODADOS_SAEB_2023/DICIONÁRIO/Dicionario_Saeb_2023.xlsx')

def get_q(sheet):
    df = pd.read_excel(xls, sheet, header=2)
    qs = df[df['Variável'].astype(str).str.startswith('TX_RESP_Q')]
    print(f"\n--- {sheet} ---")
    for _, row in qs.head(30).iterrows():
        print(f"{row['Variável']}: {row['Descrição']}")

get_q('TS_ALUNO_9EF')
get_q('TS_DIRETOR')
get_q('TS_ESCOLA')
