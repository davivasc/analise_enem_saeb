import json

def get_em_executed_results(file_path):
    print("========================================")
    print("Results from Ensino Médio Notebook:")
    print("========================================")
    with open(file_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    for idx, cell in enumerate(cells):
        cell_type = cell.get('cell_type')
        outputs = cell.get('outputs', [])
        
        # Check output texts
        output_text = ""
        for out in outputs:
            if 'text' in out:
                output_text += "".join(out['text'])
            elif 'data' in out and 'text/plain' in out['data']:
                output_text += "".join(out['data']['text/plain'])
                
        if output_text and ("Efeito Causal" in output_text or "ATE" in output_text or "ANÁLISE CAUSAL" in output_text):
            print(f"\n--- Cell {idx} ---")
            print(output_text.strip())

if __name__ == '__main__':
    get_em_executed_results('/Users/daviaraujo/Documents/UnB/tcc/Analise_Causal_SAEB_2023_Real_EM_executed.ipynb')
