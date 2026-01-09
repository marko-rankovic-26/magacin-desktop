import sys
from PyQt6.QtWidgets import QApplication
from gui.home_window import HomeWindow

if __name__ == "__main__":
    app = QApplication([])

    window = HomeWindow()
    window.show()

    sys.exit(app.exec())
    pass