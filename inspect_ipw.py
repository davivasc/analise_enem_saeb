import json

def extract_ipw_code(file_path):
    print(f"\n========================================\nIPW Code in: {file_path}\n========================================")
    with open(file_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    
    ipw_code_blocks = []
    
    for idx, cell in enumerate(cells):
        cell_type = cell.get('cell_type')
        source = "".join(cell.get('source', []))
        
        if cell_type == 'code':
            # Check if this cell contains IPW calculations or WLS estimation
            if 'w_i =' in source or 'weight' in source or 'smf.wls' in source or 'Propensity Score' in source or 'trimming' in source:
                ipw_code_blocks.append((idx, source))
                
    print(f"Found {len(ipw_code_blocks)} code blocks containing IPW/WLS related code.")
    # Show the code blocks (specifically looking for helper functions and model runs)
    for idx, code in ipw_code_blocks:
        # Check if it defines the IPW functions
        if 'def ' in code or 'trimming' in code or 'sm.WLS' in code or 'smf.wls' in code:
            print(f"\n--- Code Block Cell {idx} ---")
            # Print first 25 lines of the block
            lines = code.split('\n')
            for line in lines[:30]:
                print(line)
            if len(lines) > 30:
                print("... truncated ...")

if __name__ == '__main__':
    extract_ipw_code('/Users/daviaraujo/Documents/UnB/tcc/Analise_Causal_SAEB_2023_Real_EM_executed.ipynb')
    extract_ipw_code('/Users/daviaraujo/Documents/UnB/tcc/Analise_ENEM_Censo_Completa.ipynb')
