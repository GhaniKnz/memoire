import os
import time
import datetime
import urllib.request
import feedparser
from dotenv import load_dotenv
from duckduckgo_search import DDGS
from openai import OpenAI
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from pypdf import PdfReader

# Charger les variables d'environnement
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY or OPENAI_API_KEY == "votre_cle_ici":
    print("/!\\ ATTENTION : Cle API OpenAI non trouvee ou invalide dans le fichier .env.")
    print("L'agent necessite une cle API pour fonctionner de maniere autonome.")
    print("Veuillez configurer votre fichier .env avec OPENAI_API_KEY=votre_vraie_cle")
else:
    client = OpenAI(api_key=OPENAI_API_KEY)

def generer_requetes_pertinentes(sujet_principal="AI consciousness state of the art experiments theories"):
    """Demande au LLM de generer des requetes de recherche specifiques et actuelles."""
    if not OPENAI_API_KEY or OPENAI_API_KEY == "votre_cle_ici":
        return ["AI consciousness state of the art 2025", "testing AI consciousness concrete experiments"]
        
    prompt = f"""Tu es un chercheur expert travaillant sur un memoire intitule "La Conscience de l'Intelligence Artificielle".
Le but est de chercher tout ce qui a un lien avec la conscience de l'IA aujourd'hui : état de l'art, expériences menées, théories récentes, et toute idée d'expérience concrète pour tester la conscience des LLMs.
Genere 3 requetes de recherche tres courtes en anglais (2 a 4 mots cles max) pour trouver des publications academiques dans ArXiv (ex: "LLM self awareness", "predictive processing AI", "machine consciousness theory").
Renvoie uniquement les 3 requetes separees par des virgules, sans aucun autre texte."""
    
    try:
        response = client.chat.completions.create(
            model="gpt-5.1", # Utilisation du modèle le plus avancé disponible
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4
        )
        requetes = response.choices[0].message.content.split(',')
        return [r.strip().replace('"', '') for r in requetes]
    except Exception as e:
        # Fallback to gpt-4o si o4-mini n'est pas dispo
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            requetes = response.choices[0].message.content.split(',')
            return [r.strip().replace('"', '') for r in requetes]
        except Exception as e2:
            print(f"Erreur lors de la generation des requetes : {e2}")
            return ["AI exhibiting survival instinct", "AI deception cases 2025"]

def extraire_texte_pdf(chemin_pdf, max_pages_start=3, max_pages_end=2):
    """Extrait le texte d'un PDF (Intro et Conclusion pour eviter la surcharge LLM)."""
    texte = ""
    try:
        reader = PdfReader(chemin_pdf)
        nb_pages = len(reader.pages)
        
        # Lire les premieres pages (souvent intro/abstract)
        for i in range(min(max_pages_start, nb_pages)):
            texte += reader.pages[i].extract_text() + "\n"
            
        # Lire les dernieres pages (souvent conclusion)
        if nb_pages > max_pages_start:
            start_end = max(max_pages_start, nb_pages - max_pages_end)
            texte += "\n[...]\n"
            for i in range(start_end, nb_pages):
                texte += reader.pages[i].extract_text() + "\n"
                
    except Exception as e:
        print(f"Erreur lecture PDF {chemin_pdf}: {e}")
    return texte[:15000] # Hard limit pour eviter de saturer le context

def extraire_texte_docx(chemin_docx):
    """Extrait le brut d'un fichier Word."""
    texte = ""
    try:
        doc = Document(chemin_docx)
        for p in doc.paragraphs:
            texte += p.text + "\n"
    except Exception as e:
        print(f"Erreur lecture DOCX {chemin_docx}: {e}")
    return texte[:15000]

def lire_sources_locales():
    """Lit tous les documents dans le dossier sources/"""
    print("[*] Scan des sources locales de la base de connaissances...")
    resultats = []
    dossier_sources = os.path.join(os.path.dirname(__file__), "sources")
    
    if not os.path.exists(dossier_sources):
        os.makedirs(dossier_sources)
        return resultats
        
    for nom_fichier in os.listdir(dossier_sources):
        chemin = os.path.join(dossier_sources, nom_fichier)
        if not os.path.isfile(chemin):
            continue
            
        print(f"   Lecture de : {nom_fichier}")
        texte = ""
        if nom_fichier.lower().endswith('.pdf'):
            texte = extraire_texte_pdf(chemin)
        elif nom_fichier.lower().endswith('.docx') and not nom_fichier.startswith('~$'):
            texte = extraire_texte_docx(chemin)
        elif nom_fichier.lower().endswith('.txt'):
            try:
                with open(chemin, 'r', encoding='utf-8') as f:
                    texte = f.read()[:15000]
            except:
                pass
                
        if texte.strip():
            resultats.append({
                'titre': f"Document Local: {nom_fichier}",
                'url': f"Local: {nom_fichier}",
                'extrait': texte.strip()
            })
            
    return resultats

