from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton, QDateTimeEdit, QMessageBox, QFileDialog
import os
from pathlib import Path
from database.expenditure import ExpenditureModel
import pyexcel

class PartialExportWindow(QDialog):
    def __init__(self):
        super().__init__(parent=None)

        self.error_window = None

        self.model = ExpenditureModel()

        self.setWindowTitle("Partial export")

        self.main_container = QVBoxLayout()

        self.form = QFormLayout()
        self.date_before = QDateTimeEdit(calendarPopup=True)
        self.date_before.setDisplayFormat("dd.MM.yyyy.")
        self.form.addRow("Od", self.date_before)
        self.date_after = QDateTimeEdit(calendarPopup=True)
        self.date_after.setDisplayFormat("dd.MM.yyyy.")
        self.form.addRow("Do", self.date_after)
        self.btn_container = QHBoxLayout()

        self.btn_export = QPushButton("Export")
        self.btn_export.clicked.connect(self.on_export)
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.close_window)

        self.btn_container.addWidget(self.btn_export)
        self.btn_container.addWidget(self.btn_cancel)

        self.main_container.addLayout(self.form)
        self.main_container.addLayout(self.btn_container)

        self.setLayout(self.main_container)

    def close_window(self):
        self.close()

    def _display_error_window(self, msg):
        if self.error_window == None or not self.error_window.isVisible():
            self.error_window = QMessageBox()
            self.error_window.setWindowTitle("Greska pri unosu!")
            self.error_window.setText(msg)
            self.error_window.show()

    def on_export(self):
        try:
            if self.date_before.date() >= self.date_after.date():
                raise Exception("Kraj opsega mora biti veci od pocetka opsega!")

            datum_pre = self.date_before.date().toString("yyyy-MM-dd")
            datum_posle = self.date_after.date().toString("yyyy-MM-dd")

            root_dir = str(Path.home() / "Downloads")
            default_fname = f"magacin_partial.xls"
            full_path = os.path.join(root_dir, default_fname)
            accepted_files = "Excel Files (*.xls , *.xlsm, *.xlsx, *.xlt)"

            fname = QFileDialog.getSaveFileName(self, "Save table", full_path, accepted_files)

            if fname:
                data = self.model.getExpenditureRangeSheet(datum_pre, datum_posle)

                pyexcel.save_book_as(bookdict=data, dest_file_name=fname[0])
        except Exception as ex:
            self._display_error_window(str(ex))