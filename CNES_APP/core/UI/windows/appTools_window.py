import sys, os
import subprocess
import threading
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.UI.Animation.animated_button import AnimatedButton
from core.Services import diagram_service
from core.Services.doc_service import DocService

from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy, QTextEdit, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal, QThread, pyqtSlot, QMetaObject, Q_ARG, QTimer

class appTools_window(QWidget):
    """
    Fenêtre d'outils de l'application pour exécuter les tests et générer/visualiser diagrammes et documentation
    """
    switch_window = pyqtSignal(str) # Signal pour indiquer au contrôleur quelle fenêtre lancer
    log_signal = pyqtSignal(str) # Signal pour mettre à jour le log depuis les threads

    def __init__(self):
        super().__init__()
        self.doc_service = DocService()
        self.log_signal.connect(self.log_message) # Connecter le signal au slot
        self.initUI()

    def initUI(self):
        """
        UI de la fenetre
        """
        self.setWindowTitle("CNES APP - Services")
        self.setMinimumSize(800, 600)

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

        # ===== DESCRIPTION =====
        desc_label = QLabel("App Tools")
        desc_label.setObjectName("description")
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setFixedHeight(80)
        card_layout.addWidget(desc_label)

        # ===== BOUTONS SERVICES =====
        services_layout = QVBoxLayout()
        services_layout.setSpacing(15)

        # Testing Section
        self.test_btn = AnimatedButton("Run Tests (pytest)")
        self.test_btn.setObjectName("service_button")
        self.test_btn.setMinimumWidth(400)
        self.test_btn.clicked.connect(self.run_tests)
        services_layout.addWidget(self.test_btn, alignment=Qt.AlignCenter)

        # Diagram Section
        diagram_btns_layout = QHBoxLayout()
        diagram_btns_layout.setSpacing(10)

        self.gen_diagram_btn = AnimatedButton("Generate Class Diagram")
        self.gen_diagram_btn.setObjectName("service_button")
        self.gen_diagram_btn.clicked.connect(self.generate_class_diagram)
        diagram_btns_layout.addWidget(self.gen_diagram_btn)

        self.vis_class_btn = AnimatedButton("Compile/View Class Diagram")
        self.vis_class_btn.setObjectName("service_button")
        self.vis_class_btn.clicked.connect(lambda: self.visualize_diagram('class'))
        diagram_btns_layout.addWidget(self.vis_class_btn)

        self.vis_flowchart_btn = AnimatedButton("Compile/View Flowchart")
        self.vis_flowchart_btn.setObjectName("service_button")
        self.vis_flowchart_btn.clicked.connect(lambda: self.visualize_diagram('flowchart'))
        diagram_btns_layout.addWidget(self.vis_flowchart_btn)

        services_layout.addLayout(diagram_btns_layout)

        # Documentation Section
        docs_btns_layout = QHBoxLayout()
        docs_btns_layout.setSpacing(10)

        self.gen_docs_btn = AnimatedButton("Generate Sphinx")
        self.gen_docs_btn.setObjectName("service_button")
        self.gen_docs_btn.clicked.connect(self.generate_documentation)
        docs_btns_layout.addWidget(self.gen_docs_btn)

        self.open_docs_btn = AnimatedButton("Open HTML Docs")
        self.open_docs_btn.setObjectName("service_button")
        self.open_docs_btn.clicked.connect(self.open_documentation)
        docs_btns_layout.addWidget(self.open_docs_btn)

        services_layout.addLayout(docs_btns_layout)

        # ===== LOG OUTPUT AREA =====
        self.log_text = QTextEdit()
        self.log_text.setObjectName("log_area")
        self.log_text.setMaximumHeight(400)
        self.log_text.setReadOnly(True)
        self.log_text.setPlainText("Ready to execute services...\n")
        services_layout.addWidget(self.log_text)

        card_layout.addLayout(services_layout)

        # Back button (bottom right)
        self.back_btn = AnimatedButton("Back")
        self.back_btn.setObjectName("back_button")
        self.back_btn.clicked.connect(lambda: self.switch_window.emit("main"))
        card_layout.addWidget(self.back_btn, alignment=Qt.AlignRight)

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

            #description {
                color: #2E236F;
                background-color: #ffbc53;
                border: 3px solid #43339d;
                font-size: 22px;
                font-weight: bold;
                padding: 14px 22px;
                border-radius: 16px;
            }

            #section_label {
                color: #2E236F;
                font-size: 18px;
                font-weight: bold;
                padding: 5px;
                margin-top: 10px;
            }

            QPushButton#service_button {
                background-color: #43339d;
                border: 2px solid white;
                color: white;
                font-size: 14px;
                padding: 10px 15px;
                border-radius: 12px;
                min-width: 120px;
            }

            QPushButton#service_button:hover {
                background-color: #5a4ccf;
                border: 2px solid #ffbc53;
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
            
            #log_area {
                background-color: #f8f9fa;
                border: 2px solid #43339d;
                border-radius: 8px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
                padding: 5px;
            }
        """)

    def log_message(self, message):
        """
        Ajoute un message à la zone de log

        Args:
            message (str): Le message à ajouter au log
        """
        current_text = self.log_text.toPlainText()
        self.log_text.setPlainText(current_text + message + "\n")
        # Scroll to bottom
        cursor = self.log_text.textCursor()
        cursor.movePosition(cursor.End)
        self.log_text.setTextCursor(cursor)

    def run_tests(self):
        """
        Exécute la suite de tests pytest
        ⚠️ Cette fonction utilise les Threads pour run, ne fonctionne pas quand le programme est compilé (pour l'instant) ⚠️
        """
        self.log_signal.emit("🔄 Running pytest test suite...")

        def run_test_thread():
            try:
                # Check if running as frozen executable
                if getattr(sys, 'frozen', False):
                    # Can't run pytest from frozen exe - warn user
                    self.log_signal.emit("⚠️ Tests cannot be run from compiled executable")
                    self.log_signal.emit("💡 Please run tests using: python -m pytest from source code")
                    return
                
                # Get the project root directory
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                test_file = os.path.join(project_root, "core", "Services", "test_service.py")

                # Run pytest (only in development)
                result = subprocess.run([
                    sys.executable, "-m", "pytest", test_file, "--tb=short", "-q"
                ], capture_output=True, text=True, cwd=project_root)

                if result.returncode == 0:
                    self.log_signal.emit("✅ All tests passed!")
                    self.log_signal.emit(f"Output: {result.stdout.strip()}")
                else:
                    self.log_signal.emit("❌ Some tests failed!")
                    self.log_signal.emit(f"Output: {result.stdout.strip()}")
                    if result.stderr:
                        self.log_signal.emit(f"Errors: {result.stderr.strip()}")

            except Exception as e:
                self.log_signal.emit(f"❌ Error running tests: {str(e)}")

        # Run in separate thread to avoid blocking UI
        thread = threading.Thread(target=run_test_thread)
        thread.daemon = True
        thread.start()

    def generate_class_diagram(self):
        """
        Génère le diagramme de classes en utilisant diagram_service
        ⚠️ Cette fonction utilise les Threads pour run, ne fonctionne pas quand le programme est compilé (pour l'instant) ⚠️
        """
        self.log_signal.emit("🔄 Generating class diagram...")

        def generate_thread():
            try:
                # Check if running as frozen executable
                if getattr(sys, 'frozen', False):
                    self.log_signal.emit("⚠️ Class diagram generation cannot be run from compiled executable")
                    self.log_signal.emit("💡 Please run from source code using: python main.py")
                    self.log_signal.emit("💡 Reason: pymermaider requires Python interpreter access")
                    return
                
                diagram_service.generate_class_diagram()
                self.log_signal.emit("✅ Class diagram generated successfully!")
                self.log_signal.emit("📁 Check the 'diagram' folder for class_diagram.md or click on compile/view diagrams")
            except Exception as e:
                self.log_signal.emit(f"❌ Error generating diagram: {str(e)}")

        thread = threading.Thread(target=generate_thread)
        thread.daemon = True
        thread.start()

    def visualize_diagram(self, diagram_type):
        """
        Visualise le diagramme en utilisant diagram_service
        ⚠️ Cette fonction utilise les Threads pour run, ne fonctionne pas quand le programme est compilé (pour l'instant) ⚠️

        Args:
            diagram_type (str): Le type de diagramme ('class' ou 'flowchart')
        """
        diagram_name = "Class Diagram" if diagram_type == 'class' else "Flowchart"
        self.log_signal.emit(f"🔄 Compiling {diagram_name}...")

        def visualize_thread():
            try:
                diagram_service.visualize_diagram(diagram_type)
                self.log_signal.emit(f"✅ {diagram_name} compiled successfully!")
                self.log_signal.emit("📁 Check the 'diagram' folder for image_class_diagram.svg, svg is opening ...")
                self.log_signal.emit(f"🔄 Opening {diagram_name}...")
                diagram_service.open_svg(diagram_type)
                self.log_signal.emit(f"✅ {diagram_name} opened successfully!")
            except Exception as e:
                self.log_signal.emit(f"❌ Error opening {diagram_name}: {str(e)}")

        thread = threading.Thread(target=visualize_thread)
        thread.daemon = True
        thread.start()

    def generate_documentation(self):
        """
        Génère la documentation Sphinx
        ⚠️ Cette fonction utilise les Threads pour run, ne fonctionne pas quand le programme est compilé (pour l'instant) ⚠️
        """
        self.log_signal.emit("🔄 Generating Sphinx documentation... (takes a few seconds)")

        def generate_docs_thread():
            try:
                # Check if running as frozen executable
                if getattr(sys, 'frozen', False):
                    self.log_signal.emit("⚠️ Sphinx documentation generation cannot be run from compiled executable")
                    self.log_signal.emit("💡 Please run from source code using: python main.py")
                    self.log_signal.emit("💡 Reason: Sphinx requires Python interpreter and source code access")
                    return
                
                success = self.doc_service.build_html()
                if success:
                    self.log_signal.emit("✅ Sphinx documentation generated successfully!")
                    self.log_signal.emit("📁 Check the 'docs/_build/html' folder or click on open HTML")
                else:
                    self.log_signal.emit("❌ Failed to generate documentation!")
            except Exception as e:
                self.log_signal.emit(f"❌ Error generating documentation: {str(e)}")

        thread = threading.Thread(target=generate_docs_thread)
        thread.daemon = True
        thread.start()

    def open_documentation(self):
        """
        Ouvre la documentation HTML dans le navigateur
        ⚠️ Cette fonction utilise les Threads pour run, ne fonctionne pas quand le programme est compilé (pour l'instant) ⚠️
        """
        self.log_signal.emit("🔄 Opening HTML documentation...")

        def open_docs_thread():
            try:
                success = self.doc_service.open_docs()
                if success:
                    self.log_signal.emit("✅ HTML documentation opened in browser!")
                else:
                    self.log_signal.emit("❌ Failed to open documentation!")
                    self.log_signal.emit("💡 Try generating documentation first")
            except Exception as e:
                self.log_signal.emit(f"❌ Error opening documentation: {str(e)}")

        thread = threading.Thread(target=open_docs_thread)
        thread.daemon = True
        thread.start()