def rechercher_arxiv(requete_motcle):
    """Cherche des publications academiques sur ArXiv."""
    print(f"   Recherche scientifique (ArXiv) pour : {requete_motcle}")
    import urllib.parse
    # Remplacer les espaces par + et enlever les guillemets stricts pour ArXiv
    query_cleaned = requete_motcle.replace('"', '')
    encoded_query = urllib.parse.quote(f'all:{query_cleaned}')
    url = f'http://export.arxiv.org/api/query?search_query={encoded_query}&start=0&max_results=1&sortBy=submittedDate&sortOrder=descending'
    resultats = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            titre = entry.title
            lien_abs = entry.link
            extrait_complet = entry.summary[:800] + "..."
            
            # Essayer de telecharger et lire le PDF complet
            try:
                lien_pdf = lien_abs.replace('/abs/', '/pdf/')
                print(f"      [Telechargement PDF ArXiv] {lien_pdf} ...")
                pdf_path = os.path.join(os.path.dirname(__file__), "temp_arxiv.pdf")
                urllib.request.urlretrieve(lien_pdf, pdf_path)
                texte_pdf = extraire_texte_pdf(pdf_path, max_pages_start=4, max_pages_end=3)
                if len(texte_pdf) > 1000:
                    extrait_complet = f"【EXTRAIT COMPLET DU PDF ARXIV】\n{texte_pdf}"
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
            except Exception as e_pdf:
                print(f"      [Erreur PDF ArXiv] Impossible de lire le PDF: {e_pdf}")
            
            resultats.append({
                'titre': titre,
                'url': lien_abs,
                'extrait': extrait_complet
            })
    except Exception as e:
        print(f"   Erreur recherche ArXiv: {e}")
    return resultats

def rechercher_web(requetes):
    """Utilise DuckDuckGo et ArXiv pour trouver des articles recents."""
    resultats_pertinents = []
    urls_trouvees = []
    
    print("[*] Recherche globale (Web + Academique) en cours...")
    
    if not OPENAI_API_KEY or OPENAI_API_KEY == "votre_cle_ici":
        print("   [ATTENTION] Pas de cle API prudente, utilisation de test.")
        return []

    # Sources Locales
    sources_locales = lire_sources_locales()
    for source in sources_locales:
        urls_trouvees.append(source['url'])
        resultats_pertinents.append(source)

    # Recherche Scientifique Dynamique sur ArXiv
    for req in requetes:
        res_arxiv = rechercher_arxiv(req)
        for r in res_arxiv:
            if r['url'] not in urls_trouvees:
                urls_trouvees.append(r['url'])
                resultats_pertinents.append(r)

    # Recherche DuckDuckGo
    with DDGS() as ddgs:
        for req in requetes:
            print(f"   Recherche Web pour : {req}")
            try:
                results = list(ddgs.text(req, region='wt-wt', safesearch='off', max_results=1))
                for r in results:
                    if r['href'] not in urls_trouvees:
                        urls_trouvees.append(r['href'])
                        resultats_pertinents.append({
                            'titre': r['title'],
                            'url': r['href'],
                            'extrait': r['body']
                        })
            except Exception as e:
                print(f"   Erreur recherche DDGS: {e}")
            time.sleep(2)
            
    return resultats_pertinents

def generer_image(prompt_idee):
    """Utilise DALL-E 3 pour generer une image illustrative."""
    print(f"[*] Generation d'image via DALL-E 3 pour illustrer la section...")
    if not OPENAI_API_KEY or OPENAI_API_KEY == "votre_cle_ici":
        return None
        
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=f"Illustration professionnelle, academique et sobre pour un memoire universitaire sur l'intelligence artificielle. Style: concept art digital elegant. Idee a illustrer: {prompt_idee}. Pas de texte dans l'image.",
            size="1024x1024",
            quality="standard",
            n=1,
        )
        image_url = response.data[0].url
        
        # Telecharger l'image localement
        image_name = f"illustration_{int(time.time())}.png"
        image_path = os.path.join(os.path.dirname(__file__), image_name)
        urllib.request.urlretrieve(image_url, image_path)
        print(f"   Image generee et sauvegardee: {image_name}")
        return image_path
    except Exception as e:
        print(f"   Erreur lors de la generation d'image : {e}")
        return None

