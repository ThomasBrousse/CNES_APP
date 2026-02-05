import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from core.UI.Animation.animated_button import AnimatedButton
from core.Quiz.user import User
from core.Quiz.user import User

from PyQt5.QtCore import Qt
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QFrame)


class user_window(QWidget):
    """
    Fenêtre de saisie du nom d'utilisateur pour lancer le quiz (next window -> questin_window)
    """
    switch_window = pyqtSignal(str, object) # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self):
        """
        Initialise la fenêtre de saisie du nom d'utilisateur
        """
        super().__init__()
        self.initUI()

    def initUI(self):
        """
        Initialise l'UI de la fenetre, saisie du nom d'utilisateur
        """
        self.setWindowTitle("CNES APP - User")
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
        title_label = QLabel("Enter a username")
        title_label.setObjectName("title")
        title_label.setFixedHeight(50)
        title_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(title_label)

        # ===== CHAMP UTILISATEUR =====
        user_layout = QVBoxLayout()
        user_layout.setSpacing(10)

        user_label = QLabel("Pseudo :")
        user_label.setObjectName("user_label")
        user_layout.addWidget(user_label)

        self.user_input = QLineEdit()
        self.user_input.setObjectName("user_input")
        self.user_input.setPlaceholderText("Enter your pseudo ...")
        user_layout.addWidget(self.user_input)

        card_layout.addLayout(user_layout)

        # ===== BOUTON COMMENCER =====
        start_btn = AnimatedButton("Launch Quiz !")
        start_btn.setObjectName("start_button")
        start_btn.clicked.connect(self.start_quiz)
        card_layout.addWidget(start_btn, alignment=Qt.AlignCenter)

        # ===== BOUTON RETOUR =====
        back_btn = AnimatedButton("Back")
        back_btn.setObjectName("back_button")
        back_btn.clicked.connect(lambda: self.switch_window.emit("main", None)) #Le signal est défini comme : pyqtSignal(str, object) ici
        card_layout.addWidget(back_btn, alignment=Qt.AlignRight)

        main_layout.addWidget(self.card)

        # ===== STYLE =====
        self.setStyleSheet("""
            QWidget {
                background-color: #ECECEC;
                font-family: Arial;
            }

            #card {
                background-color: #B0B0B0; /* gris */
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

            QLabel#user_label {
                background-color: transparent;
                color: #43339d;
                font-size: 18px;
                font-weight: bold;
            }

            QLineEdit#user_input {
                background-color: white;
                padding: 10px;
                border-radius: 10px;
                font-size: 16px;
                border: 2px solid #43339d;
            }

            QPushButton#start_button {
                background-color: #cc3d6a;
                color: white;
                font-size: 18px;
                padding: 12px;
                border-radius: 14px;
            }

            QPushButton#start_button:hover {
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
                background-color: #5a4ccf;
            }
        """)

    def start_quiz(self):
        username = self.user_input.text().strip()
        if not username:
            QMessageBox.warning(self, "Attention", "Veuillez entrer un nom d'utilisateur.")
            return

        current_user = User(username)
        self.switch_window.emit("question", current_user) #Ici le switch doit aussi passer le nom de l'utilisateur à la fenetre suivante
        self.close()
