import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from core.Quiz.quiz import Quiz
from core.Quiz.statistics import Statistics
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, QFrame)
from core.UI.Animation.animated_button import AnimatedButton
from PyQt5.QtCore import pyqtSignal
from core.filepath_handler import FilePathHandler

class result_window(QWidget):
    """
    Fenetre d'affichage des résultats qu quiz (next window -> leaderboard ou menu)
    """
    switch_window = pyqtSignal(str) # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self, quiz, user):
        """
        Constructeur fenêtre de résultats

        Args:
            quiz (Quiz): L'objet Quiz contenant les questions et résultats
            user (User): L'utilisateur ayant participé au quiz
        """
        super().__init__()
        self.quiz = quiz
        self.user = user
        self.initUI()

    def export_results(self):
        """
        Exporte les résultats vers le csv
        Utilisable une fois par quiz
        """
        csv_path = FilePathHandler.get_quiz_results_csv()
        self.quiz.save_results_to_csv(self.user, csv_path)
        QMessageBox.information(self, "Export Successful", "Results have been exported to Quizz_Results.csv")
        self.user.has_exported = True
        self.export_btn.setEnabled(False)

    def initUI(self):
        """
        Initialise l'UI de la fenetre de résultats
        """
        self.setWindowTitle("CNES APP - Results")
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
        title_label = QLabel("Quiz Results")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(50)
        card_layout.addWidget(title_label)

        # ===== RÉSULTATS =====
        results_card = QFrame()
        results_card.setObjectName("results_card")
        results_layout = QHBoxLayout(results_card)
        results_layout.setContentsMargins(20, 20, 20, 20)
        results_layout.setSpacing(20)

        # Left side: Overall scores
        left_layout = QVBoxLayout()
        left_layout.setSpacing(20)

        # ==== NOM D'UTILISATEURR =====
        user_label = QLabel(f"User : {self.user.username}")
        user_label.setObjectName("user")
        user_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(user_label)

        score = self.quiz.calculate_score()
        accuracy = Statistics.overall_accuracy(self.quiz.results)

        score_label = QLabel(f"Score : {score}/{len(self.quiz.questions)}")
        score_label.setObjectName("result")
        score_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(score_label)

        accuracy_label = QLabel(f"Accuracy : {accuracy:.2f}%")
        accuracy_label.setObjectName("result")
        accuracy_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(accuracy_label)

        results_layout.addLayout(left_layout, 1)

        # Right side: Theme scores
        right_layout = QVBoxLayout()
        right_layout.setSpacing(20)
        theme_scores = Statistics.score_by_theme(self.quiz.results)
        for theme, score in theme_scores.items():
            theme_label = QLabel(f"{theme}: {score}")
            theme_label.setObjectName("theme_result")
            theme_label.setAlignment(Qt.AlignCenter)
            right_layout.addWidget(theme_label)

        results_layout.addLayout(right_layout, 1)

        card_layout.addWidget(results_card)

        # ===== BOUTONS =====
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)

        self.export_btn = AnimatedButton("Export")
        self.export_btn.setObjectName("export_button")
        self.export_btn.setFixedHeight(50)
        self.export_btn.clicked.connect(self.export_results)
        if self.user.has_exported:
            self.export_btn.setEnabled(False)
        buttons_layout.addWidget(self.export_btn)
        

        leaderboard_btn = AnimatedButton("Leaderboard")
        leaderboard_btn.setObjectName("leaderboard_button")
        leaderboard_btn.setFixedHeight(50)
        leaderboard_btn.clicked.connect(lambda: self.switch_window.emit("leaderboard"))
        buttons_layout.addWidget(leaderboard_btn)

        card_layout.addLayout(buttons_layout)

        # ===== BOUTON RETOUR =====
        back_btn = AnimatedButton("Menu")
        back_btn.setObjectName("back_button")
        back_btn.clicked.connect(lambda: self.switch_window.emit("main"))
        card_layout.addWidget(back_btn, alignment=Qt.AlignRight)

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

            #results_card {
                background-color: #43339d;
                border-radius: 15px;
                border: 2px solid white;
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

            QLabel#user {
                color: #43339d;
                font-size: 20px;
                font-weight: bold;
                background-color: #ffb921;
                padding: 15px;
                border-radius: 15px;
            }

            QLabel#result {
                color: #43339d;
                font-size: 20px;
                font-weight: bold;
                background-color: white;
                padding: 15px;
                border-radius: 15px;
            }

            QLabel#theme_result {
                color: #43339d;
                font-size: 18px;
                font-weight: bold;
                background-color: #e0e0e0;
                padding: 10px;
                border-radius: 10px;
            }

            QPushButton#export_button {
                background-color: #43339d;
                color: white;
                font-size: 16px;
                padding: 10px;
                border-radius: 12px;
            }

            QPushButton#export_button:hover {
                background-color: #5a4ccf;
            }
                           
            QPushButton#export_button:disabled {
                background-color: #cccccc;
                color: #666666;
            }
                           
            QPushButton#leaderboard_button {
                background-color: #43339d;
                color: white;
                font-size: 16px;
                padding: 10px;
                border-radius: 12px;
            }

            QPushButton#leaderboard_button:hover {
                background-color: #5a4ccf;
            }          

            QPushButton#back_button {
                background-color: #cc3d6a;
                border: 2px solid white;
                color: white;
                font-size: 18px;
                padding: 12px;
                border-radius: 14px;
            }

            QPushButton#back_button:hover {
                background-color: #b4355d;
            }
        """)