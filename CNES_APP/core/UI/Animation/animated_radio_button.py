from PyQt5.QtWidgets import QRadioButton
from PyQt5.QtCore import QPropertyAnimation, QRect

class AnimatedRadioButton(QRadioButton):
    """
    Animation de bouton quand sélectionné
    """
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.pressed.connect(self.bounce)

    def bounce(self):
        #Taille (géométrie) de début
        start_rect = self.geometry()
        center = start_rect.center()

        # Taille agrandie
        scaled_width = int(start_rect.width() * 1.03)
        scaled_height = int(start_rect.height() * 1.03)
        scaled_rect = QRect(0, 0, scaled_width, scaled_height)
        scaled_rect.moveCenter(center)

        self.anim_geom = QPropertyAnimation(self, b"geometry")
        self.anim_geom.setDuration(150)
        self.anim_geom.setStartValue(start_rect)
        self.anim_geom.setKeyValueAt(0.5, scaled_rect)  # A 50% : scaled_rect
        self.anim_geom.setEndValue(start_rect)  # Original size
        self.anim_geom.start()
