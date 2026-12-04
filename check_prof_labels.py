with open('MICRODADOS_SAEB_2023/INPUTS/INPUT_SAS_TS_PROFESSOR.sas', 'r', encoding='latin-1') as f:
    lines = f.readlines()

print("--- Títulos das Questões do Professor (Formação) ---")
for line in lines:
    if "TX_Q020 =" in line or "TX_Q034 =" in line or "TX_Q035 =" in line:
        print(line.strip())
