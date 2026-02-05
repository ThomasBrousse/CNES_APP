import os, sys, subprocess

#Importe les librairies dans l'environement si elles ne sont pas présentes
try:
    from docx import Document
except ImportError:
    print("Installing python-docx...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document

from ..filepath_handler import FilePathHandler

def read_word_document(docx_path):
    """
    Lit un document Word et extrait les titres/paragraphes/images/tableaux.

    Les images sont enregistrées dans : .\data\output\extracted_images\
    -> seuls les filePath des images sont retournés par la méthode

    Args:
        (str) docx_path : filepath fichier Word

    Returns:
        (dict) : Dictionnaire avec les données extraites : 'titles', 'paragraphs', 'images', 'tables'
    """
    doc = Document(docx_path)
    data = {
        'titles': [],
        'paragraphs': [],
        'images': [],
        'tables': []
    }

    # Extraire les titres (basé sur les styles de paragraphe)
    for para in doc.paragraphs:
        if para.style.name.startswith('Heading'):
            data['titles'].append(para.text)
        else:
            if para.text.strip():
                data['paragraphs'].append(para.text)

    # Extraire les images (enregistrées dans le dossier output)
    image_dir = FilePathHandler.get_extracted_images_path()
    os.makedirs(image_dir, exist_ok=True)
    for rel in doc.part.rels:
        if "image" in doc.part.rels[rel].target_ref:
            image_part = doc.part.rels[rel].target_part
            image_data = image_part.blob
            image_filename = f"image_{rel}.png"
            image_path = os.path.join(image_dir, image_filename)
            with open(image_path, 'wb') as f:
                f.write(image_data)
            data['images'].append(image_path)

    # Extraire les tableaux
    for table in doc.tables:
        table_data = []
        for row in table.rows:
            row_data = [cell.text for cell in row.cells]
            table_data.append(row_data)
        data['tables'].append(table_data)

    return data