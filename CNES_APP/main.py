import sys, os
import multiprocessing
sys.path.append(os.path.dirname(__file__))  # Project root

from core.UI.window_manager import window_manager
from PyQt5.QtWidgets import QApplication

if __name__ == "__main__":
    """
    Point d'entrée du programme 
    """
    multiprocessing.freeze_support()
    app = QApplication(sys.argv)
    controller = window_manager()   # Instance de window_manager qui instancie toutes les autres fenetres
    sys.exit(app.exec_())   #Start application