import sys, subprocess

#Importe yaml si non présent dans l'environement
try:
    import yaml
except ImportError:
    print("Installing PyYAML...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyYAML"])
    import yaml

def export_to_yaml(data, yaml_path):
    """
    Exporte les données extraites du Word vers un fichier YAML (clear puis écriture)
    """
    with open(yaml_path, 'w', encoding='utf-8') as f:
        f.truncate(0)  # Clear file before writing in it
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
    print(f"Données exportées vers {yaml_path}")
