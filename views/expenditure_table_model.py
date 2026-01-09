from PyQt6.QtWidgets import QLineEdit, QDateTimeEdit, QStyledItemDelegate
from PyQt6 import QtCore
from PyQt6.QtCore import Qt, QDateTime, QModelIndex
from PyQt6.QtGui import QIntValidator
from PyQt6.QtGui import QColor
import pandas as pd
from datetime import datetime
from database.expenditure import ExpenditureModel

class ExpenditureTableModel(QtCore.QAbstractTableModel):

    def __init__(self, data : pd.DataFrame):
        super().__init__()
        self._data = data
        self.model = ExpenditureModel()

    def data(self, index, role):

        if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.EditRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        
        if role == Qt.ItemDataRole.BackgroundRole:
            tip_trans = self._data.iloc[index.row()]['tip_trans']
            if tip_trans == 'ISSUING':
                return QColor('cadetblue')
            else:
                return QColor('skyblue')
            
        if role == Qt.ItemDataRole.ForegroundRole:
            tip_trans = self._data.iloc[index.row()]['tip_trans']
            if tip_trans == 'ISSUING':
                return QColor('black')
            else:
                return QColor('black')
        
    def _to_srb_date_format(self, date):
        return datetime.strptime(date, "%Y-%m-%d").strftime("%d.%m.%Y")
        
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

        not_restricted = ["datum", "kolicina"]

        if index.column() in [self._data.columns.get_loc(i) for i in not_restricted]:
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

            new_expenditure = self._data.iloc[index.row()].to_dict()

            new_expenditure["datum"] = datetime.strptime(new_expenditure["datum"], f"%d.%m.%Y.").strftime(f"%Y-%m-%d")

            if self.model.updateExpenditure(new_expenditure) == 0:
                if index.column() == self._data.columns.get_loc('kolicina'):
                    self._data.iat[index.row(), index.column()] = int(old_val)
                else:
                    self._data.iat[index.row(), index.column()] = old_val


            self.dataChanged.emit(index, index)
            return True
        return False

    def removeRow(self, row, parent=QModelIndex()):

        self.beginRemoveRows(parent, row, row)

        deleted_id = self._data.loc[self._data.index[row]].to_dict()['expenditure_id']

        if self.model.deleteExpenditure(deleted_id) > 0:
            self._data = self._data.drop(self._data.index[row])

        self.endRemoveRows()
        return True

class ExpenditureItemDelegate(QStyledItemDelegate):

    def createEditor(self, parent, option, index):
        editor = QLineEdit(parent)

        if index.column() == 6:
            editor = QLineEdit(parent)
            validator = QIntValidator()
            editor.setValidator(validator)
        elif index.column() == 5:
            editor = QDateTimeEdit(parent, calendarPopup=True)
            editor.setDisplayFormat("dd.MM.yyyy.")
        return editor
    
    def setEditorData(self, editor, index):

        value = index.model().data(index, Qt.ItemDataRole.EditRole)

        if index.column() == 6:
            editor.setText(str(value))
        elif index.column() == 5:
            date = QDateTime.fromString(str(value), "dd.MM.yyyy.")
            editor.setDateTime(date)
        else:
            editor.setText(str(value))

    def setModelData(self, editor, model, index):

        if index.column() == 6:
            model.setData(index, editor.text(), Qt.ItemDataRole.EditRole)
            pass
        elif index.column() == 5:
            model.setData(index, editor.date().toString("dd.MM.yyyy."), Qt.ItemDataRole.EditRole)
            pass
        else:
            model.setData(index, editor.text(), Qt.ItemDataRole.EditRole)