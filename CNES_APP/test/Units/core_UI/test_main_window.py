"""

import sys
import os
import unittest
from unittest.mock import MagicMock

# Add the project root to sys.path to allow imports from core
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtTest import QTest
from PyQt5.QtCore import Qt

from core.UI.windows.main_window import main_window

class TestMainWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create QApplication instance for testing
        cls.app = QApplication.instance()
        if cls.app is None:
            cls.app = QApplication(sys.argv)

    def setUp(self):
        self.main_win = main_window()

    def tearDown(self):
        self.main_win.close()

    def test_window_initialization(self):
        #Test that the main window initializes correctly.
        self.assertEqual(self.main_win.windowTitle(), "Application CNES")
        self.assertEqual(self.main_win.minimumSize().width(), 700)
        self.assertEqual(self.main_win.minimumSize().height(), 450)

    def test_title_label(self):
        #Test that the title label is present and correct
        title_label = self.main_win.findChild(QLabel, "title")
        self.assertIsNotNone(title_label)
        self.assertEqual(title_label.text(), "Application CNES")

    def test_buttons_exist(self):
        #Test that all main buttons are created
        quiz_btn = self.main_win.findChild(QPushButton, "main_button")
        # Note: Multiple buttons have the same objectName, so findChild might not work as expected
        # Instead, check that the buttons are attributes of the window
        self.assertTrue(hasattr(self.main_win, 'quiz_btn'))
        self.assertTrue(hasattr(self.main_win, 'word_btn'))
        self.assertTrue(hasattr(self.main_win, 'tools_btn'))
        self.assertTrue(hasattr(self.main_win, 'quit_btn'))

    def test_button_texts(self):
        #Test that buttons have the correct text
        self.assertEqual(self.main_win.quiz_btn.text(), "Quiz")
        self.assertEqual(self.main_win.word_btn.text(), "Word Export")
        self.assertEqual(self.main_win.tools_btn.text(), "Outils")
        self.assertEqual(self.main_win.quit_btn.text(), "Quitter ❌")

    def test_quiz_button_signal(self):
        #Test that clicking the quiz button emits the correct signal
        signal_emitted = []

        def signal_handler(window_name):
            signal_emitted.append(window_name)

        self.main_win.switch_window.connect(signal_handler)
        QTest.mouseClick(self.main_win.quiz_btn, Qt.LeftButton)
        self.assertEqual(signal_emitted, ["user"])

    def test_word_button_signal(self):
        #Test that clicking the word button emits the correct signal
        signal_emitted = []

        def signal_handler(window_name):
            signal_emitted.append(window_name)

        self.main_win.switch_window.connect(signal_handler)
        QTest.mouseClick(self.main_win.word_btn, Qt.LeftButton)
        self.assertEqual(signal_emitted, ["word"])

    def test_tools_button_signal(self):
        #Test that clicking the tools button emits the correct signal
        signal_emitted = []

        def signal_handler(window_name):
            signal_emitted.append(window_name)

        self.main_win.switch_window.connect(signal_handler)
        QTest.mouseClick(self.main_win.tools_btn, Qt.LeftButton)
        self.assertEqual(signal_emitted, ["tools"])

    def test_quit_button_closes_window(self):
        #Test that clicking the quit button closes the window
        # Mock the close method to check if it's called
        original_close = self.main_win.close
        close_called = []

        def mock_close():
            close_called.append(True)
            original_close()

        self.main_win.close = mock_close
        QTest.mouseClick(self.main_win.quit_btn, Qt.LeftButton)
        self.assertTrue(close_called)

if __name__ == '__main__':
    unittest.main()

"""