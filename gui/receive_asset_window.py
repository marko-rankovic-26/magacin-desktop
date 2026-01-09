from PyQt6.QtWidgets import QDialog, QHBoxLayout, QFormLayout, QVBoxLayout, QPushButton, QWidget, QComboBox, QLineEdit, QMessageBox, QDateTimeEdit
from PyQt6.QtGui import QIntValidator
from PyQt6.QtCore import Qt
from database.magacin import MagacinModel

class ReceiveAssetWindow(QDialog):
    def __init__(self, refresh_current_asset_page):
        super().__init__(parent=None)
        self.refresh_current_asset_page = refresh_current_asset_page

        self.setWindowTitle("Receive assets")

        self.error_window = None
        # glavni layout
        self.box = QVBoxLayout()

        # pravljenje form layout-a
        self.form = QFormLayout()

        # pravljenje select opcije
        self.asset_select = QComboBox()
        self.asset_select.addItem("Nije odabran asset", userData=0)

        self._populate_select()
        # pravljenje unosa
        self.kolicina_unos = QLineEdit()

        validator = QIntValidator()
        self.kolicina_unos.setValidator(validator)

        # dodavanje select opcije u form layout
        self.form.addRow("Asset", self.asset_select)

        self.date_picker = QDateTimeEdit(calendarPopup=True)
        self.date_picker.setDisplayFormat("dd.MM.yyyy.")

        self.form.addRow("Datum", self.date_picker)

        self.form.addRow("Kolicina", self.kolicina_unos)

        # dodavanje form layout-a u glavni layout
        self.box.addLayout(self.form)

        # layout dugmica
        self.btn_layout = QHBoxLayout()

        btn_add = QPushButton("Add")
        btn_add.clicked.connect(self.receive_assets)
        self.btn_layout.addWidget(btn_add)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.exit_window)
        self.btn_layout.addWidget(btn_cancel)

        # dodavanje skupa dugmica u glavni layout
        self.box.addLayout(self.btn_layout)

        self.setLayout(self.box)

    def exit_window(self):
        self.close()

    def _populate_select(self):
        for asset in MagacinModel().getAssets():
            self.asset_select.addItem(f'{asset["item_number"]} - {asset["opis_robe"]}', userData=asset["asset_id"])

    def receive_assets(self):
        try:
            if int(self.asset_select.currentData()) == 0:
                raise Exception("Morate odabrati asset!")
            pass
            
            if int(self.kolicina_unos.text()) <= 0:
                raise Exception("Morate uneti ceo broj za kolicinu asset-a!")
            
            model = MagacinModel()

            datum = self.date_picker.date().toString("yyyy-MM-dd")

            data = {"assetid" : int(self.asset_select.currentData()), "datum" : datum, "kolicina" : int(self.kolicina_unos.text()), "tip_trans" : "RECEIVING"}

            if model.receiveAssets(data) > 0:
                self.refresh_current_asset_page()
                self.close()
        except Exception as ex:
            self._show_error_window(str(ex))

    def _show_error_window(self, msg):
        if self.error_window == None or not self.error_window.isVisible():
            self.error_window = QMessageBox()
            self.error_window.setWindowTitle("Greska pri unosu!")
            self.error_window.setText(msg)
            self.error_window.show()