def synthetiser_nouveau_contenu(resultats):
    """Demande au LLM de rediger une synthese academique + Contre argument."""
    if not OPENAI_API_KEY or OPENAI_API_KEY == "votre_cle_ici":
        return None, [], None, None
        
    if not resultats:
        return None, [], None, None
        
    contexte = ""
    references = []
    for r in resultats:
        contexte += f"Titre: {r['titre']}\nURL: {r['url']}\nExtrait: {r['extrait']}\n\n"
        references.append(f"{r['titre']} - {r['url']}")
        
    # Mode Debat Paradoxal + Decideur de Chapitre
    prompt = f"""Voici une base de connaissances textuelles compilee a partir de tes sources de donnees (documents locaux inclus, articles ArXiv complets pdfs et resultats web reussis) recents sur l'intelligence artificielle :
{contexte}

Ta tache est de rediger une mise a jour academique pour mon memoire "La Conscience de l'IA". Processus :
1. Redige un paragraphe principal analysant et synthetisant ces nouveautes de maniere fluide.
2. Applique le mode "Debat Paradoxal" : Redige un second petit paragraphe nomme "Contre-argument / Mise en perspective" qui nuance cette decouverte (ex: biais de confirmation anthropomorphique, simple perroquet stochastique, etc.).
3. Choisis dans quel CHAPITRE du memoire cette decouverte aurait le plus de sens, ou PROPOSE UN NOUVEAU CHAPITRE si le sujet est trop novateur. Formate le titre ainsi: "Chapitre X (Titre de ton choix)".
4. Propose UNE idee d'image conceptuelle (en anglais) a generer pour illustrer cela. ***TRES IMPORTANT*** : DALL-E a des filtres de securite stricts. Le prompt de l'image DOIT ETRE abstrait, inoffensif et academique. N'utilise JAMAIS de mots comme "deception", "lying", "survival", "fear", "manipulation". Utilise des concepts comme "data flow", "neural networks", "abstract logic", "dualism".

Formate ta reponse EXACTEMENT comme suit :
CHAPITRE: [Nom du Chapitre]
IMAGE_PROMPT: [Prompt pour l'image en anglais]
SYNTHESE:
[Ton texte de synthese et le contre-argument de maniere unifiee]"""

    print("[*] Redaction du nouveau contenu par l'IA (Mode Avance)...")
    try:
        response = client.chat.completions.create(
            model="gpt-5.1", # Modele le plus performant pour la rédaction paradoxale
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4
        )
        full_text = response.choices[0].message.content
        
        # Parsing de la reponse
        lines = full_text.split('\n')
        chapitre = "Chapitre 8 — Actualites et Decouvertes Autonomes"
        image_prompt = ""
        synthese_lines = []
        is_synthese = False
        
        for line in lines:
            if line.startswith("CHAPITRE:"):
                chapitre = line.replace("CHAPITRE:", "").strip()
            elif line.startswith("IMAGE_PROMPT:"):
                image_prompt = line.replace("IMAGE_PROMPT:", "").strip()
            elif line.startswith("SYNTHESE:"):
                is_synthese = True
            elif is_synthese:
                synthese_lines.append(line)
        
        synthese = '\n'.join(synthese_lines).strip()
        return synthese, references, chapitre, image_prompt
    except Exception as e:
        print(f"Erreur lors de la redaction : {e}")
        return None, [], None, None

