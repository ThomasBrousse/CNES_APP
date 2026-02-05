import os, sys, subprocess

# Installe PyQt5 au lancement si non présent dans l'environement
try:
    from PyQt5.QtWidgets import QApplication
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
    from PyQt5.QtWidgets import QApplication
  
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from core.UI.windows.main_window import main_window
from core.UI.windows.quiz_windows.question_window import question_window
from core.UI.windows.quiz_windows.result_window import result_window
from core.UI.windows.quiz_windows.user_window import user_window
from core.UI.windows.quiz_windows.leaderboard_window import leaderboard_window
from core.UI.windows.word_window import word_window
from core.UI.windows.appTools_window import appTools_window

class window_manager:
    r"""
    La classe est est responsable de :
        - Instancier de toutes les fenêtres de l'application
        - Connexion des signaux de navigation inter-fenêtres (switch_window)
        - Gestion des affichages (show / hide) des fenêtres
        - Choix de la fenêtre active

    Avec le manager, les fenêtres ne communiquent jamais directement
    entre elles mais émettent en indiquant la fenêtre cible. La classe
    décide alors de l'action à exécuter
    """

    def __init__(self):
        #Instances des fenêtres de l'appli
        self.main = main_window()
        self.user = user_window()
        self.question = question_window()
        self.result = None
        self.leaderboard = leaderboard_window()
        self.word = word_window()
        self.tools = appTools_window()

        # Connecter les signaux de switch_window de chaque fenêtre
        self.main.switch_window.connect(self.switch)
        self.user.switch_window.connect(self.switch)
        self.question.switch_window.connect(self.switch)
        self.leaderboard.switch_window.connect(self.switch)
        self.word.switch_window.connect(self.switch)
        self.tools.switch_window.connect(self.switch)

        #Au lancement, affiche main_window
        self.current = self.main
        self.current.show()

    def switch(self, window_name, user=None):
        """
        Change la fenêtre active en fonction du nom passé en paramètre

        Args:
            window_name (str): Nom de la fenêtre à afficher : 
                ('main', 'user', 'question', 'result', 'leaderboard', 'word', 'tools')
            user (object, optional): L'utilisateur pour initialiser certaines fenêtres (ex : question_window)
        """
        #Cache la fenêtre courrante (qui appelle la méthode)
        self.current.hide()

        # Choisir quelle fenêtre afficher
        if window_name == "main":
            self.current = self.main
        #Gestion des fenetres pour le quizz user_window -> question_window -> result_window et/ou -> leaderboard_window
        elif window_name == "user":
            self.current = self.user
        elif window_name == "question":
            self.question = question_window(user)
            self.question.switch_window.connect(self.switch)
            self.current = self.question
        elif window_name == "result":
            self.result = result_window(self.question.quiz, self.question.user)
            self.result.switch_window.connect(self.switch)
            self.current = self.result
        elif window_name == "leaderboard":
            self.current = self.leaderboard

        elif window_name == "word":
            self.current = self.word
        elif window_name == "tools":
            self.current = self.tools

        self.current.show()