import pymysql.cursors
from pymysql.constants.CLIENT import MULTI_STATEMENTS
from collections import defaultdict
import pandas as pd

class MagacinModel:
    def __init__(self):
        # menjati po potrebi
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "magacin"

    def getAssets(self):
        assets = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT * FROM `asset`"
            cur.execute(sql)

            assets = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return assets
        
    def getAssetsExporting(self):
        assets = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT item_number, opis_robe, jedinica, kolicina FROM `asset`;"
            cur.execute(sql)

            assets = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._list_transformation(assets)
        
    def getAssetsPage(self, page_size, page_index):
        assets = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT * FROM `asset` ORDER BY asset_id LIMIT %s OFFSET %s;"
            page_offset = page_size * page_index
            cur.execute(sql, (page_size, page_offset))

            assets = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return self._dict_transformation(assets)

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

            sql = "SELECT CEIL(COUNT(*) / %s) as 'page_count' FROM `asset`;"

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

    def getAssetsFormatted(self):
        return self._dict_transformation(self.getAssets())

    def updateAsset(self, asset):
        u_asset = 0

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "UPDATE asset SET item_number=%s, opis_robe=%s, jedinica=%s, kolicina=%s WHERE asset_id=%s;"
            u_asset = cur.execute(sql, (asset['item_number'], asset['opis_robe'], asset['jedinica'], asset['kolicina'], asset['asset_id']))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))

            u_asset = 0
            connection.rollback()
        finally:
            connection.close()

            return u_asset

    def deleteAsset(self, assetid):
        u_asset = 0

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "DELETE FROM asset WHERE asset_id=%s;"
            u_asset = cur.execute(sql, (assetid))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))

            u_asset = 0
            connection.rollback()
        finally:
            connection.close()

            return u_asset
        
    def receiveAssets(self, data):
        u_asset = 0

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "UPDATE asset SET kolicina=kolicina+%s WHERE asset_id=%s;"
            u_asset = cur.execute(sql, (data['kolicina'], data['assetid']))

            connection.commit()

            sql_expenditure = "INSERT INTO expenditure(asset_id, datum, kolicina, tip_trans) VALUES (%s, %s, %s, %s);"
            u_asset = cur.execute(sql_expenditure, (data['assetid'], data['datum'], data['kolicina'], data['tip_trans']))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))

            u_asset = 0
            connection.rollback()
        finally:
            connection.close()

            return u_asset
        
    def addAsset(self, asset):
        u_asset = 0

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "INSERT INTO asset(item_number, opis_robe, jedinica, kolicina) VALUES (%s, %s, %s, %s);"
            u_asset = cur.execute(sql, (asset["item_number"], asset["opis_robe"], asset["jedinica"], asset["kolicina"]))

            connection.commit()

        except pymysql.Error as ex:
            print(str(ex))

            u_asset = 0
            connection.rollback()
        finally:
            connection.close()

            return u_asset

    def getAvailableAssets(self):
        assets = []

        try:
            connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=pymysql.cursors.DictCursor
            )
            cur = connection.cursor()

            sql = "SELECT * FROM `asset` WHERE kolicina>0;"
            cur.execute(sql)

            assets = cur.fetchall()

        except pymysql.Error as ex:
            print(str(ex))
        finally:
            connection.close()

            return assets
    
    def _dict_transformation(self, data):
        d = defaultdict(list)
        for adict in data:
            for k, v in adict.items():
                d[k].append(v)
        return d

    def _list_transformation(self, data):
        df = pd.DataFrame(self._dict_transformation(data))
        list_header = [df.columns.values.tolist()]
        list_body = df.values.tolist()
        return list_header + list_body