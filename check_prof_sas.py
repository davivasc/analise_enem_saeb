with open('MICRODADOS_SAEB_2023/INPUTS/INPUT_SAS_TS_PROFESSOR.sas', 'r', encoding='latin-1') as f:
    lines = f.readlines()

print("--- Alternativas do Questionário do Professor (Formação) ---")
capture = False
for line in lines:
    if "value $TX_Q02" in line or "value $TX_Q03" in line or "value $TX_Q04" in line:
        capture = True
        print("-" * 40)
    elif "value $" in line and capture:
        capture = False
        
    if capture:
        print(line.strip())

    if "LABEL" in line:
        break # Para antes da seção de labels gigantes
