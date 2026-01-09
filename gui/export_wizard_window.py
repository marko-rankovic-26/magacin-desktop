from PyQt6.QtWidgets import QDialog, QPushButton, QComboBox, QCheckBox, QVBoxLayout, QHBoxLayout, QFormLayout, QFileDialog
from datetime import datetime
import os
from pathlib import Path
from database.expenditure import ExpenditureModel
import pyexcel

class ExportWizardWindow(QDialog):
    def __init__(self):
        super().__init__(parent=None)

        self.setWindowTitle("Export Wizard")

        self.model = ExpenditureModel()

        self.main_layout = QVBoxLayout()

        self.form = QFormLayout()

        self.month_select = QComboBox()
        self._populate_month_select()

        self.form.addRow("Mesec", self.month_select)

        self.year_select = QComboBox()
        self._populate_year_select()

        self.form.addRow("Godina", self.year_select)

        self.year_chb = QCheckBox()

        self.form.addRow("Cela godina", self.year_chb)

        self.main_layout.addLayout(self.form)

        self.btn_layout = QHBoxLayout()

        self.btn_export = QPushButton("Export")
        self.btn_export.clicked.connect(self.on_export)

        self.btn_layout.addWidget(self.btn_export)

        self.btn_close = QPushButton("Cancel")
        self.btn_close.clicked.connect(self.close_window)

        self.btn_layout.addWidget(self.btn_close)

        self.main_layout.addLayout(self.btn_layout)

        self.setLayout(self.main_layout)

    def close_window(self):
        self.close()

    def _populate_year_select(self):
        cur_year = int(datetime.now().strftime("%Y"))
        for year in range(cur_year, 1970 - 1, -1):
            self.year_select.addItem(str(year), userData=str(year))

    def _populate_month_select(self):
        for i in range(12):
            month_date = datetime(2025, i + 1, 1)
            self.month_select.addItem(month_date.strftime("%B"), userData=str(i + 1))

    def on_export(self):
        root_dir = str(Path.home() / "Downloads")

        default_fname = f"Kitchen supplies expenditure {f'{self.month_select.currentText()} - ' if not self.year_chb.isChecked() else ''}{self.year_select.currentText()}.xls"

        full_path = os.path.join(root_dir, default_fname)

        accepted_files = "Excel Files (*.xls , *.xlsm, *.xlsx, *.xlt)"

        fname = QFileDialog.getSaveFileName(self, "Save table", full_path, accepted_files)

        if fname:
            if self.year_chb.isChecked():
                data = self.model.getExpenditureYearlySheets(int(self.year_select.currentData()))
                pyexcel.save_book_as(bookdict=data, dest_file_name=fname[0])
            else:
                data = self.model.getExpenditureMonthlySheet(int(self.month_select.currentData()), int(self.year_select.currentData()))
                pyexcel.save_book_as(bookdict=data, dest_file_name=fname[0])