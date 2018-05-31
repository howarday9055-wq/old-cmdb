import pymysql

db_config = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': 'changmE$',
}


class Mysql(object):
    def __init__(self, dbname):
        self.dbname = dbname
        self.db = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            db=self.dbname,
            charset="utf8"
        )
        self.cur = self.db.cursor()

    def exe_cursor(self, sql):
        self.sql = sql
        self.cur.execute(self.sql)
        return self.cur

    def close(self):
        self.cur.close()