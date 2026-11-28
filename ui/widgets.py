"""Small Qt widgets with predictable, deliberate selection behavior."""
from PySide6.QtWidgets import QComboBox


class NoWheelComboBox(QComboBox):
    """Do not change a closed combo's selection when the user scrolls past it."""

    def wheelEvent(self, event):
        if self.view().isVisible():
            super().wheelEvent(event)
        else:
            event.ignore()
