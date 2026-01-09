from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QMainWindow, QFileDialog, QLabel
from PyQt6 import QtWidgets
from PyQt6.QtGui import QFont
from views.asset_table_model import AssetTableModel, AssetItemDelegate
from database.magacin import MagacinModel
from .receive_asset_window import ReceiveAssetWindow
from .add_asset_window import AddAssetWindow
import pandas as pd
from pathlib import Path
import os
import pyexcel

class AssetWindow(QMainWindow):
    def __init__(self, refresh_current_expenditure_page, refresh_last_expenditure_page):
        super().__init__(parent=None)
        self.setWindowTitle("Asset overview")

        self.receive_asset_window = None
        self.add_asset_window = None

        self.refresh_current_expenditure_page = refresh_current_expenditure_page
        self.refresh_last_expenditure_page = refresh_last_expenditure_page

        self.box_container = QWidget()
        
        # pravljenje menija
        self._createMenu()

        self.box = QHBoxLayout()
        self.table = QtWidgets.QTableView()

        self.model = MagacinModel()
        delegate = AssetItemDelegate()

        # PARAMETRI ZA STRANICENJE
        self.current_page_index = 0
        self.PAGE_SIZE = 15
        self.PAGE_COUNT = self.model.getPageCount(self.PAGE_SIZE)

        data = pd.DataFrame(self.model.getAssetsPage(self.PAGE_SIZE, self.current_page_index))
        self.assetModel = AssetTableModel(data=data, refresh_current_expenditure_page=self.refresh_current_expenditure_page)
        self.table.setModel(self.assetModel)
        self.table.setItemDelegate(delegate)

        self._adjust_table_settings()

        self.table_box = QVBoxLayout()
        self.table_box.addWidget(self.table)

        self.table_controls = QHBoxLayout()

        self.prev_btn = QPushButton("<")
        self.prev_btn.clicked.connect(self.prev_page)

        self.table_controls.addWidget(self.prev_btn)

        self.table_controls.addStretch()

        self.page_label = QLabel(f"Page {self.current_page_index + 1}")
        self.table_controls.addWidget(self.page_label)

        self.table_controls.addStretch()

        self.next_btn = QPushButton(">")
        self.next_btn.clicked.connect(self.next_page)

        self.table_controls.addWidget(self.next_btn)

        self.table_box.addLayout(self.table_controls)

        self.box.addLayout(self.table_box)

        button_layout = QVBoxLayout()

        btn_add = QPushButton("Add asset")
        btn_add.clicked.connect(self.open_add_asset_window)

        btn_receive = QPushButton("Receive assets")
        btn_receive.clicked.connect(self.open_receive_asset_window)
        
        btn_obrisi = QPushButton("Remove asset")

        button_layout.addWidget(btn_add)
        button_layout.addWidget(btn_receive)
        button_layout.addWidget(btn_obrisi)

        self.box.addLayout(button_layout)

        self.box_container.setLayout(self.box)
        self.setCentralWidget(self.box_container)
    
    def onRemoveRow(self):
        rows = self.table.selectionModel().selectedIndexes()

        if rows:
            self.assetModel.removeRow(rows[0].row())

    def open_receive_asset_window(self):
        if self.receive_asset_window == None or not self.receive_asset_window.isVisible():
            self.receive_asset_window = ReceiveAssetWindow(refresh_current_asset_page=self.refresh_current_asset_page)
            self.receive_asset_window.show()

    def open_add_asset_window(self):
        if self.add_asset_window == None or not self.add_asset_window.isVisible():
            self.add_asset_window = AddAssetWindow(refresh_last_asset_page=self.refresh_last_asset_page)
            self.add_asset_window.show()

    def refresh_last_asset_page(self):
        self.PAGE_COUNT = self.model.getPageCount(self.PAGE_SIZE)
        self.current_page_index = self.PAGE_COUNT - 1

        self.page_label.setText(f"Page {self.current_page_index + 1}")

        data = pd.DataFrame(self.model.getAssetsPage(self.PAGE_SIZE, self.current_page_index))
        self.assetModel = AssetTableModel(data=data, refresh_current_expenditure_page=self.refresh_current_expenditure_page)
        self.table.setModel(self.assetModel)

    def refresh_current_asset_page(self):
        self.page_label.setText(f"Page {self.current_page_index + 1}")

        data = pd.DataFrame(self.model.getAssetsPage(self.PAGE_SIZE, self.current_page_index))
        self.assetModel = AssetTableModel(data=data, refresh_current_expenditure_page=self.refresh_current_expenditure_page)
        self.table.setModel(self.assetModel)

        self.refresh_last_expenditure_page()

    def _createMenu(self):
        menu = self.menuBar().addMenu("&Export as")
        menu.addAction("&Excel table", self.open_dir_dialog)

    def open_dir_dialog(self):
        root_dir = str(Path.home() / "Downloads")

        default_fname = "magacin_evidencija.xls"

        full_path = os.path.join(root_dir, default_fname)

        accepted_files = "Excel Files (*.xls , *.xlsm, *.xlsx, *.xlt)"

        fname = QFileDialog.getSaveFileName(self, "Save table", full_path, accepted_files)
        
        if fname:
            data = self.model.getAssetsExporting()
            pyexcel.save_as(array=data, dest_file_name=fname[0])

    def next_page(self):
        if self.current_page_index + 1 < self.PAGE_COUNT:
            self.current_page_index = self.current_page_index + 1

            self.page_label.setText(f"Page {self.current_page_index + 1}")

            data = pd.DataFrame(self.model.getAssetsPage(self.PAGE_SIZE, self.current_page_index))
            self.assetModel = AssetTableModel(data=data, refresh_current_expenditure_page=self.refresh_current_expenditure_page)
            self.table.setModel(self.assetModel)

    def prev_page(self):
        if self.current_page_index - 1 >= 0:
            self.current_page_index = self.current_page_index - 1

            self.page_label.setText(f"Page {self.current_page_index + 1}")

            data = pd.DataFrame(self.model.getAssetsPage(self.PAGE_SIZE, self.current_page_index))
            self.assetModel = AssetTableModel(data=data, refresh_current_expenditure_page=self.refresh_current_expenditure_page)
            self.table.setModel(self.assetModel)

    def _adjust_table_settings(self):
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.table.setFont(font)

        self.table.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)

        self.table.hideColumn(0)

        self.table.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        self.table.resizeColumnsToContents()
        self.table.setWordWrap(True)
        self.table.horizontalHeader().setStretchLastSection(True)