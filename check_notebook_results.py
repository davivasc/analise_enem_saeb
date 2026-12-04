import json

def search_notebook_values(file_path):
    print(f"\n========================================\nSearching values in: {file_path}\n========================================")
    with open(file_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    cells = nb.get('cells', [])
    for idx, cell in enumerate(cells):
        cell_type = cell.get('cell_type')
        source = "".join(cell.get('source', []))
        
        # Check output texts if cell has outputs
        outputs = cell.get('outputs', [])
        output_text = ""
        for out in outputs:
            if 'text' in out:
                output_text += "".join(out['text'])
            elif 'data' in out and 'text/plain' in out['data']:
                output_text += "".join(out['data']['text/plain'])
                
        # Search for key numbers
        numbers = ['-9.56', '9.56', '6.17', '7.67', '3.14']
        found = []
        for num in numbers:
            if num in source or num in output_text:
                found.append(num)
                
        if found:
            print(f"Cell {idx} (type {cell_type}) matched values: {found}")
            # If there was print output, show a snippet
            if output_text:
                print("  --- Output Snippet ---")
                lines = output_text.split('\n')
                for line in lines[:8]:
                    if any(num in line for num in found):
                        print(f"    [MATCH] {line}")
                    else:
                        print(f"    {line}")

if __name__ == '__main__':
    search_notebook_values('/Users/daviaraujo/Documents/UnB/tcc/Analise_Causal_SAEB_2023_Real_EM_executed.ipynb')
    search_notebook_values('/Users/daviaraujo/Documents/UnB/tcc/Analise_Causal_SAEB_2023_Real_executed.ipynb')
