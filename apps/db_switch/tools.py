import pymysql
import json
import os


class ExecMysql(object):
    """
    function
    - exe_sql 执行sql语句
    - fetch_one 获取一条结果(一维元组)
    - fetch_all 获取所有结果(二维元组)
    - set_read_only 设置只读，成功返回return_code=0
    - show_read_only 显示变量read_only，1->只读，0->可写
    - show_master_status 显示主库信息
    - show_slave_status 显示从库信息
    - start_slave 开启主从复制
    - stop_slave 关闭主从复制
    """

    def __init__(self, **kwargs):
        if not kwargs.get('host') and not kwargs.get('user'):
            raise KeyError("No key 'host' and 'user'")
        self.host = kwargs.pop('host')
        self.cache_dir = '/giant/cache'
        self.cache_master_status_file = os.path.join(self.cache_dir, 'master_status_%s.json' % self.host)
        self.cache_slave_status_file = os.path.join(self.cache_dir, 'slave_status_%s.json' % self.host)

        self.conn = pymysql.connect(
            host=self.host,
            port=kwargs.pop('port'),
            user=kwargs.pop('user'),
            password=kwargs.pop('password'),
            database=kwargs.pop('database', None),
            charset=kwargs.pop('charset', 'utf8')
        )
        self.cur = self.conn.cursor()

    def exe_sql(self, sql):
        self.cur.execute(sql)

    def fetch_one(self):
        return self.cur.fetchone()

    def fetch_all(self):
        """
        返回二维元组
        :return:
        """
        return self.cur.fetchall()

    def close(self):
        self.cur.close()
        self.conn.close()

    def set_read_only(self, read_only=0):
        """
        只读：read_only=1
        可写：read_only=0
        :param read_only:
        :return:
        """
        sql = "set global read_only=%s" % read_only
        self.exe_sql(sql)
        result = self.show_read_only()
        if read_only == result['read_only']:
            rc = 0
        else:
            rc = 1
        return {'return_code': rc}

    def show_read_only(self):
        """
        显示变量read_only
        :return:
        0 => OFF
        1 => ON
        """
        sql = "show global variables like 'read_only'"
        self.exe_sql(sql)
        if self.fetch_one()[1].lower() == 'on':
            status = 1
        else:
            status = 0
        return {'read_only': status}

    def show_master_status(self):
        """
        显示主库信息，将主库master_log_file和master_log_pos写入本地
        :return:
        """
        sql = "show master status"
        self.exe_sql(sql)
        master_result = self.fetch_one()
        content = {
            'host': self.host,
            'master_log_file': master_result[0],
            'master_log_pos': master_result[1]
        }
        with open(self.cache_master_status_file, 'w+') as f:
            json.dump(content, f)
        return content

    def show_slave_status(self):
        """
        判断是否为从库
        若是从库，将master_host,master_log_file,master_log_pos写入本地
        :return:
        """
        sql = "show slave status"
        self.exe_sql(sql)
        slave_result = self.fetch_one()
        if not slave_result:
            content = {
                'host': self.host,
                'slave': False,
            }
        else:
            content = {
                'host': self.host,
                'slave': True,
                'master_host': slave_result[1],
                'master_log_file': slave_result[5],
                'read_master_log_pos': slave_result[6],
                'exec_master_log_pos': slave_result[21],
                'slave_io_running': slave_result[10],
                'slave_sql_running': slave_result[11]
            }
            with open(self.cache_slave_status_file, 'w+') as f:
                json.dump(content, f)
        return content

    def start_slave(self):
        """开启主从复制"""
        sql_start_slave = 'start slave'
        self.exe_sql(sql_start_slave)

    def stop_slave(self, reset=False):
        """关闭主从复制"""
        sql_stop_slave = 'stop slave'
        self.exe_sql(sql_stop_slave)
        if reset:
            sql_reset_slave = 'reset slave all'
            self.exe_sql(sql_reset_slave)

    def set_master_slave_replication(self, **replica_config):
        """
        设置主从复制
        :param slave_host:
        :param master_host:
        :param master_log_file:
        :param master_log_pos:
        :return:
        """
        sql_set_replication = '''
        change master to master_host="%s", master_port=%d, master_user="%s", master_password="%s", \
        master_log_file="%s", master_log_pos=%d''' % (replica_config['master_host'], replica_config['master_port'],
                                                      replica_config['master_user'], replica_config['master_pass'],
                                                      replica_config['master_log_file'], replica_config['master_log_pos'])
        self.exe_sql(sql_set_replication)
        self.start_slave()


def verify_replica_done(master_host, slave_host, **admin_config):
    admin_config['host'] = master_host
    master_em = ExecMysql(**admin_config)
    admin_config['host'] = slave_host
    slave_em = ExecMysql(**admin_config)
    master_info = master_em.show_master_status()
    master_em.close()
    slave_info = slave_em.show_slave_status()
    slave_em.close()


    if master_info['master_log_file'] != slave_info['master_log_file'] or \
        slave_info['master_host'] != master_host:
        return {'return_code': 2, 'msg': '%s=>%s不是主从关系' % (master_host, slave_host)}

    elif master_info['master_log_pos'] != slave_info['read_master_log_pos'] != slave_info['exec_master_log_pos']:
        return {'return_code': 1, 'msg': '%s=>%s同步进行中' % (master_host, slave_host)}

    else:
        return {'return_code': 0, 'msg': '%s=>%s同步完成' % (master_host, slave_host)}
