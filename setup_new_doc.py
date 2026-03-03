import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def main():
    print("Création du document de base pour l'Agent Autonome...")
    doc = Document()
    
    # --- Titre ---
    titre = doc.add_heading("Observations et Recherches : La Conscience de l'IA", 0)
    titre.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph("Document auto-généré et documenté par un Agent IA autonome (Recherche DuckDuckGo + ArXiv + OpenAI GPT-5.1).")
    doc.add_page_break()
    
    # --- Structure de Base ---
    doc.add_heading("Chapitre 1 (Definitions, Etat des lieux de la conscience IA)", level=1)
    doc.add_paragraph("L'intelligence artificielle...")
    
    doc.add_heading("Chapitre 3 (Comportements inattendus, mensonge, instinct de survie)", level=1)
    doc.add_paragraph("Historiquement, les modèles...")
    
    doc.add_heading("Chapitre 5 (Debats philosophiques, experiences passees et theories)", level=1)
    doc.add_paragraph("Le débat sur la conscience synthétique...")
    
    doc.add_heading("Chapitre 7 (Idees d'experiences concretes a mener soi-meme)", level=1)
    doc.add_paragraph("Les chercheurs proposent souvent...")
    
    doc.add_heading("Chapitre 8 (Ethique, regulation et conclusion temporaire)", level=1)
    doc.add_paragraph("En termes d'éthique...")
    
    doc.add_page_break()
    doc.add_heading("Bibliographie", level=1)
    doc.add_paragraph("Sources ajoutées par l'agent autonome :", style='Heading 3')
    
    doc.add_page_break()
    doc.add_heading("Annexe : Journal de bord de l'Agent Autonome", level=1)
    
    chemin_doc = os.path.join(os.path.dirname(__file__), 'Recherche_Autonome_IA.docx')
    doc.save(chemin_doc)
    print(f"Document créé : {chemin_doc}")

if __name__ == "__main__":
    main()
