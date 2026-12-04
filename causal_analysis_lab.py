import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_e_value(estimate, se, sd_y):
    # Mathur & VanderWeele (2019) approximation for continuous outcomes
    d = abs(estimate) / sd_y
    se_d = se / sd_y
    # E-value for the point estimate
    e_value = np.exp(0.91 * d) + np.sqrt(np.exp(1.82 * d) - 1)
    
    # E-value for the lower limit of the CI (assuming 95% CI)
    lower_d = d - 1.96 * se_d
    if lower_d > 0:
        e_value_lower = np.exp(0.91 * lower_d) + np.sqrt(np.exp(1.82 * lower_d) - 1)
    else:
        e_value_lower = 1.0
        
    return e_value, e_value_lower

def main():
    print("Step 1: Loading Censo Data")
    censo_cols = ['CO_ENTIDADE', 'IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 
                  'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA']
    
    # Load Censo Data
    df_censo = pd.read_csv('microdados_censo_escolar_2024/dados/microdados_ed_basica_2024.csv', 
                           sep=';', usecols=censo_cols, encoding='latin1', low_memory=False)
    
    # Drop rows where treatment or covariates are missing in Censo
    df_censo = df_censo.dropna(subset=['IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 
                                       'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL', 'TP_DEPENDENCIA'])
    
    # Filter valid binary/categorical values if necessary (e.g. IN_LABORATORIO_CIENCIAS in [0, 1])
    for col in ['IN_LABORATORIO_CIENCIAS', 'IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']:
        df_censo = df_censo[df_censo[col].isin([0, 1])]
        
    print(f"Loaded {len(df_censo)} schools from Censo.")
    
    print("Step 2: Loading ENEM Data and Merging")
    enem_cols = ['CO_ESCOLA', 'SG_UF_ESC', 'NU_NOTA_CN', 'TP_PRESENCA_CN', 'TP_DEPENDENCIA_ADM_ESC']
    
    df_merged_list = []
    total_enem_students = 0
    
    # Process ENEM in chunks and merge
    for chunk in pd.read_csv('microdados_enem_2024/DADOS/RESULTADOS_2024.csv', 
                             sep=';', usecols=enem_cols, chunksize=100000, 
                             encoding='latin1', low_memory=False):
        
        total_enem_students += len(chunk)
        # Filter for present students with valid scores and valid school code
        chunk = chunk[(chunk['TP_PRESENCA_CN'] == 1.0) & chunk['NU_NOTA_CN'].notna() & chunk['CO_ESCOLA'].notna()]
        
        # Merge with Censo
        merged_chunk = pd.merge(chunk, df_censo, left_on='CO_ESCOLA', right_on='CO_ENTIDADE', how='inner')
        df_merged_list.append(merged_chunk)
        
    df = pd.concat(df_merged_list, ignore_index=True)
    
    print("--- Matching Report ---")
    print(f"Total students evaluated in ENEM chunks: {total_enem_students}")
    print(f"Total students successfully matched with valid Censo school data: {len(df)}")
    num_schools = df['CO_ESCOLA'].nunique()
    print(f"Total unique schools matched: {num_schools}")
    
    # Drop rows with missing SG_UF_ESC
    df = df.dropna(subset=['SG_UF_ESC'])
    
    print("Step 3: Calculating Propensity Scores")
    # Logistic Regression: IN_LABORATORIO_CIENCIAS ~ Covariates
    formula_ps = 'IN_LABORATORIO_CIENCIAS ~ C(SG_UF_ESC) + C(TP_DEPENDENCIA) + IN_INTERNET_APRENDIZAGEM + IN_BIBLIOTECA + IN_AGUA_POTAVEL'
    model_ps = smf.logit(formula_ps, data=df).fit(disp=False)
    
    df['ps'] = model_ps.predict(df)
    
    # Clip PS
    df['ps'] = np.clip(df['ps'], 0.01, 0.99)
    
    # Calculate IPW weights
    # Treated: W=1 -> weight = 1/PS
    # Control: W=0 -> weight = 1/(1-PS)
    df['weight'] = np.where(df['IN_LABORATORIO_CIENCIAS'] == 1, 1 / df['ps'], 1 / (1 - df['ps']))
    
    print("Step 4: Covariate Balance (Love Plot Data)")
    covariates = ['IN_INTERNET_APRENDIZAGEM', 'IN_BIBLIOTECA', 'IN_AGUA_POTAVEL']
    balance_data = []
    
    for cov in covariates:
        # Unweighted means
        mean_treat_unw = df[df['IN_LABORATORIO_CIENCIAS'] == 1][cov].mean()
        mean_ctrl_unw = df[df['IN_LABORATORIO_CIENCIAS'] == 0][cov].mean()
        diff_unw = mean_treat_unw - mean_ctrl_unw
        
        # Weighted means
        mean_treat_w = np.average(df[df['IN_LABORATORIO_CIENCIAS'] == 1][cov], weights=df[df['IN_LABORATORIO_CIENCIAS'] == 1]['weight'])
        mean_ctrl_w = np.average(df[df['IN_LABORATORIO_CIENCIAS'] == 0][cov], weights=df[df['IN_LABORATORIO_CIENCIAS'] == 0]['weight'])
        diff_w = mean_treat_w - mean_ctrl_w
        
        balance_data.append({'Covariate': cov, 'Unweighted Difference': diff_unw, 'Weighted Difference': diff_w})
        
    df_balance = pd.DataFrame(balance_data)
    
    # Plotting Covariate Balance
    plt.figure(figsize=(8, 5))
    plt.plot(df_balance['Unweighted Difference'], df_balance['Covariate'], 'bo', label='Unweighted')
    plt.plot(df_balance['Weighted Difference'], df_balance['Covariate'], 'ro', label='Weighted (IPW)')
    plt.axvline(0, color='k', linestyle='--')
    plt.title('Covariate Balance (Love Plot)')
    plt.xlabel('Mean Difference (Treated - Control)')
    plt.legend()
    plt.savefig('love_plot_lab.png', bbox_inches='tight')
    plt.close()
    
    print("Step 5: Causal Effect Estimation (Weighted OLS with Clustered SE)")
    # Weighted OLS. We use cov_type='cluster' and provide the cluster groups.
    wls_model = smf.wls('NU_NOTA_CN ~ IN_LABORATORIO_CIENCIAS', data=df, weights=df['weight']).fit(
        cov_type='cluster', cov_kwds={'groups': df['CO_ESCOLA']}
    )
    
    print("\n--- Causal Result ---")
    print(wls_model.summary())
    
    ate = wls_model.params['IN_LABORATORIO_CIENCIAS']
    se = wls_model.bse['IN_LABORATORIO_CIENCIAS']
    sd_y = df[df['IN_LABORATORIO_CIENCIAS'] == 0]['NU_NOTA_CN'].std()
    
    e_val, e_val_lower = calculate_e_value(ate, se, sd_y)
    
    print("\n--- Sensitivity Analysis ---")
    print(f"Estimated ATE: {ate:.2f} points")
    print(f"Standard Deviation of Outcome (Control): {sd_y:.2f}")
    print(f"E-value (Point Estimate): {e_val:.2f}")
    print(f"E-value (Lower CI bound): {e_val_lower:.2f}")
    
    print("\n--- Discussion ---")
    print("The ATE shows the average increase in the Natural Sciences score attributable to having a science laboratory, adjusting for school administrative type, state, and other basic infrastructures like internet, library, and potable water.")
    print("Menezes Filho (2007) and other authors have pointed out that while physical infrastructure matters, its effect on student performance is often smaller compared to teacher quality or pedagogical practices. However, science laboratories specifically provide hands-on experience which is crucial for Natural Sciences.")
    print(f"An E-value of {e_val:.2f} means that an unobserved confounder (like average family income of the school's students, or teacher quality) would need to be associated with both the presence of a laboratory and the science score by a risk ratio of {e_val:.2f} each, above and beyond the measured covariates, to explain away the estimated effect.")

if __name__ == "__main__":
    main()
