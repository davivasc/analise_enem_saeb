import re

def find_citations(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the bibliography section to exclude it from the text search
    text_content = content.split('\\begin{thebibliography}')[0]

    # Find parenthetical citations: e.g., (Author, 2007), (Author & Author, 2007), (Author et al., 2007)
    # Matches patterns like (Name, Year) or (Name & Name, Year) or (Name et al., Year)
    # Also handles multiple citations separated by semicolons (e.g., C1; C2)
    # A generic regex to capture things like (Something, 20XX) or (Something 20XX)
    citations = re.findall(r'\(([A-Z][a-zA-Z\s\.\&\,\\]+,\s*\d{4}[^\)]*)\)', text_content)
    
    print("Found parenthetical citations in text:")
    all_individual = []
    for cit in citations:
        # Split by semicolon
        parts = cit.split(';')
        for part in parts:
            part = part.strip()
            all_individual.append(part)
            print(f"  - '{part}'")
            
    print(f"\nTotal individual citations found: {len(all_individual)}")

if __name__ == '__main__':
    find_citations('/Users/daviaraujo/Documents/UnB/tcc/tcc_final/tcc_unb.tex')
