from PyQt6.QtWidgets import QMainWindow, QComboBox, QFormLayout, QVBoxLayout, QHBoxLayout, QWidget, QCheckBox
from datetime import datetime
import math
import pandas as pd
from .canvas import MplCanvas
from database.expenditure import ExpenditureModel
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT

class StatsWindow(QMainWindow):
    def __init__(self):
        super().__init__(parent=None)

        self.setWindowTitle("Expenditure stats")

        self.model = ExpenditureModel()

        self.main_window = QWidget()
        self.main_container = QHBoxLayout()

        self.form = QFormLayout()

        self.month_select = QComboBox()
        self._populate_month_select()

        self.form.addRow("Mesec", self.month_select)

        self.year_select = QComboBox()
        self._populate_year_select()

        self.form.addRow("Godina", self.year_select)

        self.measure_select = QComboBox()
        self._populate_measure_select()

        self.form.addRow("Merenje", self.measure_select)

        self.year_chb = QCheckBox("Cela godina")
        self.year_chb.checkStateChanged.connect(self.on_change_select)

        self.form.addRow(None, self.year_chb)

        self.month_select.currentIndexChanged.connect(self.on_change_select)
        self.year_select.currentIndexChanged.connect(self.on_change_select)
        self.measure_select.currentIndexChanged.connect(self.on_change_select)

        self.main_container.addLayout(self.form)

        # CONTAINER ZA PLOT
        self.plt_container = QVBoxLayout()

        self.sc = MplCanvas(self, width=14, height=12, dpi=100)

        # PREUZIMANJE PODATAKA IZ BAZE
        filter = {'mesec' : int(self.month_select.currentData()), 'godina' : int(self.year_select.currentData()), 'merenje' : self.measure_select.currentData()}

        data = None

        if self.year_chb.isChecked():
            data = pd.DataFrame(self.model.getExpenditureStatsYearly(filter))
        else:
            data = pd.DataFrame(self.model.getExpenditureStatsMonthly(filter))

        self.x_data = [i for i in range(len(data['asset_id']))]
        self.y_data = data['value']

        labels = list(map(lambda x, y: f'{x} - {y}' if y != '' else f'{x}' , data['opis_robe'], data['item_number']))

        self._plot_refs = self.sc.axes.bar(self.x_data, self.y_data)

        self.sc.axes.set_xticks(self.x_data, labels, ha='right', rotation=45, fontsize=8)

        # NAZIVI X I Y OSE
        self.sc.axes.set_xlabel("Nazivi asset-a")
        self.sc.axes.set_ylabel("Broj asseta-a")

        # NASLOV SE MENJA U ZAVISNOSTI OD TRENUTNO SELEKTOVANE OPCIJE
        naslov = f"{self.measure_select.currentText()} asset number - {f'{self.month_select.currentText()} / ' if not self.year_chb.isChecked() else ''}{self.year_select.currentText()}"
        self.sc.axes.set_title(naslov)

        # NAMESTA SE TEKST NA VRHU SUDOVA U GRAFIKU
        for i, val in enumerate(data['value']):
            if val != 0:
                self.sc.axes.text(self.x_data[i], val, str(val), ha='center')

        # DODAJE SE NAVIGACIONI PANEL NA GRAFIK
        nav = NavigationToolbar2QT(self.sc, self)

        self.plt_container.addWidget(nav)
        self.plt_container.addWidget(self.sc)

        self.main_container.addLayout(self.plt_container)

        self.main_window.setLayout(self.main_container)
        self.setCentralWidget(self.main_window)

    def _populate_measure_select(self):
        for k, v in {"Total" : "SUM", "Average" : "AVG"}.items():
            self.measure_select.addItem(k, userData=v)

    def _populate_year_select(self):
        cur_year = int(datetime.now().strftime("%Y"))
        for year in range(cur_year, 1970-1, -1):
            self.year_select.addItem(str(year), userData=str(year))

    def _populate_month_select(self):
        for month in range(1, 12 + 1):
            month_date = datetime(2025, month, 1)
            self.month_select.addItem(month_date.strftime("%B"), userData=str(month))

    def on_change_select(self):
        filter = {'mesec' : int(self.month_select.currentData()), 'godina' : int(self.year_select.currentData()), 'merenje' : self.measure_select.currentData()}

        data = None

        if self.year_chb.isChecked():
            data = pd.DataFrame(self.model.getExpenditureStatsYearly(filter))
        else:
            data = pd.DataFrame(self.model.getExpenditureStatsMonthly(filter))

        self.y_data = data['value']

        naslov = f"{self.measure_select.currentText()} asset number - {f'{self.month_select.currentText()} / ' if not self.year_chb.isChecked() else ''}{self.year_select.currentText()}"
        self.sc.axes.set_title(naslov)

        for i, ref in enumerate(self._plot_refs):
            ref.set_height(self.y_data.iloc[i])

        # RESCALE PRIKAZA GRAFIKA
        self.sc.axes.relim()
        self.sc.axes.autoscale()

        # UKLANJA SE TRENUTNI TEKST NA VRHU SUDOVA
        for text in self.sc.axes.texts:
            text.remove()

        # DODAJE SE NOVI TEKST NA VRHU SUDOVA!!!!!!!!!!
        for i, val in enumerate(data['value']):
            if val != 0:
                self.sc.axes.text(self.x_data[i], val, str(val), ha='center')

        # PONOVNO ISCRTAVANJE GRAFIKA
        self.sc.draw()