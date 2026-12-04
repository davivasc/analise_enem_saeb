import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    print("Step 1: Data Loading & Memory Optimization")
    cols = ['TP_DEPENDENCIA_ADM_ESC', 'TP_LOCALIZACAO_ESC', 'SG_UF_ESC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO', 'TP_PRESENCA_MT']
    df_list = []
    
    # Load data in chunks
    for chunk in pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', sep=';', usecols=cols, chunksize=100000, low_memory=False, encoding='latin1'):
        # Step 2: Data Cleaning & Pre-processing
        # Filter 1: Keep only rows where TP_PRESENCA_MT == 1 (Present)
        chunk = chunk[chunk['TP_PRESENCA_MT'] == 1.0]
        
        # Filter 2: Remove rows with NaN in NU_NOTA_MT or TP_DEPENDENCIA_ADM_ESC
        chunk = chunk.dropna(subset=['NU_NOTA_MT', 'TP_DEPENDENCIA_ADM_ESC'])
        
        # Keep only control (2: State, 3: Municipal) and treatment (4: Private)
        chunk = chunk[chunk['TP_DEPENDENCIA_ADM_ESC'].isin([2, 3, 4])]
        df_list.append(chunk)
        
    df = pd.concat(df_list, ignore_index=True)
    
    # Binary Encoding: Create a column is_private where TP_DEPENDENCIA_ADM_ESC == 4 is 1, and 0 otherwise.
    df['is_private'] = (df['TP_DEPENDENCIA_ADM_ESC'] == 4).astype(int)
    
    # Drop rows with missing covariates
    df = df.dropna(subset=['SG_UF_ESC', 'TP_LOCALIZACAO_ESC'])
    
    print("Data loading and cleaning completed. Total rows:", len(df))
    
    print("Step 3: Causal Inference Model")
    # Fit a Logistic Regression to predict is_private based on SG_UF_ESC and TP_LOCALIZACAO_ESC.
    # We use statsmodels formula api.
    model_ps = smf.logit('is_private ~ C(SG_UF_ESC) + C(TP_LOCALIZACAO_ESC)', data=df).fit(disp=False)
    
    # Calculate propensity scores
    df['ps'] = model_ps.predict(df)
    
    # Clip Propensity Scores to avoid extreme weights
    df['ps'] = np.clip(df['ps'], 0.01, 0.99)
    
    # Calculate IPW weights: 1/PS for treated, 1/(1-PS) for control
    df['weight'] = np.where(df['is_private'] == 1, 1 / df['ps'], 1 / (1 - df['ps']))
    
    # Estimate Weighted Mean Difference for NU_NOTA_MT
    wls_model_mt = smf.wls('NU_NOTA_MT ~ is_private', data=df, weights=df['weight']).fit(cov_type='HC1')
    print("--- ATE for NU_NOTA_MT ---")
    print(wls_model_mt.summary())
    
    # Estimate Weighted Mean Difference for NU_NOTA_REDACAO
    df_redacao = df.dropna(subset=['NU_NOTA_REDACAO'])
    wls_model_redacao = smf.wls('NU_NOTA_REDACAO ~ is_private', data=df_redacao, weights=df_redacao['weight']).fit(cov_type='HC1')
    print("\n--- ATE for NU_NOTA_REDACAO ---")
    print(wls_model_redacao.summary())
    
    print("Step 4: Visualizations")
    # 1. Boxplots of NU_NOTA_MT by is_private
    plt.figure(figsize=(8, 6))
    sns.boxplot(x='is_private', y='NU_NOTA_MT', data=df)
    plt.title('Math Score by School Type\n(0: Public, 1: Private)')
    plt.xlabel('Is Private School')
    plt.ylabel('Math Score')
    plt.savefig('boxplot_mt.png', bbox_inches='tight')
    plt.close()
    
    # 2. Propensity Score distribution plot
    plt.figure(figsize=(8, 6))
    sns.histplot(data=df, x='ps', hue='is_private', element='step', stat='density', common_norm=False, bins=50)
    plt.title('Propensity Score Distribution by School Type (Common Support)')
    plt.xlabel('Propensity Score')
    plt.savefig('ps_dist.png', bbox_inches='tight')
    plt.close()
    
    # 3. Effect Size plot with Confidence Intervals
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Extract coefficients and confidence intervals
    coef_mt = wls_model_mt.params['is_private']
    ci_mt = wls_model_mt.conf_int().loc['is_private']
    err_mt = ci_mt[1] - coef_mt
    
    coef_redacao = wls_model_redacao.params['is_private']
    ci_redacao = wls_model_redacao.conf_int().loc['is_private']
    err_redacao = ci_redacao[1] - coef_redacao
    
    coefs = [coef_mt, coef_redacao]
    errs = [err_mt, err_redacao]
    labels = ['Math (NU_NOTA_MT)', 'Essay (NU_NOTA_REDACAO)']
    
    ax.errorbar(coefs, [0, 1], xerr=errs, fmt='o', capsize=5, markersize=8)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(labels)
    ax.set_title('Average Treatment Effect (ATE) of Private Schooling')
    ax.set_xlabel('Score Difference (Private - Public)')
    ax.axvline(0, color='k', linestyle='--')
    plt.savefig('effect_size.png', bbox_inches='tight')
    plt.close()

if __name__ == "__main__":
    main()
