---
name: enem-notebook-enhancer
description: "Analyzes, evaluates, improves, and adds statistical estimates/graphs to the Analise_ENEM_Censo_Completa.ipynb notebook. Use when needing to audit causal inference models (IPW/DiD), enhance data visualizations, or improve econometric narratives in the TCC."
---

# ENEM Notebook Enhancer

This skill equips the agent with procedural knowledge and expert guidelines to analyze, evaluate, improve, and extend the main TCC notebook (`Analise_ENEM_Censo_Completa.ipynb`). It ensures the highest standards of Econometrics and Data Visualization are applied.

## Core Workflows

When asked to analyze or improve the notebook, follow these steps:

### 1. Evaluate Statistical Robustness
- **Review Causal Models:** For IPW (Inverse Probability Weighting), OLS, Logit, and DiD models, check if control variables are logically sound and sufficient to block confounding paths.
- **Check Significance:** Ensure that models have appropriate statistical significance extraction (e.g., extracting p-values and confidence intervals using `wls.pvalues` and `wls.conf_int()`).
- **Assess Multicollinearity:** Verify if the `Singular Matrix` handling is robust (e.g., using try-except to drop highly correlated controls).

### 2. Suggest and Implement Improvements
- **Add Estimates:** If a model only prints the coefficient (ATE), write code to also print its 95% Confidence Interval and p-value.
- **Improve Narrative:** Re-write the Markdown cells surrounding the code to ensure the tone is academic, precise, and connects the findings directly to sociological or economic theories (e.g., Pierre Bourdieu's Cultural Capital, Digital Divide, Peer Effects).

### 3. Generate Visualizations
When asked to add graphs, prefer using Seaborn and Matplotlib to create:
- **Coefficient Forest Plots:** To summarize the ATEs of different analyses in a single chart.
- **Love Plots / Balance Plots:** To demonstrate that IPW successfully balanced the covariates between treatment and control groups.
- **DiD Event Study Plots / Pointplots:** To visualize parallel trends and the post-treatment shock (e.g., 2019 vs 2022).

## Best Practices
- **Data Safety:** Do not overwrite the main file without user consent. Instead, write new proposed Python blocks and ask the user if they should be inserted.
- **Statsmodels over Sklearn:** For causal inference, strictly use `statsmodels.formula.api` (smf.wls, smf.logit, smf.ols) rather than `sklearn`, as `statsmodels` provides essential robust standard errors (`cov_type='HC1'`) and p-values out-of-the-box.
- **Context Management:** When reading the notebook to evaluate a specific section, use targeted reads (`start_line` and `end_line`) to conserve the context window.