import os
import subprocess
import sys
import ast

# Import mermaid for rendering .md
try:
    from mermaid import Mermaid
except ImportError:
    print("Installing mermaid-py...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "mermaid-py"])
    from mermaid import Mermaid

from ..filepath_handler import FilePathHandler

def is_frozen():
    """
    Check si l'appli run à partir de frozen executable (lancé via le .exe)

    Returns:
        (bool) : True if running as frozen, False sinon
    """
    return getattr(sys, 'frozen', False)

def run_pymermaider(core_path, output_path, exclude_path):
    """
    Essaye de run pymermaider, soit en tant que subprocess (main.py) ou en direct (.exe)

    Args:
        (str) core_path : chemin vers le répertoire core
        (str) output_path : chemin de sortie du diagramme
        (str) exclude_path : chemin à exclure
    Returns:
        (tuple[int, str]) : code de retour et message d'erreur
    """
    if is_frozen():
        # Running as frozen .exe - call pymermaider directly
        try:
            from pymermaider.__main__ import main as pymermaider_main
            import sys as temp_sys
            
            original_argv = temp_sys.argv[:]    # Save original sys.argv
            
            # Set arguments for pymermaider
            temp_sys.argv = ['pymermaider', core_path, '--output', output_path, '--exclude', exclude_path]
            
            try:
                pymermaider_main()
                return 0, ""
            except SystemExit as e:
                return e.code if e.code else 0, ""
            finally:
                # Restore original sys.argv
                temp_sys.argv = original_argv
                
        except Exception as e:
            return 1, str(e)
    else:
        # Running as normal Python script (main.py)
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pymermaider', core_path, '--output', output_path, '--exclude', exclude_path],
                capture_output=True, 
                text=True
            )
            return result.returncode, result.stderr
        except FileNotFoundError:
            # Try to install pymermaider
            print("Installing pymermaider...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pymermaider"])
            # Try again
            result = subprocess.run(
                [sys.executable, '-m', 'pymermaider', core_path, '--output', output_path, '--exclude', exclude_path],
                capture_output=True, 
                text=True
            )
            return result.returncode, result.stderr

def generate_class_diagram():
    """
    Auto-create class diagram from the core directory using pymermaider lib :
    (https://github.com/diceroll123/pymermaider)
    Enhanced to detect and include associations and composition between classes (AI driven solution for detect_associations() method)
    Files are available in : diagram file
    """
    core_path = FilePathHandler.get_core_path()
    output_path = FilePathHandler.get_class_diagram_md()

    # Delete existing file (clean re-generation)
    if os.path.exists(output_path):
        os.remove(output_path)
        print(f"Removed existing diagram file: {output_path}")

    returncode, stderr = run_pymermaider(core_path, output_path, 'Services/test_service.py')
    
    if returncode != 0:
        print(f"Error generating class diagram: {stderr}")

    # Detect and append associations and compositions
    relationships = detect_associations(core_path)
    append_associations_to_diagram(output_path, relationships)

