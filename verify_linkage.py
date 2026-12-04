import pandas as pd

# Carregando os códigos de escola do ENEM 2024
print("Lendo CO_ESCOLA do ENEM 2024...")
df_enem = pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', encoding='latin1', usecols=['CO_ESCOLA']).dropna()
enem_codes = set(df_enem['CO_ESCOLA'].unique())

# Carregando os códigos de entidade do CENSO 2024
print("Lendo CO_ENTIDADE do CENSO 2024...")
df_censo = pd.read_csv('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', sep=';', encoding='latin1', usecols=['CO_ENTIDADE']).dropna()
censo_codes = set(df_censo['CO_ENTIDADE'].unique())

# Verificando a interseção
intersecao = enem_codes.intersection(censo_codes)

print("\n=== RESULTADO DA VERIFICAÇÃO ===")
print(f"Total de códigos únicos no ENEM 2024: {len(enem_codes)}")
print(f"Total de códigos únicos no CENSO 2024: {len(censo_codes)}")
print(f"Total de códigos que BATEM em ambas as bases: {len(intersecao)}")

if len(intersecao) > 0:
    print(f"Percentual de escolas do ENEM encontradas no CENSO: {(len(intersecao)/len(enem_codes))*100:.2f}%")
    print("\nExemplo de códigos que batem:")
    print(list(intersecao)[:5])
else:
    print("ALERTA: NENHUM CÓDIGO BATEU. Provavelmente há máscaras ou formatos diferentes.")

