import json

def export_to_json(data, json_path):
    """
    Exporte les données extraites du Word vers un fichier JSON (clear puis écriture)
    """
    with open(json_path, 'w', encoding='utf-8') as f:
        f.truncate(0)  # Clear file before writing in it
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"Données exportées vers {json_path}")
