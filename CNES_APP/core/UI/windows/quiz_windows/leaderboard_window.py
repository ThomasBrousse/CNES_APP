import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from core.Quiz.statistics import Statistics
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, QFrame, QListWidget, QListWidgetItem)
from core.UI.Animation.animated_button import AnimatedButton
from PyQt5.QtCore import pyqtSignal
from core.filepath_handler import FilePathHandler

class leaderboard_window(QWidget):
    """
    Fenetre d'affichage du leaderboard
        -UI
        -Chargement des scores de tous les utilisateurs ayant exporté
    """
    switch_window = pyqtSignal(str)  # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self):
        super().__init__()
        self.initUI()

    def load_leaderboard(self):
        """
        Charge et affiche le leaderboard des scores depuis le fichier CSV de résultats
        """
        # Clear items
        if hasattr(self, 'leaderboard_list'):
            self.leaderboard_list.clear()

        # Load scores from the CSV results file
        csv_path = FilePathHandler.get_quiz_results_csv()
        user_scores = Statistics.load_scores_from_csv(csv_path)

        # Tri décroissant en fonction du score des users
        sorted_scores = sorted(user_scores.items(), key=lambda x: x[1], reverse=True)

        # Affichage
        for rank, (user, score) in enumerate(sorted_scores, start=1):
            item = QListWidgetItem(f"{rank} - {user}: {score} points")
            self.leaderboard_list.addItem(item)

    def showEvent(self, event):
        super().showEvent(event)
        self.load_leaderboard()

    def initUI(self):
        """
        Initialise l'UI du leaderboard
        """
        self.setWindowTitle("CNES APP - Leaderboard")
        self.setMinimumSize(900, 600)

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
        title_label = QLabel("Leaderboard")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(50)
        card_layout.addWidget(title_label)

        # ===== LEADERBOARD =====
        leaderboard_card = QFrame()
        leaderboard_card.setObjectName("leaderboard_card")
        leaderboard_layout = QVBoxLayout(leaderboard_card)
        leaderboard_layout.setContentsMargins(20, 20, 20, 20)
        leaderboard_layout.setSpacing(20)

        # Load scores from CSV
        csv_path = FilePathHandler.get_quiz_results_csv()
        user_scores = Statistics.load_scores_from_csv(csv_path)

        # Sort users by score descending
        sorted_scores = sorted(user_scores.items(), key=lambda x: x[1], reverse=True)

        # Display leaderboard
        self.leaderboard_list = QListWidget()
        self.leaderboard_list.setObjectName("leaderboard_list")
        self.leaderboard_list.setMaximumHeight(400)  # Set maximum height for scrolling
        self.leaderboard_list.setSelectionMode(QListWidget.NoSelection)  # Disable selection
        for rank, (user, score) in enumerate(sorted_scores, start=1):
            item = QListWidgetItem(f"{rank} - {user}: {score} points")
            self.leaderboard_list.addItem(item)

        leaderboard_layout.addWidget(self.leaderboard_list)

        card_layout.addWidget(leaderboard_card)

        # ===== BOUTON RETOUR =====
        back_btn = AnimatedButton("Back")
        back_btn.setObjectName("back_button")
        back_btn.clicked.connect(lambda: self.switch_window.emit("result"))
        card_layout.addWidget(back_btn, alignment=Qt.AlignRight)

        main_layout.addWidget(self.card)

        # ===== STYLE =====
        self.setStyleSheet("""
            QWidget {
                background-color: #F5F5F5;
                font-family: Arial;
            }

            #card {
                background-color: white;
                border: 1px solid #003366;
                border-radius: 15px;
            }

            #leaderboard_card {
                background-color: #E3F2FD;
                border-radius: 10px;
                border: 1px solid #003366;
            }

            #title {
                color: #003366;
                font-size: 24px;
                font-weight: bold;
            }

            QListWidget#leaderboard_list {
                background-color: white;
                border: 1px solid #BDBDBD;
                border-radius: 10px;
                padding: 10px;
                font-size: 18px;
            }

            QListWidget#leaderboard_list::item {
                padding: 5px;
                border-bottom: 1px solid #E0E0E0;
            }

            QPushButton#back_button {
                background-color: #424242;
                color: white;
                font-size: 18px;
                padding: 12px;
                border-radius: 10px;
                border: none;
            }

            QPushButton#back_button:hover {
                background-color: #616161;
            }
        """)