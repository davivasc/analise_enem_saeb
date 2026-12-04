import sys
import subprocess
import os

# Garantir que o python-docx esteja instalado
try:
    import docx
except ImportError:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'python-docx'])
    import docx

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def add_formatted_text(paragraph, text):
    """
    Adiciona texto ao parágrafo com suporte básico a formatação Markdown.
    Usa **texto** para negrito e *texto* para itálico.
    """
    parts = text.split('**')
    for i, part in enumerate(parts):
        subparts = part.split('*')
        for j, subpart in enumerate(subparts):
            run = paragraph.add_run(subpart)
            if i % 2 != 0:
                run.bold = True
            if j % 2 != 0:
                run.italic = True

def create_tcc_docx(md_filepath, output_filename):
    doc = Document()
    
    # Configurar Título Principal
    title = doc.add_heading('Análise Causal das Desigualdades Educacionais no Brasil: Uma Abordagem Integrada entre Microdados do ENEM e Censo Escolar (2020-2024)', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    with open(md_filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    blocks = content.split('\n\n')

    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        if block.startswith('# '):
            h = doc.add_heading(block[2:].replace('\n', ' ').strip(), level=1)
        elif block.startswith('## '):
            h = doc.add_heading(block[3:].replace('\n', ' ').strip(), level=2)
        elif block.startswith('### '):
            h = doc.add_heading(block[4:].replace('\n', ' ').strip(), level=3)
        elif block.startswith('- '):
            items = block.split('\n')
            for item in items:
                if item.strip().startswith('- '):
                    p = doc.add_paragraph(style='List Bullet')
                    add_formatted_text(p, item.strip()[2:])
                else:
                    add_formatted_text(p, " " + item.strip())
        else:
            p = doc.add_paragraph()
            add_formatted_text(p, block.replace('\n', ' '))
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    doc.save(output_filename)
    print(f"Arquivo '{output_filename}' gerado com sucesso!")

if __name__ == "__main__":
    create_tcc_docx('analise_causal_tcc.md', 'Analise_Causal_TCC_Completo_Aprimorado.docx')
