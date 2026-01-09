from PyQt6.QtWidgets import QMainWindow, QTableView, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMessageBox
from .asset_window import AssetWindow
from database.expenditure import ExpenditureModel
from PyQt6 import QtWidgets
from PyQt6.QtGui import QFont
from views.expenditure_table_model import ExpenditureTableModel, ExpenditureItemDelegate
import pandas as pd
from .add_expenditure_window import ExpenditureWindow
from .stats_window import StatsWindow
from .export_wizard_window import ExportWizardWindow
from .partial_export_window import PartialExportWindow

class HomeWindow(QMainWindow):
    def __init__(self):
        super().__init__(parent=None)
        self.setWindowTitle("Asset manager")
        self._createMenu()
        self.asset_window = None

        self.expenditure_window = None
        self.stats_window = None
        self.export_wizard_window = None
        self.partial_export_window = None

        # kontroler baze
        self.model = ExpenditureModel()
        delegate = ExpenditureItemDelegate()
        
        # PODESAVANJA STRANICENJA
        self.current_page_index = 0
        self.PAGE_SIZE = 30
        self.PAGE_NUMBER = self.model.getPageCount(self.PAGE_SIZE)

        self.main_widget = QWidget()
        self.main_container = QHBoxLayout()
        self.table_container = QVBoxLayout()

        data = pd.DataFrame(self.model.getExpendituresPage(self.PAGE_SIZE, self.current_page_index))
        self.expenditureModel = ExpenditureTableModel(data=data)
        self.table = QTableView()
        self.table.setModel(self.expenditureModel)
        self.table.setItemDelegate(delegate)

        self._adjust_table_settings()

        self.table_options = QHBoxLayout()

        self.btn_prev = QPushButton("<")
        self.btn_prev.clicked.connect(self.prev_page)

        self.table_options.addWidget(self.btn_prev)
        self.table_options.addStretch()

        self.page_lbl = QLabel(f"Page {self.current_page_index + 1}")

        self.table_options.addWidget(self.page_lbl)
        self.table_options.addStretch()

        self.btn_next = QPushButton(">")
        self.btn_next.clicked.connect(self.next_page)

        self.table_options.addWidget(self.btn_next)

        self.table_buttons = QVBoxLayout()

        self.btn_add_expenditure = QPushButton("Add expenditure")
        self.btn_add_expenditure.clicked.connect(self.open_expenditure_window)

        self.table_buttons.addWidget(self.btn_add_expenditure)

        self.btn_delete_expenditure = QPushButton("Remove expenditure")
        self.btn_delete_expenditure.clicked.connect(self.onRemoveRow)

        self.table_buttons.addWidget(self.btn_delete_expenditure)

        self.table_container.addWidget(self.table)
        self.table_container.addLayout(self.table_options)

        self.main_container.addLayout(self.table_container)
        self.main_container.addLayout(self.table_buttons)

        self.main_widget.setLayout(self.main_container)

        self.setCentralWidget(self.main_widget)

        self.showMaximized()

    def _createMenu(self):
        menu = self.menuBar().addMenu("&View")

        menu.addAction("&Assets", self.open_asset_window)

        menu.addAction("&Statistics", self.open_stats_window)

        export_menu = self.menuBar().addMenu("&Export as")

        export_menu.addAction("&Export wizard", self.open_export_wizard_window)
        export_menu.addAction("&Partial export", self.open_partial_export_window)

    def open_asset_window(self):
        if self.asset_window == None or not self.asset_window.isVisible():
            self.asset_window = AssetWindow(refresh_current_expenditure_page=self.refresh_current_expenditure_page, refresh_last_expenditure_page=self.refresh_last_expenditure_page)
            self.asset_window.show()

    def _adjust_table_settings(self):
        self.table.hideColumn(0)
        self.table.hideColumn(1)

        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.table.setFont(font)

        self.table.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.table.resizeColumnsToContents()
        self.table.setWordWrap(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)

    def prev_page(self):
        if self.current_page_index - 1 >= 0:
            self.current_page_index = self.current_page_index - 1
            
            data = pd.DataFrame(self.model.getExpendituresPage(self.PAGE_SIZE, self.current_page_index))
            self.expenditureModel = ExpenditureTableModel(data=data)
            self.table.setModel(self.expenditureModel)

            self.page_lbl.setText(f"Page {self.current_page_index + 1}")

    def next_page(self):
        if self.current_page_index + 1 < self.PAGE_NUMBER:
            self.current_page_index = self.current_page_index + 1

            data = pd.DataFrame(self.model.getExpendituresPage(self.PAGE_SIZE, self.current_page_index))
            self.expenditureModel = ExpenditureTableModel(data=data)
            self.table.setModel(self.expenditureModel)

            self.page_lbl.setText(f"Page {self.current_page_index + 1}")

    def open_expenditure_window(self):
        if self.expenditure_window == None or not self.expenditure_window.isVisible():
            self.asset_window = ExpenditureWindow(refresh_last_expenditure_page=self.refresh_last_expenditure_page)
            self.asset_window.show()

    def refresh_current_expenditure_page(self):
        data = pd.DataFrame(self.model.getExpendituresPage(self.PAGE_SIZE, self.current_page_index))
        self.expenditureModel = ExpenditureTableModel(data=data)
        self.table.setModel(self.expenditureModel)
        self.page_lbl.setText(f"Page {self.current_page_index + 1}")

    def refresh_last_expenditure_page(self):
        self.current_page_index = 0
        data = pd.DataFrame(self.model.getExpendituresPage(self.PAGE_SIZE, self.current_page_index))
        self.expenditureModel = ExpenditureTableModel(data=data)
        self.table.setModel(self.expenditureModel)
        self.page_lbl.setText(f"Page {self.current_page_index + 1}")

    def onRemoveRow(self):
        rows = self.table.selectionModel().selectedIndexes()

        if rows:
            self.expenditureModel.removeRow(rows[0].row())

    def open_stats_window(self):
        if self.stats_window == None or not self.stats_window.isVisible():
            self.stats_window = StatsWindow()
            self.stats_window.show()

    def open_export_wizard_window(self):
        if self.export_wizard_window == None or not self.export_wizard_window.isVisible():
            self.export_wizard_window = ExportWizardWindow()
            self.export_wizard_window.show()

    def open_partial_export_window(self):
        if self.partial_export_window == None or not self.partial_export_window.isVisible():
            self.partial_export_window = PartialExportWindow()
            self.partial_export_window.show()