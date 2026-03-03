#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur du mémoire : La Conscience de l'Intelligence Artificielle
Génère un document Word (.docx) complet et formaté.
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os

# Import des chapitres
from chapters import get_all_chapters

def setup_styles(doc):
    """Configure les styles du document."""
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    paragraph_format = style.paragraph_format
    paragraph_format.space_after = Pt(6)
    paragraph_format.line_spacing = 1.5

    # Style Titre 1
    h1 = doc.styles['Heading 1']
    h1.font.name = 'Times New Roman'
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 51, 102)
    h1.paragraph_format.space_before = Pt(24)
    h1.paragraph_format.space_after = Pt(12)

    # Style Titre 2
    h2 = doc.styles['Heading 2']
    h2.font.name = 'Times New Roman'
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 76, 153)
    h2.paragraph_format.space_before = Pt(18)
    h2.paragraph_format.space_after = Pt(8)

    # Style Titre 3
    h3 = doc.styles['Heading 3']
    h3.font.name = 'Times New Roman'
    h3.font.size = Pt(13)
    h3.font.bold = True
    h3.font.italic = True
    h3.font.color.rgb = RGBColor(0, 102, 153)

def add_cover_page(doc):
    """Ajoute la page de couverture."""
    for _ in range(6):
        doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("LA CONSCIENCE DE L'INTELLIGENCE ARTIFICIELLE")
    run.bold = True
    run.font.size = Pt(26)
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = 'Times New Roman'

    doc.add_paragraph()

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Entre instinct de survie numérique et émergence d'une conscience artificielle")
    run.italic = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(100, 100, 100)
    run.font.name = 'Times New Roman'

    for _ in range(4):
        doc.add_paragraph()

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run("MÉMOIRE DE RECHERCHE")
    run.font.size = Pt(14)
    run.font.name = 'Times New Roman'

    date_p = doc.add_paragraph()
    date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = date_p.add_run("Année universitaire 2025-2026")
    run.font.size = Pt(12)
    run.font.name = 'Times New Roman'

    doc.add_page_break()

def add_toc(doc):
    """Ajoute une table des matières."""
    doc.add_heading('Table des Matières', level=1)
    
    toc_items = [
        ("Introduction", ""),
        ("Chapitre 1", "Qu'est-ce que la conscience ? Du biologique à l'artificiel"),
        ("Chapitre 2", "L'histoire de l'IA : du calcul à la conversation"),
        ("Chapitre 3", "Quand les machines mentent pour survivre"),
        ("Chapitre 4", "L'instinct de survie : parallèle entre l'humain et la machine"),
        ("Chapitre 5", "Les grands débats philosophiques"),
        ("Chapitre 6", "Éthique et régulation : vers un cadre pour l'IA consciente"),
        ("Conclusion", ""),
        ("Bibliographie", ""),
    ]
    
    for title, subtitle in toc_items:
        p = doc.add_paragraph()
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(12)
        if subtitle:
            run2 = p.add_run(f" — {subtitle}")
            run2.font.size = Pt(11)
            run2.font.color.rgb = RGBColor(80, 80, 80)
    
    doc.add_page_break()

def add_chapter(doc, title, sections):
    """Ajoute un chapitre avec ses sections."""
    doc.add_heading(title, level=1)
    
    for section in sections:
        if section['type'] == 'heading2':
            doc.add_heading(section['text'], level=2)
        elif section['type'] == 'heading3':
            doc.add_heading(section['text'], level=3)
        elif section['type'] == 'paragraph':
            p = doc.add_paragraph(section['text'])
            p.paragraph_format.first_line_indent = Cm(1.25)
        elif section['type'] == 'quote':
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(2)
            run = p.add_run(section['text'])
            run.italic = True
            run.font.color.rgb = RGBColor(80, 80, 80)
        elif section['type'] == 'bullet':
            doc.add_paragraph(section['text'], style='List Bullet')
        elif section['type'] == 'pagebreak':
            doc.add_page_break()

def main():
    doc = Document()
    
    # Configuration
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3)
        section.right_margin = Cm(2.5)
    
    setup_styles(doc)
    add_cover_page(doc)
    add_toc(doc)
    
    # Ajouter tous les chapitres
    chapters = get_all_chapters()
    for ch_title, ch_sections in chapters:
        add_chapter(doc, ch_title, ch_sections)
        doc.add_page_break()
    
    # Sauvegarder
    output_path = os.path.join(os.path.dirname(__file__), 'Memoire_Conscience_IA.docx')
    doc.save(output_path)
    print(f"Memoire genere avec succes : {output_path}")

if __name__ == '__main__':
    main()
