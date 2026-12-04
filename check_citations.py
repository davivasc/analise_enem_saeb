import re

def analyze_citations(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the bibliography section
    bib_match = re.search(r'\\begin\{thebibliography\}(.*?)\\end\{thebibliography\}', content, re.DOTALL)
    if not bib_match:
        print("No bibliography section found!")
        return

    bib_section = bib_match.group(1)
    
    # Find all bibitem keys and details
    bibitems = re.findall(r'\\bibitem\{([^\}]+)\}\s*([^\n]+)', bib_section)
    print(f"Found {len(bibitems)} bibitems in bibliography:")
    for key, text in bibitems:
        print(f"  Key: '{key}' -> '{text[:60]}...'")

    print("\nChecking citations in text...")
    
    # Let's search for matches of each author name and year in the text
    # We will search outside the bibliography section
    text_content = content.split('\\begin{thebibliography}')[0]
    
    # Some hardcoded maps or heuristics to check:
    for key, text in bibitems:
        # Heuristics based on keys
        # e.g., heckman2006 -> "Heckman" and "2006" or similar
        match = re.search(r'([a-zA-Z_]+)(\d{4})', key)
        if match:
            author_prefix = match.group(1)
            year = match.group(2)
            
            # Special manual overrides for authors with composite keys or initials
            author_search = author_prefix.capitalize()
            if author_prefix == "santos_silva":
                # Santos & Silva
                pattern = r'Santos\s+&\s+Silva,\s*2023'
            elif author_prefix == "barros":
                pattern = r'Barros'
            elif author_prefix == "felicio":
                pattern = r'Felício'
            elif author_prefix == "mattei":
                pattern = r'Mattei'
            elif author_prefix == "reyna":
                pattern = r'Reyna'
            elif author_prefix == "silva":
                pattern = r'Silva'
            elif author_prefix == "soares":
                pattern = r'Soares'
            elif author_prefix == "tsunoda":
                pattern = r'Tsunoda'
            elif author_prefix == "corning":
                pattern = r'Corning'
            elif author_prefix == "franco":
                pattern = r'Franco'
            elif author_prefix == "imbens":
                pattern = r'Imbens'
            elif author_prefix == "rosenbaum":
                pattern = r'Rosenbaum'
            else:
                pattern = f"{author_search}.*{year}"

            # Check if cited
            occurrences = [m.start() for m in re.finditer(pattern, text_content, re.IGNORECASE)]
            if occurrences:
                print(f"  [OK] Key '{key}' (pattern '{pattern}') is cited {len(occurrences)} times.")
            else:
                print(f"  [WARNING] Key '{key}' (pattern '{pattern}') is NOT cited in the text.")
        else:
            print(f"  [WARNING] Key '{key}' does not match standard author-year format.")

if __name__ == '__main__':
    analyze_citations('/Users/daviaraujo/Documents/UnB/tcc/tcc_final/tcc_unb.tex')
