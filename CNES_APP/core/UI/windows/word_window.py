import sys
import os
import subprocess

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from core.Word.word_reader import read_word_document
from core.Word.json_export import export_to_json
from core.Word.yaml_export import export_to_yaml
from core.filepath_handler import FilePathHandler
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, QFrame)
from core.UI.Animation.animated_button import AnimatedButton
from PyQt5.QtCore import Qt, pyqtSignal

class word_window(QWidget):
    switch_window = pyqtSignal(str) # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self):
        super().__init__()
        self.data = None  # To store extracted data
        self.initUI()

    def initUI(self):
        self.setWindowTitle("CNES APP - Word")
        self.setMinimumSize(700, 450)

        # ===== FOND GLOBAL =====
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # ===== MAIN CARD =====
        self.card = QFrame()
        self.card.setObjectName("card")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(20, 40, 20, 20)
        card_layout.setSpacing(30)

        # ===== TITRE =====
        title_label = QLabel("Word Document Export")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(80)
        card_layout.addWidget(title_label)

        # ===== BOUTTONS =====
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(20)

        # ===== LECTURE WORD BOUTTON =====
        self.read_btn = AnimatedButton("Lire le Document Word")
        self.read_btn.setObjectName("main_button")
        self.read_btn.clicked.connect(self.read_word_doc)
        btn_layout.addWidget(self.read_btn)

        # ===== EXPORT BOUTTONS =====
        export_layout = QHBoxLayout()
        export_layout.setSpacing(20)

        self.export_json_btn = AnimatedButton("Exporter en JSON")
        self.export_json_btn.setObjectName("export_button")
        self.export_json_btn.clicked.connect(self.export_json)
        self.export_json_btn.setEnabled(False)  # Désactivé tant que la lecture du word a pas été effectuée
        export_layout.addWidget(self.export_json_btn)

        self.export_yaml_btn = AnimatedButton("Exporter en YAML")
        self.export_yaml_btn.setObjectName("export_button")
        self.export_yaml_btn.clicked.connect(self.export_yaml)
        self.export_yaml_btn.setEnabled(False)  # Désactivé tant que la lecture du word a pas été effectuée
        export_layout.addWidget(self.export_yaml_btn)

        btn_layout.addLayout(export_layout)

        # ===== BOUTTONS D'OUVERTURE DE FICHIERS =====
        open_layout = QHBoxLayout()
        open_layout.setSpacing(20)

        self.open_json_btn = AnimatedButton("Ouvrir JSON")
        self.open_json_btn.setObjectName("open_button")
        self.open_json_btn.clicked.connect(self.open_json)
        open_layout.addWidget(self.open_json_btn)

        self.open_yaml_btn = AnimatedButton("Ouvrir YAML")
        self.open_yaml_btn.setObjectName("open_button")
        self.open_yaml_btn.clicked.connect(self.open_yaml)
        open_layout.addWidget(self.open_yaml_btn)

        btn_layout.addLayout(open_layout)

        # ===== BOUTTON RETOUR =====
        back_btn = AnimatedButton("Back")
        back_btn.setObjectName("back_button")
        back_btn.clicked.connect(lambda: self.switch_window.emit("main"))
        btn_layout.addWidget(back_btn, alignment=Qt.AlignRight)

        card_layout.addLayout(btn_layout)
        main_layout.addWidget(self.card)

        # ===== STYLE =====
        self.setStyleSheet("""
            QWidget {
                background-color: #ECECEC;
                font-family: Arial;
            }

            #card {
                background-color: #B0B0B0;
                border-radius: 20px;
            }

            #title {
                color: #2E236F;
                background-color: #ffbc53;
                border: 3px solid #43339d;
                font-size: 22px;
                font-weight: bold;
                padding: 14px 22px;
                border-radius: 16px;
            }

            QPushButton#main_button {
                background-color: #43339d;
                color: white;
                font-size: 18px;
                padding: 12px;
                border-radius: 14px;
            }

            QPushButton#main_button:hover {
                background-color: #5a4ccf;
            }

            QPushButton#export_button {
                background-color: #ffb921;
                color: #43339d;
                font-size: 16px;
                padding: 10px;
                border-radius: 12px;
            }

            QPushButton#export_button:hover {
                background-color: #e6a61e;
            }

            QPushButton#export_button:disabled {
                background-color: #cccccc;
                color: #666666;
            }

            QPushButton#open_button {
                background-color: #cc3d6a;
                color: white;
                font-size: 16px;
                padding: 10px;
                border-radius: 12px;
            }

            QPushButton#open_button:hover {
                background-color: #b4355d;
            }

            QPushButton#back_button {
                background-color: #43339d;
                color: white;
                font-size: 16px;
                padding: 10px;
                border-radius: 12px;
            }

            QPushButton#back_button:hover {
                background-color: #555555;
            }
        """)

    def read_word_doc(self):
        """
        Lit le document Word et en extrait les données
        """
        try:
            docx_path = FilePathHandler.get_data_input_path('docx_nc_sample_test.docx')
            if not os.path.exists(docx_path):
                QMessageBox.warning(self, "Erreur", f"Fichier non trouvé: {docx_path}")
                return

            self.data = read_word_document(docx_path)
            QMessageBox.information(self, "OK", "Lecture document réussie!")
            self.export_json_btn.setEnabled(True)
            self.export_yaml_btn.setEnabled(True)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la lecture du document: {str(e)}")

    def export_json(self):
        """
        Exporte word data vers JSON file
        """
        if self.data is None:
            QMessageBox.warning(self, "Attention", "Veuillez d'abord lire le document Word.")
            return

        try:
            json_path = FilePathHandler.get_word_data_json()
            export_to_json(self.data, json_path)
            QMessageBox.information(self, "OK", f"Données exportées vers {json_path}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export JSON: {str(e)}")

    def export_yaml(self):
        """
        Exporte word data vers YAML file
        """
        if self.data is None:
            QMessageBox.warning(self, "Attention", "Veuillez d'abord lire le document Word.")
            return

        try:
            yaml_path = FilePathHandler.get_word_data_yaml()
            export_to_yaml(self.data, yaml_path)
            QMessageBox.information(self, "Succès", f"Données exportées vers {yaml_path}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'export YAML: {str(e)}")

    def open_json(self):
        """
        Open JSON file
        """
        json_path = FilePathHandler.get_word_data_json()
        if os.path.exists(json_path):
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(json_path)
                else:  # macOS, Linux
                    subprocess.run(['xdg-open', json_path])
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le fichier JSON: {str(e)}")
        else:
            QMessageBox.warning(self, "Attention", "Le fichier JSON n'existe pas. Veuillez d'abord l'exporter.")

    def open_yaml(self):
        """
        Open YAML file
        """
        yaml_path = FilePathHandler.get_word_data_yaml()
        if os.path.exists(yaml_path):
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(yaml_path)
                else:  # macOS, Linux
                    subprocess.run(['xdg-open', yaml_path])
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le fichier YAML: {str(e)}")
        else:
            QMessageBox.warning(self, "Attention", "Le fichier YAML n'existe pas. Veuillez d'abord l'exporter.")
