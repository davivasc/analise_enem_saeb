import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

def ler_amostra(filepath, cols):
    return pd.read_csv(filepath, sep=';', encoding='latin1', usecols=cols)

# Q019: Tem empregada mensalista? (A=Não, B,C,D=Sim) -> Proxy forte para "Tempo Livre" do aluno
# Q010: Tem carro? (A=Não) -> Proxy de Mobilidade Urbana/Fadiga de transporte
# TP_ST_CONCLUSAO: 1=Já concluiu, 2=Conclui em 2023, 3=Conclui após 2023 (Treineiros) -> Análise do "Custo de ser recém-formado vs Tentar de novo"

df = ler_amostra('microdados_enem_2023/DADOS/MICRODADOS_ENEM_2023.csv', cols=['NU_NOTA_MT', 'TP_PRESENCA_MT', 'Q006', 'Q002', 'TP_ESCOLA', 'Q019', 'Q010', 'TP_ST_CONCLUSAO', 'TP_FAIXA_ETARIA'])
df = df[df['TP_PRESENCA_MT'] == 1].dropna()

renda_map = {'A':1,'B':2,'C':3,'D':4,'E':5,'F':6,'G':7,'H':8,'I':9,'J':10,'K':11,'L':12,'M':13,'N':14,'O':15,'P':16,'Q':17}
df['Renda_Num'] = df['Q006'].map(renda_map)
df['MAE_SUPERIOR'] = df['Q002'].map(lambda x: 1 if x in ['F','G'] else 0)
df['ESCOLA_PRIVADA'] = (df['TP_ESCOLA'] == 3).astype(int)

df = df.sample(n=200000, random_state=42)

print("\n--- TESTE 1: O PREÇO DO TRANSPORTE PÚBLICO (MOBILIDADE/CARRO) ---")
# Comparando classe média-baixa: quem tem 1 carro vs quem depende de transporte público (Q010)
df_carro = df[df['Q006'].isin(['C', 'D', 'E'])].copy()
df_carro['TEM_CARRO'] = (df_carro['Q010'] != 'A').astype(int)
if df_carro['TEM_CARRO'].nunique() > 1:
    model_ps_carro = smf.logit('TEM_CARRO ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_carro).fit(disp=False)
    df_carro['ps'] = np.clip(model_ps_carro.predict(df_carro), 0.05, 0.95)
    df_carro['weight'] = np.where(df_carro['TEM_CARRO'] == 1, 1/df_carro['ps'], 1/(1-df_carro['ps']))
    wls_carro = smf.wls('NU_NOTA_MT ~ TEM_CARRO', data=df_carro, weights=df_carro['weight']).fit()
    print(f"Bônus de ter Carro (MT): {wls_carro.params['TEM_CARRO']:.2f} pontos")

print("\n--- TESTE 2: O PRIVILÉGIO DO TEMPO LIVRE (EMPREGADA DOMÉSTICA) ---")
# Classe média-alta e alta (rendas F a Q): Quem tem funcionário em casa (Q019 != A) vs quem não tem
df_emp = df[df['Renda_Num'] >= 6].copy()
df_emp['TEM_EMPREGADA'] = (df_emp['Q019'] != 'A').astype(int)
if df_emp['TEM_EMPREGADA'].nunique() > 1:
    model_ps_emp = smf.logit('TEM_EMPREGADA ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_emp).fit(disp=False)
    df_emp['ps'] = np.clip(model_ps_emp.predict(df_emp), 0.05, 0.95)
    df_emp['weight'] = np.where(df_emp['TEM_EMPREGADA'] == 1, 1/df_emp['ps'], 1/(1-df_emp['ps']))
    wls_emp = smf.wls('NU_NOTA_MT ~ TEM_EMPREGADA', data=df_emp, weights=df_emp['weight']).fit()
    print(f"Bônus do Tempo Livre / Empregada (MT): {wls_emp.params['TEM_EMPREGADA']:.2f} pontos")

print("\n--- TESTE 3: O EFEITO 'GAP YEAR' (ALUNO FRESCO VS VETERANO) ---")
# Comparar quem está no 3o ano do Ensino Médio (TP_ST_CONCLUSAO=2) vs quem já concluiu há anos (TP_ST_CONCLUSAO=1 e Idade > 19)
# Isso testa se a escola prepara bem de primeira ou se o aluno precisa de anos de cursinho pra pontuar.
df_idade = df.copy()
# Criando a variável "Cursinho/Veterano": Já terminou a escola há tempo e está tentando de novo.
df_idade['VETERANO'] = ((df_idade['TP_ST_CONCLUSAO'] == 1) & (df_idade['TP_FAIXA_ETARIA'] >= 3)).astype(int)
# Mantendo só os concluintes do ano (0) e os Veteranos (1)
df_idade = df_idade[(df_idade['TP_ST_CONCLUSAO'] == 2) | (df_idade['VETERANO'] == 1)]
if df_idade['VETERANO'].nunique() > 1:
    model_ps_vet = smf.logit('VETERANO ~ Renda_Num + MAE_SUPERIOR + ESCOLA_PRIVADA', data=df_idade).fit(disp=False)
    df_idade['ps'] = np.clip(model_ps_vet.predict(df_idade), 0.05, 0.95)
    df_idade['weight'] = np.where(df_idade['VETERANO'] == 1, 1/df_idade['ps'], 1/(1-df_idade['ps']))
    wls_vet = smf.wls('NU_NOTA_MT ~ VETERANO', data=df_idade, weights=df_idade['weight']).fit()
    print(f"Bônus do 'Veterano/Cursinho' frente ao Aluno de 3o ano: {wls_vet.params['VETERANO']:.2f} pontos")

