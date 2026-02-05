import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from core.Quiz.quiz import Quiz
from core.Quiz.user import User
from core.UI.Animation.animated_button import AnimatedButton
from core.UI.Animation.animated_radio_button import AnimatedRadioButton
from core.filepath_handler import FilePathHandler

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton, QButtonGroup, QMessageBox, QFrame)

class question_window(QWidget):
    """
    Fenetre d'affichage et de gestion des questions :
        -UI
        -Load les questions
        -Changer de question
        -Enregistre les réponses
    """
    switch_window = pyqtSignal(str) # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self, user=None):
        """
        Initialise la fenêtre de questions

        Args:
            user (User, optional): L'utilisateur participant au quiz (normalment enregistré dans user_window) 
                                    Défaut à User("Utilisateur_inconnu")
        """
        super().__init__()
        self.quiz = Quiz()
        if user is None:
            user = User("Utilisateur_inconnu")
        self.user = user
        self.current_question_index = 0
        self.initUI()
        self.load_questions()

    def initUI(self):
        self.setWindowTitle("CNES APP - Questions")
        self.setMinimumSize(700, 450)

        # ===== FOND GLOBAL =====
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # ===== MAIN WIDGET : GRIS =====
        self.card = QFrame()
        self.card.setObjectName("card")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(20, 40, 20, 20)  # marge pour badge
        card_layout.setSpacing(20)

        # ===== BADGE QUESTION_PROGRESS =====
        self.progress_label = QLabel("QUESTION_PROGRESS", self.card)
        self.progress_label.setObjectName("progress")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setFixedHeight(40)
        self.progress_label.setFixedWidth(160)
        # Badge flottant en haut, aligné au milieu avec le haut de la box enfant
        self.progress_label.move((self.card.width() - self.progress_label.width()) // 2, 20)

        # ===== BOX ENFANT : VIOLETTE =====
        self.child_box = QFrame()
        self.child_box.setObjectName("child_box")
        self.child_box_layout = QVBoxLayout(self.child_box)
        self.child_box_layout.setContentsMargins(20, 40, 20, 20)  # padding interne
        self.child_box_layout.setSpacing(20)
        self.progress_label.raise_() #S'assure que le widget QUESTION_PROGRESS est au dessus

        # ===== TEXTE DE LA QUESTION =====
        self.question_label = QLabel("Question")
        self.question_label.setWordWrap(True)
        self.question_label.setAlignment(Qt.AlignCenter)
        self.question_label.setObjectName("question")
        self.child_box_layout.addWidget(self.question_label)

        # ===== OPTIONS DE REPONSE =====
        self.options_group = QButtonGroup()
        options_container = QWidget()
        options_container.setObjectName("options_container")
        options_layout = QHBoxLayout(options_container)
        options_layout.setSpacing(20)

        self.option_buttons = []
        self.layout = QVBoxLayout()
        options_layout.addLayout(self.layout)

        for i in range(4):
            btn = QRadioButton(f"Option {i+1}")
            btn.setObjectName("option")
            self.options_group.addButton(btn, i)
            self.option_buttons.append(btn)
            self.layout.addWidget(btn)
            
        self.child_box_layout.addWidget(options_container)

        # ===== BOUTON VALIDER =====
        self.validate_button = AnimatedButton("Valider ✓")
        self.validate_button.setObjectName("validate")
        self.validate_button.clicked.connect(self.next_question)
        card_layout.addWidget(self.child_box)
        card_layout.addWidget(self.validate_button)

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

            #child_box {
                background-color: #43339d; /* violet */
                border-radius: 18px;
            }

            #progress {
                background-color: white;
                color: #43339d;
                font-weight: bold;
                font-size: 14px;
                border-radius: 20px;
                border: 3px solid #43339d;
            }

            #question {
                color: white;
                background-color: transparent;
                font-size: 24px;
                font-weight: bold;
            }

            QRadioButton#option {
                background-color: white;
                padding: 12px 12px 12px 11px; /* haut, droite, bas, gauche */
                border-radius: 22px;
                font-size: 18px;
                color: #43339d;
                font-weight: 600;
            }

            QRadioButton#option::indicator {
                width: 22px;
                height: 22px;
                border-radius: 11px;
                background-color: #43339d;
            }

            QRadioButton#option:checked {
                background-color: #ffb921; 
            }

            QPushButton#validate {
                background-color: #cc3d6a;
                color: white;
                font-size: 16px;
                padding: 12px;
                border-radius: 14px;
            }

            QPushButton#validate:hover {
                background-color: #b4355d;
            }

            #options_container {
                background-color: transparent;
            }
        """)

    def load_questions(self):
        """
        Charge les questions depuis le CSV, affiche la 1ere question
        """
        csv_file = FilePathHandler.get_quiz_input_csv()
        self.quiz.load_from_csv(csv_file)
        self.show_question()

    def show_question(self):
        """
        Affiche la question actuelle et les options de réponse
        """
        if self.current_question_index < len(self.quiz.questions):
            q = self.quiz.questions[self.current_question_index]

            self.progress_label.setText(
                f"QUESTION {self.current_question_index + 1} / {len(self.quiz.questions)}"
            )
            self.question_label.setText(q.text)

            # Clear boutons existants
            for button in self.option_buttons:
                button.setParent(None)
            self.option_buttons = []
            self.options_group = QButtonGroup()  # Reset

            # Recréer boutons
            for i, choice in enumerate(q.choices):
                btn = AnimatedRadioButton(choice)
                btn.setObjectName("option")
                self.options_group.addButton(btn, i)
                self.layout.addWidget(btn)
                self.option_buttons.append(btn)
        else:
            self.show_results()

    def next_question(self):
        """
        Valide la réponse sélectionnée, enregistre la réponse et passe à la question suivante 
        """
        selected = self.options_group.checkedButton()
        if not selected:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner une réponse.")
            return

        answer = selected.text()
        self.user.answer(
            self.quiz.questions[self.current_question_index].text,
            answer
        )
        self.quiz.answer_question(self.current_question_index, answer)

        self.current_question_index += 1
        self.show_question()

    def resizeEvent(self, event):
        """
        Gère le redimensionnement de la fenêtre et repositionne le label de progression à la bonne position

        Args:
            event (QResizeEvent): Evénement de redimensionnement
        """
        super().resizeEvent(event)
        # Repositionner le widget "Question x/n)" lors du redimensionnement
        self.progress_label.move((self.card.width() - self.progress_label.width()) // 2, 20)
        self.progress_label.raise_()

    def show_results(self):
        """
        Switch vers la fenetre suivante : results_window, close la fenetre actuelle
        """
        self.switch_window.emit("result")
        self.close()
