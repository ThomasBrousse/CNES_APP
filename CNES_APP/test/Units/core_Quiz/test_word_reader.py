import os
import sys

# Add the project root to sys.path to allow imports from core
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from core.Word.word_reader import read_word_document
from core.Word.json_export import export_to_json
from core.Word.yaml_export import export_to_yaml

print("\n----------TEST DE : core/Word/ ----------\n")

docx_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'input', 'docx_nc_sample_test.docx')
data = read_word_document(docx_path)

# Exporter en JSON
json_path = os.path.join(os.path.dirname(__file__), '..', '..', '..','data', 'output', 'Word_Data.json')
export_to_json(data, json_path)

# Exporter en YAML
yaml_path = os.path.join(os.path.dirname(__file__), '..', '..', '..','data', 'output', 'Word_Data.yaml')
export_to_yaml(data, yaml_path)

print("Extraction et export terminés.")