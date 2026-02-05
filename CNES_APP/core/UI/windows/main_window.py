import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from core.UI.Animation.animated_button import AnimatedButton

from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal

class main_window(QWidget):
    switch_window = pyqtSignal(str) # Signal pour indiquer au contrôleur quelle fenêtre lancer

    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        """
        UI fenêtre principale
        """
        self.setWindowTitle("Application CNES")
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
        title_label = QLabel("CNES APP")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFixedHeight(80)
        card_layout.addWidget(title_label)

        # ===== BOUTONS =====
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(20)

        self.quiz_btn = AnimatedButton("Quiz")
        self.quiz_btn.setObjectName("main_button")
        self.quiz_btn.setMinimumWidth(300)
        self.quiz_btn.clicked.connect(lambda: self.switch_window.emit("user"))
        btn_layout.addWidget(self.quiz_btn, alignment=Qt.AlignCenter)

        self.word_btn = AnimatedButton("Word Export")
        self.word_btn.setObjectName("main_button")
        self.word_btn.setMinimumWidth(300)
        self.word_btn.clicked.connect(lambda: self.switch_window.emit("word"))
        btn_layout.addWidget(self.word_btn, alignment=Qt.AlignCenter)

        self.tools_btn = AnimatedButton("Tools")
        self.tools_btn.setObjectName("main_button")
        self.tools_btn.setMinimumWidth(300)
        self.tools_btn.clicked.connect(lambda: self.switch_window.emit("tools"))
        btn_layout.addWidget(self.tools_btn, alignment=Qt.AlignCenter)

        # ===== BOUTTON QUITTER =====
        btn_layout.addStretch()
        self.quit_btn = AnimatedButton("Quit")
        self.quit_btn.setObjectName("quit_button")
        self.quit_btn.clicked.connect(self.close)
        self.quit_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        btn_layout.addWidget(self.quit_btn, alignment=Qt.AlignRight)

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
                border: 1px solid white;
                color: white;
                font-size: 18px;
                padding: 12px 8px;
                border-radius: 14px;
            }

            QPushButton#main_button:hover {
                background-color: #5a4ccf;
            }

            QPushButton#quit_button {
                background-color: #cc3d6a;
                color: white;
                font-size: 16px;
                padding: 10px;
                border: 2px solid white;
                border-radius: 12px;
            }

            QPushButton#quit_button:hover {
                background-color: #b4355d;
            }
        """)
