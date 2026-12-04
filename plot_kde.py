import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    cols = ['TP_DEPENDENCIA_ADM_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
    df_list = []
    
    for chunk in pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', usecols=cols, chunksize=100000, low_memory=False, encoding='latin1'):
        chunk = chunk[chunk['TP_PRESENCA_MT'] == 1.0]
        chunk = chunk.dropna(subset=['NU_NOTA_MT', 'TP_DEPENDENCIA_ADM_ESC', 'NU_NOTA_REDACAO'])
        chunk = chunk[chunk['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])]
        df_list.append(chunk)
        
    df = pd.concat(df_list, ignore_index=True)
    df['Escola'] = df['TP_DEPENDENCIA_ADM_ESC'].map({2: 'Pública (Estadual)', 3: 'Pública (Municipal)', 4: 'Privada'})
    df['Tipo'] = df['TP_DEPENDENCIA_ADM_ESC'].apply(lambda x: 'Privada' if x == 4 else 'Pública')
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    sns.kdeplot(data=df, x='NU_NOTA_MT', hue='Tipo', fill=True, ax=axes[0], common_norm=False, alpha=0.5)
    axes[0].set_title('Distribuição de Notas - Matemática')
    axes[0].set_xlabel('Nota (Matemática)')
    axes[0].set_ylabel('Densidade')
    
    sns.kdeplot(data=df, x='NU_NOTA_REDACAO', hue='Tipo', fill=True, ax=axes[1], common_norm=False, alpha=0.5)
    axes[1].set_title('Distribuição de Notas - Redação')
    axes[1].set_xlabel('Nota (Redação)')
    axes[1].set_ylabel('Densidade')
    
    plt.tight_layout()
    plt.savefig('kde_scores.png', bbox_inches='tight')
    print("KDE plot saved as kde_scores.png")

if __name__ == "__main__":
    main()
