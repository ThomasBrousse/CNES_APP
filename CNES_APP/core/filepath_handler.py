import os
import sys

class FilePathHandler:
    """
    Gestionnaire de chemins de fichiers pour l'application
    Gère les chemins pour les deux environements : compilé (.exe) et non compilé (main.py)
    """

    @staticmethod
    def get_base_path():
        """
        Obtient le chemin de base en fonction du contexte d'exécution.
        Si l'application est exécutée en tant que bundle (frozen), retourne le répertoire de l'exécutable.
        Si exécutée en tant que script Python normal, retourne le répertoire racine du projet (CNES_APP).

        Returns:
            (str) project_root : Chemin de base de l'application
        """
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        current_file = os.path.abspath(__file__)
        core_dir = os.path.dirname(current_file)  # core/
        project_root = os.path.dirname(core_dir)  # CNES_APP/
        return project_root

    @staticmethod
    def get_data_input_path(filename=None):
        """
        Retourne le chemin pour les fichiers de données : input

        Args:
            (str, optional) filename : Nom de fichier spécifique, si None retourne le répertoire d'entrée

        Returns:
            (str) input_dir : Chemin vers le fichier ou répertoire d'entrée
        """
        base_path = FilePathHandler.get_base_path()
        input_dir = os.path.join(base_path, 'data', 'input')
        if filename:
            return os.path.join(input_dir, filename)
        return input_dir

    @staticmethod
    def get_data_output_path(filename=None):
        """
        Retourne le chemin pour les fichiers de données : output

        Args:
            (str, optional) filename : Nom de fichier spécifique, si None retourne le répertoire de sortie

        Returns:
            (str) : Chemin vers le fichier ou répertoire d'entrée
        """
        base_path = FilePathHandler.get_base_path()
        output_dir = os.path.join(base_path, 'data', 'output')
        if filename:
            return os.path.join(output_dir, filename)
        return output_dir

    @staticmethod
    def get_extracted_images_path(filename=None):
        """
        Retourne le chemin pour le répertoire des images extraites

        Args:
            (str, optional) filename : Nom de fichier image spécifique, si None retourne le répertoire des images

        Returns:
            (str) : Chemin complet vers le fichier image ou répertoire
        """
        output_dir = FilePathHandler.get_data_output_path()
        images_dir = os.path.join(output_dir, 'extracted_images')
        if filename:
            return os.path.join(images_dir, filename)
        return images_dir

    @staticmethod
    def get_diagram_path(filename=None):
        """
        Retourne le chemin pour les fichiers de diagrammes

        Args:
            (str, optional) filename : Nom de fichier diagramme spécifique, si None retourne le répertoire des diagrammes

        Returns:
            (str) : Chemin complet vers le fichier diagramme ou répertoire
        """
        base_path = FilePathHandler.get_base_path()
        diagram_dir = os.path.join(base_path, 'diagram')
        if filename:
            return os.path.join(diagram_dir, filename)
        return diagram_dir

    @staticmethod
    def get_core_path():
        """
        Retourne le chemin vers le répertoire core

        Returns:
            (str) : Chemin complet vers le répertoire core
        """
        base_path = FilePathHandler.get_base_path()
        return os.path.join(base_path, 'core')

    # Specific file path methods
    @staticmethod
    def get_quiz_input_csv():
        """
        Retourne le chemin vers le fichier d'entrée : Quizz.csv

        Returns:
            (str) : Chemin complet vers le fichier Quizz.csv
        """
        return FilePathHandler.get_data_input_path('Quizz.csv')

    @staticmethod
    def get_quiz_results_csv():
        """
        Retourne le chemin vers le fichier de sortie : Quizz_Results.csv

        Returns:
            (str) : Chemin complet vers le fichier Quizz_Results.csv
        """
        return FilePathHandler.get_data_output_path('Quizz_Results.csv')

    @staticmethod
    def get_word_data_json():
        """
        Retourne le chemin vers le fichier de sortie : Word_Data.json

        Returns:
            (str) : Chemin complet vers le fichier Word_Data.json
        """
        return FilePathHandler.get_data_output_path('Word_Data.json')

    @staticmethod
    def get_word_data_yaml():
        """
        Retourne le chemin vers le fichier de sortie Word_Data.yaml

        Returns:
            (str) : Chemin complet vers le fichier Word_Data.yaml
        """
        return FilePathHandler.get_data_output_path('Word_Data.yaml')

    @staticmethod
    def get_class_diagram_md():
        """
        Retourne le chemin vers le fichier class_diagram.md

        Returns:
            (str) : Chemin complet vers le fichier class_diagram.md
        """
        return FilePathHandler.get_diagram_path('class_diagram.md')

    @staticmethod
    def get_flowchart_diagram_md():
        """
        Retourne le chemin vers le fichier flowChart_diagram.md

        Returns:
            (str) : Chemin complet vers le fichier flowChart_diagram.md
        """
        return FilePathHandler.get_diagram_path('flowChart_diagram.md')

    @staticmethod
    def get_class_diagram_svg():
        """
        Retourne le chemin vers le fichier image_class_diagram.svg

        Returns:
            (str) : Chemin complet vers le fichier image_class_diagram.svg
        """
        return FilePathHandler.get_diagram_path('image_class_diagram.svg')

    @staticmethod
    def get_flowchart_diagram_svg():
        """
        Retourne le chemin vers le fichier image_flowchart_diagram.svg

        Returns:
            (str) : Chemin complet vers le fichier image_flowchart_diagram.svg
        """
        return FilePathHandler.get_diagram_path('image_flowchart_diagram.svg')

    @staticmethod
    def get_class_diagram_svg_old():
        """
        Retourne le chemin vers le fichier image_class_diagram-1.svg

        Returns:
            (str) : Chemin complet vers le fichier image_class_diagram-1.svg
        """
        return FilePathHandler.get_diagram_path('image_class_diagram-1.svg')

    @staticmethod
    def get_flowchart_diagram_svg_old():
        """
        Retourne le chemin vers le fichier image_flowchart_diagram-1.svg

        Returns:
            (str) : Chemin complet vers le fichier image_flowchart_diagram-1.svg
        """
        return FilePathHandler.get_diagram_path('image_flowchart_diagram-1.svg')
