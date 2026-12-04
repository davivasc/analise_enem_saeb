import json
import re

def summarize_notebook(file_path):
    print(f"\n========================================\nAnalyzing: {file_path}\n========================================")
    with open(file_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    print(f"Total cells: {len(cells)}")
    
    markdown_headers = []
    code_imports = []
    treatments = set()
    methods = set()
    models = []
    
    for idx, cell in enumerate(cells):
        cell_type = cell.get('cell_type')
        source = "".join(cell.get('source', []))
        
        if cell_type == 'markdown':
            # Extract headers
            headers = re.findall(r'^(#{1,4}\s+.+)$', source, re.MULTILINE)
            markdown_headers.extend(headers)
        elif cell_type == 'code':
            # Look for library imports
            if 'import ' in source or 'from ' in source:
                for line in source.split('\n'):
                    if 'import ' in line or 'from ' in line:
                        code_imports.append(line.strip())
            
            # Look for models, treatments, or specific causal methods
            if 'smf.logit' in source or 'LogisticRegression' in source:
                methods.add('Propensity Score / Logistic Regression')
            if 'sm.WLS' in source or 'smf.wls' in source or 'Weighted Least Squares' in source or 'WLS' in source:
                methods.add('Weighted Least Squares (WLS)')
            if 'MatchIt' in source or 'matching' in source or 'CausalModel' in source or 'match' in source.lower():
                # Let's see if there are matches
                if 'match' in source.lower() and ('propensity' in source.lower() or 'causal' in source.lower()):
                    methods.add('Matching / PSM')
            if 'did' in source.lower() or 'diferenças-em-diferenças' in source.lower() or 'diff-in-diff' in source.lower():
                methods.add('Difference-in-Differences (DiD)')
            if 'e-value' in source.lower() or 'evalue' in source.lower():
                methods.add('E-value Sensitivity Analysis')
                
            # Try to identify variables of interest
            # e.g., treatment variables
            treatment_keywords = ['treatment', 'tratado', 'tratamento', 'T = ', 'T =', 'treat =']
            for kw in treatment_keywords:
                if kw in source:
                    # extract line
                    lines = [line.strip() for line in source.split('\n') if kw in line]
                    for line in lines[:2]:
                        models.append(f"Line {idx}: {line}")

    print("\n--- Markdown Headers (Structure) ---")
    for header in markdown_headers[:20]:
        print(header)
    if len(markdown_headers) > 20:
        print(f"... and {len(markdown_headers) - 20} more headers.")
        
    print("\n--- Causal Methods Identified ---")
    for m in methods:
        print(f"  - {m}")
        
    print("\n--- Key Code Lines (Treatments & Models) ---")
    # Print unique lines or first few
    unique_models = list(set(models))[:15]
    for line in unique_models:
        print(f"  {line}")

if __name__ == '__main__':
    summarize_notebook('/Users/daviaraujo/Documents/UnB/tcc/Analise_Causal_SAEB_2023_Real_EM_executed.ipynb')
    summarize_notebook('/Users/daviaraujo/Documents/UnB/tcc/Analise_ENEM_Censo_Completa.ipynb')
