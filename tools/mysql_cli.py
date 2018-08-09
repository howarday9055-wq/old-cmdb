import pymysql

db_config = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': 'changmE$',
}


class Mysql(object):
    def __init__(self, **kwargs):
        self.conn = pymysql.connect(
            host=kwargs.pop("host"),
            port=kwargs.pop("port"),
            user=kwargs.pop("user"),
            password=kwargs.pop("password"),
            database=kwargs.pop("database"),
            charset="utf8"
        )
        self.cur = self.conn.cursor()

    def exe_sql(self, sql):
        self.sql = sql
        self.cur.execute(self.sql)

    def fetch_one(self):
        return self.cur.fetchone()

    def fetch_all(self):
        return self.cur.fetchall()

    def close(self):
        self.cur.close()
        self.conn.close()