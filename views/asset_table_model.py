from PyQt6.QtWidgets import QLineEdit, QStyledItemDelegate
from PyQt6 import QtCore
from PyQt6.QtCore import Qt, QRegularExpression, QModelIndex
from PyQt6.QtGui import QIntValidator, QRegularExpressionValidator, QColor
from database.magacin import MagacinModel
import pandas as pd

class AssetTableModel(QtCore.QAbstractTableModel):

    def __init__(self, data : pd.DataFrame, refresh_current_expenditure_page):
        super().__init__()
        self._data = data
        self.model = MagacinModel()
        self.refresh_current_expenditure_page = refresh_current_expenditure_page

    def data(self, index, role):
        if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.EditRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        
        if role == Qt.ItemDataRole.BackgroundRole:
            return QColor('cadetblue')
        
        if role == Qt.ItemDataRole.ForegroundRole:
            return QColor('black')

    def rowCount(self, index):
        return self._data.shape[0]

    def columnCount(self, index):
        return self._data.shape[1]

    def headerData(self, section, orientation, role):

        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])

            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])
    
    def flags(self, index):

        if index.column() != self._data.columns.get_loc('asset_id'):
            return Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable
        else:
            return Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled
        
    def setData(self, index, value, role):

        if role == Qt.ItemDataRole.EditRole:
            old_val = self._data.iat[index.row(), index.column()]

            if index.column() == self._data.columns.get_loc('kolicina'):
                self._data.iat[index.row(), index.column()] = int(value)
            else:
                self._data.iat[index.row(), index.column()] = value
            
            new_asset = self._data.iloc[index.row()].to_dict()

            if self.model.updateAsset(new_asset) == 0:
                if index.column() == self._data.columns.get_loc('kolicina'):
                    self._data.iat[index.row(), index.column()] = int(old_val)
                else:
                    self._data.iat[index.row(), index.column()] = old_val

            self.refresh_current_expenditure_page()

            self.dataChanged.emit(index, index)
            return True
        return False
    
    def removeRow(self, row, parent=QModelIndex()):

        self.beginRemoveRows(parent, row, row)

        deleted_id = self._data.loc[self._data.index[row]].to_dict()['asset_id']

        if self.model.deleteAsset(deleted_id) > 0:
            self._data = self._data.drop(self._data.index[row])

        self.endRemoveRows()
        return True
    
class AssetItemDelegate(QStyledItemDelegate):

    def createEditor(self, parent, option, index):

        editor = QLineEdit(parent)

        if index.column() == 4:
            validator = QIntValidator()
            editor.setValidator(validator)
        elif index.column() == 1:
            pattern = QRegularExpression('([A-Z]){2}([\d]){5,7}')
            validator = QRegularExpressionValidator(pattern)
            editor.setValidator(validator)

        return editor

    def setEditorData(self, editor, index):
        value = index.model().data(index, Qt.ItemDataRole.EditRole)
        editor.setText(str(value))

    def setModelData(self, editor, model, index):
        model.setData(index, editor.text(), Qt.ItemDataRole.EditRole)