def detect_associations(core_path):
    """
    Parse Python files in core_path to detect class associations and compositions via AST.
    Returns a dict with 'associations' and 'compositions' sets.
    Each set contains tuples (class_name, associated_class, relationship_type).

    Args:
        (str) core_path : chemin vers le répertoire core
    Returns:
        (dict) : dictionnaire avec 'associations' et 'compositions'
    """
    associations = set()
    compositions = set()
    class_names = set()

    # First pass: collect all class names
    for root, dirs, files in os.walk(core_path):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        tree = ast.parse(f.read())
                        for node in ast.walk(tree):
                            if isinstance(node, ast.ClassDef):
                                class_names.add(node.name)
                except Exception as e:
                    print(f"Error parsing {file_path}: {e}")

    # Second pass: detect associations and compositions
    for root, dirs, files in os.walk(core_path):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        tree = ast.parse(f.read())
                        for node in ast.walk(tree):
                            if isinstance(node, ast.ClassDef):
                                current_class = node.name
                                for subnode in ast.walk(node):
                                    if isinstance(subnode, ast.Assign):
                                        for target in subnode.targets:
                                            if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == 'self':
                                                attr_name = target.attr
                                                # Check for compositions (lists/dicts containing class instances)
                                                if isinstance(subnode.value, ast.List) and subnode.value.elts:
                                                    # Check if list contains class instantiations
                                                    for elt in subnode.value.elts:
                                                        if isinstance(elt, ast.Call):
                                                            if isinstance(elt.func, ast.Name) and elt.func.id in class_names:
                                                                compositions.add((current_class, elt.func.id, 'composition'))
                                                            elif isinstance(elt.func, ast.Attribute):
                                                                func_name = get_full_name(elt.func)
                                                                if func_name and any(cls in func_name for cls in class_names):
                                                                    for cls in class_names:
                                                                        if cls in func_name:
                                                                            compositions.add((current_class, cls, 'composition'))
                                                                            break
                                                elif isinstance(subnode.value, ast.Dict) and subnode.value.values:
                                                    # Check if dict values are class instances
                                                    for value in subnode.value.values:
                                                        if isinstance(value, ast.Call):
                                                            if isinstance(value.func, ast.Name) and value.func.id in class_names:
                                                                compositions.add((current_class, value.func.id, 'composition'))
                                                            elif isinstance(value.func, ast.Attribute):
                                                                func_name = get_full_name(value.func)
                                                                if func_name and any(cls in func_name for cls in class_names):
                                                                    for cls in class_names:
                                                                        if cls in func_name:
                                                                            compositions.add((current_class, cls, 'composition'))
                                                                            break
                                                elif isinstance(subnode.value, ast.Call):
                                                    # Regular associations
                                                    if isinstance(subnode.value.func, ast.Name) and subnode.value.func.id in class_names:
                                                        associations.add((current_class, subnode.value.func.id, 'association'))
                                                    elif isinstance(subnode.value.func, ast.Attribute):
                                                        func_name = get_full_name(subnode.value.func)
                                                        if func_name and any(cls in func_name for cls in class_names):
                                                            for cls in class_names:
                                                                if cls in func_name:
                                                                    associations.add((current_class, cls, 'association'))
                                                                    break
                                                # Check for empty lists/dicts that might be compositions based on comments or variable names
                                                elif isinstance(subnode.value, ast.List) and not subnode.value.elts:
                                                    # Check if attribute name suggests a collection of class instances
                                                    if any(cls.lower() in attr_name.lower() + 's' for cls in class_names):
                                                        for cls in class_names:
                                                            if cls.lower() in attr_name.lower() + 's':
                                                                compositions.add((current_class, cls, 'composition'))
                                                                break
                                                elif isinstance(subnode.value, ast.Dict) and not subnode.value.keys:
                                                    if any(cls.lower() in attr_name.lower() + 's' for cls in class_names):
                                                        for cls in class_names:
                                                            if cls.lower() in attr_name.lower() + 's':
                                                                compositions.add((current_class, cls, 'composition'))
                                                                break
                except Exception as e:
                    print(f"Error parsing {file_path}: {e}")

    return {'associations': associations, 'compositions': compositions}

def get_full_name(node):
    """
    Get the full dotted name of an AST node.

    Args:
        (ast.AST) node : noeud AST
    Returns:
        (str or None) : nom complet du noeud ou None
    """
    if isinstance(node, ast.Name):
        return node.id
    elif isinstance(node, ast.Attribute):
        return f"{get_full_name(node.value)}.{node.attr}"
    return None