def mettre_a_jour_document(chemin_doc, contenu, references, chapitre_cible, image_path):
    """Ajoute le nouveau contenu et l'image dans le document Word existant sous le bon chapitre."""
    print("[*] Mise a jour intelligente du document Word...")
    if not os.path.exists(chemin_doc):
        print(f"Erreur : Le fichier {chemin_doc} n'existe pas.")
        return

    doc = Document(chemin_doc)
    
    # 1. Inserer le contenu et l'image juste avant le prochain Titre 1 (ou a la fin si non trouve)
    nouveaux_paragraphes = []
    
    # Chercher le chapitre cible
    target_idx = -1
    for i, p in enumerate(doc.paragraphs):
        if p.style.name == 'Heading 1' and chapitre_cible in p.text:
            target_idx = i
            break
            
    insert_idx = len(doc.paragraphs) - 1 # Par defaut a la fin
    if target_idx != -1:
        # Trouver le prochain Titre 1 pour inserer JUSTE AVANT
        for i in range(target_idx + 1, len(doc.paragraphs)):
            if doc.paragraphs[i].style.name == 'Heading 1':
                insert_idx = i - 1
                break
    else:
        # Si le chapitre cible n'existe pas, on le cree juste avant la Bibliographie
        biblio_idx = len(doc.paragraphs) - 1
        for i, p in enumerate(doc.paragraphs):
            if "Bibliographie" in p.text and p.style.name == 'Heading 1':
                biblio_idx = i
                break
        
        insert_p = doc.paragraphs[biblio_idx]
        insert_p.insert_paragraph_before("") # Espace avant
        new_heading = insert_p.insert_paragraph_before(chapitre_cible, style='Heading 1')
        insert_idx = biblio_idx # On insere le contenu juste avant la bibliographie (donc juste apres le nouveau titre)

    # On utilise une astuce: On l'ajoute a la fin et on refera le document, ou bien, 
    # Python-docx rend difficile l'insertion au milieu. 
    # Pour contourner ca facilement avec l'outil existant :
    # Si on trouve le chapitre, on tente d'inserer avec insert_paragraph_before.
    # Dans python-docx, le plus fiable est d'utiliser le p._element
    target_p = doc.paragraphs[insert_idx]
    
    date_jour = datetime.datetime.now().strftime("%d %B %Y à %H:%M")
    new_p_title = target_p.insert_paragraph_before(f"🧠 Ajout du {date_jour} ({len(references)} sources analysées) :")
    new_p_title.runs[0].bold = True
    new_p_title.runs[0].font.color.rgb = RGBColor(0, 102, 153)
    
    for line in contenu.split('\n\n'):
        if line.strip():
            p_contenu = target_p.insert_paragraph_before(line.strip())
            p_contenu.paragraph_format.first_line_indent = Cm(1.25)
            if "Contre-argument" in line:
                p_contenu.runs[0].italic = True
    
    if image_path and os.path.exists(image_path):
        p_image = target_p.insert_paragraph_before()
        p_image.alignment = 1 # Center
        p_image.add_run().add_picture(image_path, width=Inches(5.0))
        p_legende = target_p.insert_paragraph_before("Illustration conceptuelle générée par l'IA.")
        p_legende.runs[0].italic = True
        p_legende.runs[0].font.size = Pt(9)
        p_legende.alignment = 1

    target_p.insert_paragraph_before("") # Espace
    
    # 2. Mettre a jour la Bibliographie
    biblio_idx = -1
    for i, p in enumerate(doc.paragraphs):
        if "Bibliographie" in p.text and p.style.name == 'Heading 1':
            biblio_idx = i
            break
            
    if biblio_idx != -1:
        biblio_p = doc.paragraphs[biblio_idx]
        doc.paragraphs[biblio_idx].insert_paragraph_before("") # Hack pour avancer
        new_bib_title = biblio_p.insert_paragraph_before("Sources ajoutées par l'agent autonome :", 'Heading 3')
        for ref in references:
            biblio_p.insert_paragraph_before(ref, style='List Bullet')

    # 3. Journal de bord (Annexe)
    annexe_titre = False
    for p in doc.paragraphs:
        if "Annexe : Journal de bord de l'Agent Autonome" in p.text:
            annexe_titre = True
            break
            
    if not annexe_titre:
        doc.add_page_break()
        doc.add_heading("Annexe : Journal de bord de l'Agent Autonome", level=1)
        
    journal = doc.add_paragraph(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Agent avancé exécuté."
                                f" Inséré dans {chapitre_cible}. {len(references)} sources lues et analysées. Image générée : {'Oui' if image_path else 'Non'}.")
    journal.runs[0].font.size = Pt(10)
    journal.runs[0].font.color.rgb = RGBColor(128, 128, 128)
    
    for ref in references:
        p_ref = doc.add_paragraph(f"  - Lien : {ref.split(' - ')[1] if ' - ' in ref else ref}")
        p_ref.runs[0].font.size = Pt(9)
        p_ref.runs[0].font.color.rgb = RGBColor(150, 150, 150)

    # Sauvegarder
    doc.save(chemin_doc)
    print(f"[OK] Document mis a jour intelligemment avec succes : {chemin_doc}")

def main():
    print("="*50)
    print("[START] Demarrage de l'Agent Autonome AVANCE (ArXiv + DALL-E 3)")
    print("="*50)
    
    chemin_doc = os.path.join(os.path.dirname(__file__), 'Recherche_Autonome_IA.docx')
    
    requetes = generer_requetes_pertinentes()
    print(f"\nRequetes Web generees : {requetes}")
    
    resultats = rechercher_web(requetes)
    print(f"\n{len(resultats)} resultats pertinents (Web+ArXiv) trouves.")
    
    if resultats:
        contenu, references, chapitre_cible, image_prompt = synthetiser_nouveau_contenu(resultats)
        if contenu:
            print(f"   ---> Le LLM a choisi d'inserer cela dans : {chapitre_cible}")
            image_path = None
            if image_prompt:
                image_path = generer_image(image_prompt)
            
            mettre_a_jour_document(chemin_doc, contenu, references, chapitre_cible, image_path)
        else:
            print("Echec de la generation du contenu de synthese.")
    else:
        print("Aucun nouveau resultat pertinent trouve aujourd'hui.")
        
    print("\n="*50)
    print("[END] Fin de la mission quotidienne de recherche approfondie.")
    print("="*50)

if __name__ == "__main__":
    main()
