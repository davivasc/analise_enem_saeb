import re

with open('tcc_final.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix \_ inside math mode
text = text.replace('$Extrema\\_Pobreza \\times Post$', '$\\text{Extrema\\_Pobreza} \\times \\text{Post}$')

# Fix < outside math mode (in captions and text)
# A simple way to avoid breaking existing math mode < is to replace (SMD < 0.1) with (SMD $<$ 0.1)
text = text.replace('(SMD < 0.1)', '(SMD $<$ 0.1)')

# Save back
with open('tcc_final.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed LaTeX syntax errors.")