def append_associations_to_diagram(diagram_path, relationships):
    """
    Ajoute les liens d'associations et compositions entre classe au diagrame de classe Mermaid
    Remove aussi les relations déjà existantes pour éviter les doublons

    Args:
        (str) diagram_path : chemin vers le fichier diagramme
        (dict) relationships : dictionnaire des relations
    """
    try:
        with open(diagram_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split en lignes
        lines = content.split('\n')

        # Remove les relations déjà existantes (--> ou *--)
        filtered_lines = []
        for line in lines:
            #garder les autres lignes
            if '-->' not in line and '*--' not in line:
                filtered_lines.append(line)

        #Trouve la fin de classDiagram dans le contenu déjà filtré
        insert_index = -1
        for i, line in enumerate(filtered_lines):
            if line.strip() == '```':
                insert_index = i
                break

        if insert_index == -1:
            print("Could not find end of Mermaid diagram to append associations.")
            return

        # Ajouter les liens d'association et compositionn
        relationship_lines = []
        total_count = 0

        # Associations
        for cls, assoc, rel_type in relationships['associations']:
            relationship_lines.append(f"    {cls} --> {assoc}")
            total_count += 1

        # Compositions
        for cls, assoc, rel_type in relationships['compositions']:
            relationship_lines.append(f"    {cls} *-- {assoc}")
            total_count += 1

        filtered_lines.insert(insert_index, '\n'.join(relationship_lines))

        with open(diagram_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(filtered_lines))

        print(f"Added {total_count} relationships to the diagram ({len(relationships['associations'])} associations, {len(relationships['compositions'])} compositions).")

    except Exception as e:
        print(f"Error appending associations: {e}")

def visualize_diagram(diagram_type):
    """
    Visualise le diagrame généré en .md en svg 
    SVG utilisé pour résoudre les problèmes de résolution d'images
    Utilise la lirairie mermaid-cli disponible ici :
    (https://github.com/seigok/mermaid-cli-python)

    Args:
        (str) diagram_type : type de diagramme ('class' or 'flowchart')
    """
    if diagram_type == 'class':
        diagram_path = FilePathHandler.get_class_diagram_md()
        output_path = FilePathHandler.get_class_diagram_svg()
    elif diagram_type == 'flowchart':
        diagram_path = FilePathHandler.get_flowchart_diagram_md()
        output_path = FilePathHandler.get_flowchart_diagram_svg()
    else:
        print("Invalid diagram type. Use 'class' or 'flowchart'")
        return

    if not os.path.exists(diagram_path):
        print(f"Diagram file not found: {diagram_path}")
        return

    # Don't try to install packages when frozen
    if not is_frozen():
        try:
            from mermaid_cli import render_mermaid_file_sync
        except ImportError:
            print("Installing mermaid-cli...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "mermaid-cli"])
            subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
            from mermaid_cli import render_mermaid_file_sync
    else:
        from mermaid_cli import render_mermaid_file_sync

    # Génère SVG using mermaid-cli lib :
    render_mermaid_file_sync(
        input_file=diagram_path,
        output_file=output_path,
        output_format="svg"
    )
    print(f"Image generated: {output_path}")

def open_svg(diagram_type):
    """
    Ouvre le diagrame svg dans le navigateur par défaut
    Convertis le filepath du svg en url oubrable sur navigateur

    Args:
        diagram_type (str): Type of diagram to open ('class' or 'flowchart')
    """
    import webbrowser

    try:
        if diagram_type == 'class':
            svg_path = FilePathHandler.get_class_diagram_svg_old()
        elif diagram_type == 'flowchart':
            svg_path = FilePathHandler.get_flowchart_diagram_svg_old()
        else:
            print("Invalid diagram type. Use 'class' or 'flowchart'")
            return

        if not os.path.exists(svg_path):
            print(f"SVG file not found: {svg_path}")
            return

        # Convert filepath to file:// URL format
        if os.name == 'nt':  # Windows
            # On Windows, convert backslashes to forward slashes and add file:// prefix
            file_url = f"file:///{svg_path.replace(os.sep, '/')}"
        else:  # Unix-like systems (Linux, macOS)
            file_url = f"file://{svg_path}"

        # Open the file in the default web browser
        webbrowser.open(file_url)
        print(f"Opened SVG diagram in browser: {svg_path}")

    except Exception as e:
        print(f"Error opening SVG diagram in browser: {e}")