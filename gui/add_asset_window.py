from PyQt6.QtWidgets import QDialog, QPushButton, QLineEdit, QFormLayout, QHBoxLayout, QVBoxLayout, QMessageBox
from PyQt6.QtGui import QIntValidator, QRegularExpressionValidator
from PyQt6.QtCore import QRegularExpression
from database.magacin import MagacinModel

class AddAssetWindow(QDialog):
    def __init__(self, refresh_last_asset_page):
        super().__init__(parent=None)
        self.setWindowTitle("Add asset")

        self.refresh_last_asset_page = refresh_last_asset_page

        self.error_window = None

        # glavni kontejner
        self.box = QVBoxLayout()

        self.form = QFormLayout()

        self.itemNumberText = QLineEdit()
        pattern = QRegularExpression('([A-Z]){2}([\d]){5,7}')
        patternValidator = QRegularExpressionValidator(pattern)
        self.itemNumberText.setValidator(patternValidator)
        self.form.addRow("Item number", self.itemNumberText)

        self.opisRobeText = QLineEdit()
        self.form.addRow("Opis robe", self.opisRobeText)

        self.jedinicaText = QLineEdit()
        self.form.addRow("Jedinica", self.jedinicaText)

        self.kolicinaText = QLineEdit()
        numberValidator = QIntValidator()
        self.kolicinaText.setValidator(numberValidator)
        self.form.addRow("Kolicina", self.kolicinaText)

        self.button_group = QHBoxLayout()

        btn_add = QPushButton("Add")
        btn_add.clicked.connect(self.add_new_asset)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.close_window)

        self.button_group.addWidget(btn_add)
        self.button_group.addWidget(btn_cancel)

        # dodavanje u glavni kontejner
        self.box.addLayout(self.form)
        self.box.addLayout(self.button_group)

        # dodavanje u prozor
        self.setLayout(self.box)

    def close_window(self):
        self.close()

    def _display_error_window(self, msg):
        if self.error_window == None or not self.error_window.isVisible():
            self.error_window = QMessageBox()
            self.error_window.setWindowTitle("Greska pri unosu!")
            self.error_window.setText(msg)
            self.error_window.show()

    def add_new_asset(self):
        try:
            if int(self.kolicinaText.text()) < 0:
                raise Exception("Morate uneti broj jednak ili veci od 0!")
            
            asset = {"item_number" : self.itemNumberText.text(),
                     "opis_robe" : self.opisRobeText.text(),
                     "jedinica" : self.jedinicaText.text(),
                     "kolicina" : int(self.kolicinaText.text())}

            model = MagacinModel()

            if model.addAsset(asset) > 0:
                self.refresh_last_asset_page()
                self.close()

        except Exception as ex:
            self._display_error_window(str(ex))