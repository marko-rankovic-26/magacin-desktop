import pymysql.cursors
from collections import defaultdict
import pandas as pd
import numpy as np
from functools import reduce
from datetime import datetime
from collections import OrderedDict

class ExpenditureModel:
    def __init__(self):
        # menjati po potrebi
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "magacin"

    def getExpenditureLogs(self):
        expenditures = []
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT expenditure_id, e.asset_id, a.item_number, a.opis_robe, a.jedinica, datum, e.kolicina, tip_trans FROM `expenditure` e JOIN asset a ON e.asset_id=a.asset_id ORDER BY expenditure_id DESC;"
            cur.execute(sql)

            expenditures = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return expenditures

    def getExpendituresPage(self, page_size, page_index):
        expenditures = []
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            page_offset = page_size * page_index
            sql = f"SELECT expenditure_id, e.asset_id, a.item_number, a.opis_robe, a.jedinica, DATE_FORMAT(datum, '%d.%m.%Y.') as 'datum', e.kolicina, tip_trans FROM `expenditure` e JOIN asset a ON e.asset_id=a.asset_id ORDER BY expenditure_id DESC LIMIT {page_size} OFFSET {page_offset};"

            cur.execute(sql)

            expenditures = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._dict_transformation(expenditures)

    def getPageCount(self, page_size):
        page_count = 1

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT CEIL(COUNT(*) / %s) as 'page_count' FROM `expenditure`;"

            cur.execute(sql, (page_size))

            res = cur.fetchone()

            page_count = res['page_count']

            if page_count == 0:
                page_count = 1
            
        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return page_count

    def getExpenditureLogsFormatted(self):
        return self._dict_transformation(self.getExpenditureLogs())
    
    def deleteExpenditure(self, expenditure_id):
        rez = 0
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "DELETE FROM expenditure WHERE expenditure_id=%s;"
            rez = cur.execute(sql, (expenditure_id))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))
            rez = 0
            connection.rollback()
        finally:
            connection.close()

            return rez

    def addExpenditure(self, expenditure):
        rez = 0
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "INSERT INTO expenditure(asset_id, datum, kolicina, tip_trans) VALUES (%s, %s, %s, %s);"
            rez = cur.execute(sql, (expenditure["asset_id"], expenditure["datum"], expenditure["kolicina"], expenditure["tip_trans"]))

            connection.commit()

            sql_magacin = "UPDATE asset SET kolicina=kolicina-%s WHERE asset_id=%s;"
            rez = cur.execute(sql_magacin, (expenditure["kolicina"], expenditure["asset_id"]))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))
            rez = 0
            connection.rollback()
        finally:
            connection.close()

            return rez

    def updateExpenditure(self, expenditure):
        rez = 0
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "UPDATE expenditure SET datum=%s, kolicina=%s WHERE expenditure_id=%s;"

            rez = cur.execute(sql, (expenditure["datum"], expenditure["kolicina"], expenditure["expenditure_id"]))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))
            rez = 0
            connection.rollback()
        finally:
            connection.close()

            return rez

    def getExpenditureStatsMonthly(self, filter):
        stats = []
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )

            cur = connection.cursor()

            operacija = lambda x: f"kolicinaTotalMesecno(asset_id, {filter['mesec']}, {filter['godina']})" if x == 'SUM' else f"kolicinaAverageMesecno(asset_id, {filter['mesec']}, {filter['godina']})"

            sql = f"SELECT asset_id, item_number, opis_robe, {operacija(filter['merenje'])} as 'value' FROM asset;"

            cur.execute(sql)

            stats = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._dict_transformation(stats)

    def getExpenditureStatsYearly(self, filter):
        stats = []
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )

            cur = connection.cursor()

            operacija = lambda x: f"kolicinaTotalGodisnje(asset_id, {filter['godina']})" if x == 'SUM' else f"kolicinaAverageGodisnje(asset_id, {filter['godina']})"

            sql = f"SELECT asset_id, item_number, opis_robe, {operacija(filter['merenje'])} as 'value' FROM asset;"

            cur.execute(sql)

            stats = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._dict_transformation(stats)

    def getExpenditureDates(self, mesec, godina):
        expenditureDates = []
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = f"SELECT DISTINCT DATE_FORMAT(datum, '%Y-%m-%d') as datum FROM `expenditure` WHERE tip_trans='ISSUING' AND YEAR(datum)={godina} AND MONTH(datum)={mesec} ORDER BY datum;"
            cur.execute(sql)

            expenditureDates = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._to_plain_list(expenditureDates)

    def getExpenditureMonthlySheet(self, mesec, godina):
        expenditures = []

        mesec_datum = datetime(godina, mesec, 1)

        datumi = self.getExpenditureDates(mesec, godina)
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            din_query = ""
            for datum in datumi:
                din_query = din_query + f"datumKolicina(asset_id, '{datum}') as '{datetime.strptime(datum, '%Y-%m-%d').strftime('%d.%m.%Y.')}', "

            query_end = f"kolicinaAverageMesecno(asset_id, {mesec}, {godina}) as 'Average', kolicinaTotalMesecno(asset_id, {mesec}, {godina}) as 'TOTAL'"
            sql = f"SELECT item_number, opis_robe, jedinica, {din_query}{query_end} FROM `asset` ORDER BY asset_id;"

            cur.execute(sql)

            expenditures = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return {mesec_datum.strftime("%b").upper() : self._list_transformation(expenditures)}

    def getExpenditureYearlySheet(self, godina):
        expenditures = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            din_query = ""
            for i in range(12):
                mesec_date = datetime(2025, i + 1, 1)
                din_query = din_query + f"kolicinaTotalMesecnoNull(asset_id, {i + 1}, {godina}) as '{mesec_date.strftime('%B')}', "

            query_end = f"kolicinaAverageGodisnje(asset_id, {godina}) as 'AVERAGE', kolicinaTotalGodisnje(asset_id, {godina}) as 'TOTAL'"

            sql = f"SELECT item_number, opis_robe, jedinica, {din_query}{query_end} FROM `asset` ORDER BY asset_id;"

            cur.execute(sql)

            expenditures = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return {"TOTAL" : self._list_transformation(expenditures)}

    def getExpenditureYearlySheets(self, godina):
        sheets = self.LastUpdatedOrderedDict()

        for i in range(12):
            for k, v in self.getExpenditureMonthlySheet(i + 1, godina).items():
                sheets[k] = v

        for k, v in self.getExpenditureYearlySheet(godina).items():
            sheets[k] = v

        return sheets
    
    def getExpenditureDatesRange(self, datum_od, datum_do):
        dates = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = f"SELECT DISTINCT DATE_FORMAT(datum, '%Y-%m-%d') FROM `expenditure` WHERE datum>='{datum_od}' AND datum<='{datum_do}' ORDER BY datum;"
            cur.execute(sql)

            dates = cur.fetchall()

        except pymysql.Error as ex:

            print(str(ex))
        finally:
            connection.close()

            return self._to_plain_list(dates)

    def getExpenditureRangeSheet(self, datum_od, datum_do):
        expenditures = []

        datumi = self.getExpenditureDatesRange(datum_od, datum_do)
        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            din_query = ""
            for datum in datumi:
                din_query = din_query + f"datumKolicina(asset_id, '{datum}') as '{datetime.strptime(datum, '%Y-%m-%d').strftime('%d.%m.%Y.')}', "

            query_end = f"kolicinaAverageOpseg(asset_id, '{datum_od}', '{datum_do}') as 'AVERAGE', kolicinaTotalOpseg(asset_id, '{datum_od}', '{datum_do}') as 'TOTAL'"

            sql = f"SELECT item_number, opis_robe, jedinica, {din_query}{query_end} FROM `asset` ORDER BY asset_id;"

            cur.execute(sql)

            expenditures = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
            pass
        finally:
            connection.close()

            return {"Sheet 1" : self._list_transformation(expenditures)}

    def _dict_transformation(self, data):
        d = defaultdict(list)
        for adict in data:
            for k, v in adict.items():
                d[k].append(v)
        return d

    def _list_transformation(self, data):
        df = pd.DataFrame(self._dict_transformation(data)).replace(np.nan, None)
        list_header = [df.columns.values.tolist()]
        list_body = df.values.tolist()
        return list_header + list_body

    def _to_plain_list(self, data):
        list_items = []
        for val in data:
            for k, v in val.items():
                list_items.append(v)
        return list_items

    class LastUpdatedOrderedDict(OrderedDict):
        def __setitem__(self, key, value):
            if key in self:
                del self[key]
            OrderedDict.__setitem__(self, key, value)