import pandas as pd

xls = pd.ExcelFile('MICRODADOS_SAEB_2023/DICIONÁRIO/Dicionario_Saeb_2023.xlsx')

def search_sheet(sheet_name, keywords):
    df = pd.read_excel(xls, sheet_name, header=2)
    print(f"\n--- {sheet_name} ---")
    if 'Descrição' in df.columns:
        desc_df = df[['Variável', 'Descrição']].dropna()
        for kw in keywords:
            matches = desc_df[desc_df['Descrição'].str.contains(kw, case=False, na=False)]
            if not matches.empty:
                print(f"Matches for '{kw}':")
                for _, row in matches.iterrows():
                    print(f"  {row['Variável']}: {row['Descrição']}")

# Search Aluno 9EF
search_sheet('TS_ALUNO_9EF', ['sexo', 'gênero', 'mãe', 'trabalh', 'computador', 'internet', 'creche', 'pré-escola', 'profici'])

# Search Escola
search_sheet('TS_ESCOLA', ['laboratório', 'ciências', 'diretor', 'formação', 'inse', 'socio', 'localização', 'dependência'])

# Search Diretor
search_sheet('TS_DIRETOR', ['cargo', 'eleição', 'processo seletivo', 'indicação'])
