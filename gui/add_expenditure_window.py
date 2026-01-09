from PyQt6.QtWidgets import QDialog, QPushButton, QLineEdit, QComboBox, QDateTimeEdit, QVBoxLayout, QHBoxLayout, QFormLayout, QMessageBox, QLabel
from PyQt6.QtGui import QIntValidator
from database.magacin import MagacinModel
from database.expenditure import ExpenditureModel

class ExpenditureWindow(QDialog):
    def __init__(self, refresh_last_expenditure_page):
        super().__init__(parent=None)
        self.setWindowTitle("Add expenditure")

        self.refresh_last_expenditure_page = refresh_last_expenditure_page

        self.error_window = None

        self.magacin_model = MagacinModel()
        self.expenditure_model = ExpenditureModel()

        self.available_assets = self.magacin_model.getAvailableAssets()

        # GLAVNI CONTAINER
        self.main_container = QVBoxLayout()

        # CONTAINER ZA FORMU
        self.form = QFormLayout()

        self.asset_select = QComboBox()
        self.asset_select.addItem("Nije odabran asset", userData=0)
        self._populate_select()
        self.asset_select.currentIndexChanged.connect(self.promeniTxt)

        self.form.addRow("Asset", self.asset_select)

        lbl_txt = "Dostupno: 0"
        self.kolicina_lbl = QLabel(lbl_txt)

        self.form.addRow(None, self.kolicina_lbl)

        self.date_picker = QDateTimeEdit(calendarPopup=True)
        self.date_picker.setDisplayFormat("dd.MM.yyyy.")

        self.form.addRow("Datum", self.date_picker)

        self.kolicina_txt = QLineEdit()
        self.validator = QIntValidator()
        self.kolicina_txt.setValidator(self.validator)

        self.form.addRow("Kolicina", self.kolicina_txt)

        # CONTAINER ZA DUGMICE
        self.btn_container = QHBoxLayout()

        self.btn_add = QPushButton("Add")
        self.btn_add.clicked.connect(self.add_expenditure)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.close_window)

        self.btn_container.addWidget(self.btn_add)
        self.btn_container.addWidget(self.btn_cancel)

        self.main_container.addLayout(self.form)
        self.main_container.addLayout(self.btn_container)
        self.setLayout(self.main_container)

    def close_window(self):
        self.close()

    def _populate_select(self):
        for asset in self.available_assets:
            self.asset_select.addItem(f'{asset["item_number"]} - {asset["opis_robe"]}', userData=asset["asset_id"])

    def add_expenditure(self):
        try:
            if int(self.asset_select.currentData()) == 0:
                raise Exception("Morate odabrati asset!")
            
            if int(self.kolicina_txt.text()) <= 0:
                raise Exception("Morate odabrati kolicinu asset-a!")
            
            odabran_asset = list(filter(lambda x: x["asset_id"]==int(self.asset_select.currentData()), self.available_assets))[0]
            if int(self.kolicina_txt.text()) > odabran_asset["kolicina"]:
                raise Exception("Mozete odabrati najvise onoliko asset-a koliko je na stanju!")
            
            datum = self.date_picker.date().toString("yyyy-MM-dd")

            expenditure = {"asset_id" : int(self.asset_select.currentData()), "datum" : datum, "kolicina" : int(self.kolicina_txt.text()), "tip_trans" : "ISSUING"}

            if self.expenditure_model.addExpenditure(expenditure) > 0:
                self.refresh_last_expenditure_page()
                self.close()

        except Exception as ex:
            self._display_error_window(str(ex))

    def _display_error_window(self, msg):
        if self.error_window == None or not self.error_window.isVisible():
            self.error_window = QMessageBox()
            self.error_window.setWindowTitle("Greska pri unosu!")
            self.error_window.setText(msg)
            self.error_window.show()

    def promeniTxt(self):
        if int(self.asset_select.currentData()) > 0:
            asset_id = int(self.asset_select.currentData())
            asset = list(filter(lambda x: x["asset_id"]==asset_id, self.available_assets))[0]
            self.kolicina_lbl.setText(f"Dostupno: {asset['kolicina']}")
        else:
            self.kolicina_lbl.setText("Dostupno: 0")